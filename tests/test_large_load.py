# Large-load block (forward_assumptions['large_load'], engine/layers.py): large loads stay outside
# the core load path; couplings are explicit. Run: python -m pytest tests/
import copy

import numpy as np
import pytest

from test_layers import LY, UTILS, _utility

CORE = ('sales_gwh', 'peak_mw', 'network_demand_mw', 'capex_m', 'plan_capex_m', 'growth_capex_m', 'rr_dist_m', 'rr_m',
        'wires_rate_base_m', 'bill_distribution_base', 'bill_distribution_rider', 'bill_program_surcharge',
        'bill_supply_energy', 'bill_capacity', 'ee_gwh', 'ee_mw', 'program_spend_m', 'capacity_cost_m',
        'savings_pool_m', 'shared_savings_earnings_m', 'upgrade_wait_mw', 'enabled_mw', 'flex_conn_mw', 'firm_flex_mw')
# PECO's DSIC is a percentage of the whole distribution charge, which includes a small non-bypassable transmission
# charge, so that rider line moves with transmission by tariff.
def _cols(key):
    return tuple(c for c in CORE if not (key == 'PECO' and c == 'bill_distribution_rider'))


PJM = [u for u in UTILS if u[0] in ('DomVA', 'PepcoMD', 'PECO', 'PPL')]


def _core(key, nb):
    """The utility with no data-centre load in the core path (a large load goes in one place only)."""
    uj, p = _utility(key, nb)
    uj, p = copy.deepcopy(uj), {**p, 'dc_load_mw_start': 0}
    uj['forward_assumptions'].pop('large_load', None)     # Pennsylvania: the tests put in their own block
    g = uj['forward_assumptions']['layers']['system_needs']['params']['dc_growth']
    g.update({k: 0.0 for k in ('low', 'central', 'high') if k in g})
    return uj, p


def _with(uj, p, mult, start=0.0, share=0.0, treat='direct', capex_share=0.0):
    uj = copy.deepcopy(uj)
    path = {'2026': 0, '2030': p['peak_demand_mw'] * mult}
    uj['forward_assumptions']['large_load'] = {'params': {
        'mw_start': {'value': start}, 'path_mw_added': {k: path for k in LY.LEVELS}, 'load_factor': {'value': 0.75},
        'distribution_connected_share': {'value': share}, 'transmission_cost_treatment': {'value': treat},
        'tx_large_load_capex_share': {k: capex_share for k in LY.LEVELS}}}
    return uj


def _same(a, b, cols=None):
    for case in ('bau', 'ss'):
        for c in (cols or [c for c in a[case].columns]):
            np.testing.assert_array_equal(a[case][c].values, b[case][c].values, err_msg=f'{case} {c}')


@pytest.mark.parametrize('key,nb', UTILS)
@pytest.mark.parametrize('pace', LY.PACES)
def test_core_invariant_to_large_load(key, nb, pace):
    """Direct treatment, no distribution connection, no transmission capex share: large load of 0 / 100 / 200% of
    peak changes no output at all, exactly, and equals the run without the block."""
    uj, p = _core(key, nb)
    ov = {('bau_plan', 'electrification_pace'): pace}
    for sc in LY.SCENARIOS:
        ref = LY.project_layers(uj, p, scenario=sc, overrides=ov)
        for mult in (0, 1, 2):
            r = LY.project_layers(_with(uj, p, mult, start=300), p, scenario=sc, overrides=ov)
            _same(ref, r)                                   # every column of the run without the block
            assert LY.system_summary(ref) == LY.system_summary(r)
            assert r['bau']['large_load_mw'].iloc[-1] == pytest.approx(300 + mult * p['peak_demand_mw'])


@pytest.mark.parametrize('key,nb', PJM)
def test_shared_moves_only_the_transmission_line(key, nb):
    """The core transmission line is diluted by total peak; with no load-driven transmission deferred nothing else
    moves. Where some is deferred, core customers get their share of it and the rest goes to others in the zone."""
    uj, p = _core(key, nb)
    off = {('transmission', 'load_driven_share'): 0.0}
    a = LY.project_layers(_with(uj, p, 0, treat='shared'), p, overrides=off)
    b = LY.project_layers(_with(uj, p, 1, treat='shared'), p, overrides=off)
    _same(a, b, _cols(key))
    share = a['bau']['peak_mw'].values / (a['bau']['peak_mw'] + b['bau']['large_load_mw']).values
    np.testing.assert_allclose(b['bau']['bill_transmission'] / a['bau']['bill_transmission'], share, rtol=1e-12)
    on = {('transmission', 'load_driven_share'): 0.3}
    a, b = (LY.project_layers(_with(uj, p, m, treat='shared'), p, overrides=on)['ss'] for m in (0, 1))
    assert a['transmission_build_avoided_m'].sum() > 0
    np.testing.assert_allclose(b['transmission_build_avoided_m'], a['transmission_build_avoided_m'] * share, atol=1e-9)
    np.testing.assert_allclose(b['transmission_build_avoided_m'] + b['transmission_build_other_zone_m'],
                               a['transmission_build_avoided_m'] + a['transmission_build_other_zone_m'], atol=1e-9)
    np.testing.assert_array_equal(a['transmission_avoided_capex_m'].values, b['transmission_avoided_capex_m'].values)


@pytest.mark.parametrize('key,nb', PJM)
def test_direct_takes_large_load_capex_out(key, nb):
    """A larger share assigned to large loads lowers the core transmission line and nothing else; without growth in
    large load there is nothing to assign."""
    uj, p = _core(key, nb)
    runs = [LY.project_layers(_with(uj, p, 1, capex_share=s), p) for s in (0.0, 0.25, 0.75)]
    for r in runs[1:]:
        _same(runs[0], r, _cols(key))
    t30 = [r['bau'].set_index('year').loc[2030, 'bill_transmission'] for r in runs]
    assert t30[0] > t30[1] > t30[2]
    _same(runs[0], LY.project_layers(_with(uj, p, 0, start=300, capex_share=0.75), p),
          CORE + ('bill_transmission', 'bill_total'))


@pytest.mark.parametrize('key,nb', PJM)
def test_distribution_connected_share(key, nb):
    """Adds to network demand and distribution capex; core sales and peak, efficiency, flexible MW and program spend
    do not move."""
    uj, p = _core(key, nb)
    a = LY.project_layers(_with(uj, p, 1), p)
    b = LY.project_layers(_with(uj, p, 1, share=0.25), p)
    np.testing.assert_allclose(b['bau']['network_demand_mw'] - a['bau']['network_demand_mw'],
                               0.25 * b['bau']['large_load_mw'], atol=1e-6)
    assert b['bau']['model_growth_capex_m'].sum() > a['bau']['model_growth_capex_m'].sum()
    assert (b['bau']['capex_m'] >= a['bau']['capex_m'] - 1e-9).all()
    if a['bau']['plan_capex_m'].iloc[4] != b['bau']['plan_capex_m'].iloc[4]:
        assert b['bau']['capex_m'].sum() > a['bau']['capex_m'].sum()
    _same(a, b, ('peak_mw', 'ee_gwh', 'ee_mw', 'firm_flex_mw', 'flex_conn_mw', 'program_bill_cost_m', 'new_program_spend_m',
                 'capacity_price_m_per_mw_yr'))
    np.testing.assert_array_equal(a['system']['sales_gwh'].values, b['system']['sales_gwh'].values)


def test_large_load_goes_in_one_place_only():
    uj, p = _core(*PJM[1])
    with pytest.raises(ValueError, match='dc_load_mw_start'):
        LY.project_layers(_with(uj, p, 1), {**p, 'dc_load_mw_start': 25})
    with pytest.raises(ValueError, match='transmission_cost_treatment'):
        LY.project_layers(_with(uj, p, 1, treat='other'), p)
    with pytest.raises(ValueError, match='distribution_connected_share'):
        LY.project_layers(_with(uj, p, 1, share=1.5), p)
    keys = LY.assumption_keys(_with(uj, p, 1)['forward_assumptions'])
    assert ('large_load', 'path_mw_added') not in keys              # equal levels: nothing to vary


@pytest.mark.parametrize('key,nb', [u for u in UTILS if u[0] in ('PECO', 'PPL')])
def test_pennsylvania_large_load_outside_core(key, nb):
    """The Pennsylvania block is outside the core data, and with no load-driven transmission deferred (Central) the
    whole customer saving, pool and earnings are the same at every large-load level and treatment."""
    uj, p = _utility(key, nb)
    ll = uj['forward_assumptions']['large_load']['params']
    assert p['dc_load_mw_start'] == 0 and ll['transmission_cost_treatment']['value'] == 'shared'
    ref = None
    for treat in ('shared', 'direct'):
        for lv in LY.LEVELS:
            r = LY.project_layers(uj, p, overrides={('large_load', 'path_mw_added'): lv,
                                                    ('large_load', 'transmission_cost_treatment'): treat})
            m = [c for c in _cols(key) if c in r['bau'].columns]
            tot = LY.system_summary(r)['Customer savings ($B, undiscounted nominal)']
            if ref is None:
                ref, tot0 = r, tot
            _same(ref, r, m)
            assert tot == pytest.approx(tot0, rel=1e-12)


def test_peco_cost_shift_is_zero_without_large_load():
    """PECO is the whole PECO zone: with no large loads there is nobody else to shift transmission cost to."""
    uj, p = _utility(*next(u for u in UTILS if u[0] == 'PECO'))
    r = LY.project_layers(uj, p, overrides={('large_load', 'path_mw_added'): 'low'})
    assert (r['ss']['transmission_allocation_m'] == 0).all()
