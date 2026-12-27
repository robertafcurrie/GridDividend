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


def _with(uj, p, mult, start=0.0, share=0.0, treat='cost_causation', capex_share=0.0):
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


# What a large load may move: the transmission line, the bill totals (and percentage taxes) that include it, and the
# split of transmission effects between these customers and others in the zone
TX = ('transmission', 'bill_total', 'bill_taxes', 'lower_share_of_zonal', 'large_load')


@pytest.mark.parametrize('key,nb', UTILS)
@pytest.mark.parametrize('pace', LY.PACES)
def test_core_invariant_to_large_load(key, nb, pace):
    """Large load of 0 / 100 / 200% of peak changes no core output except the transmission line and the bill totals
    that include it, under both treatments (no distribution connection, no load-driven transmission deferred)."""
    uj, p = _core(key, nb)
    ov = {('bau_plan', 'electrification_pace'): pace, ('transmission', 'load_driven_share'): 0.0}
    for sc in LY.SCENARIOS:
        ref = LY.project_layers(uj, p, scenario=sc, overrides=ov)
        cols = [c for c in ref['bau'].columns if not any(x in c for x in TX)
                and not (key == 'PECO' and c.endswith('bill_distribution_rider'))]
        assert set(_cols(key)) <= set(cols)
        for treat in LY.LARGE_LOAD_TX:
            for mult in (0, 1, 2):
                r = LY.project_layers(_with(uj, p, mult, start=300, treat=treat, capex_share=0.5), p, scenario=sc, overrides=ov)
                _same(ref, r, cols)
                m = 'Customer savings ($B, undiscounted nominal)'
                assert LY.system_summary(ref)[m] == LY.system_summary(r)[m]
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
def test_cost_causation_against_shared(key, nb):
    """Share 0 equals shared exactly. Above 0 the household transmission line is never higher than shared, falls as
    the share rises, and nothing else moves. Without growth in large load there is nothing to assign."""
    uj, p = _core(key, nb)
    off = {('transmission', 'load_driven_share'): 0.0}
    sh = LY.project_layers(_with(uj, p, 1, treat='shared', capex_share=0.75), p, overrides=off)
    runs = [LY.project_layers(_with(uj, p, 1, capex_share=s), p, overrides=off) for s in (0.0, 0.25, 0.75)]
    _same(sh, runs[0])
    prev = sh
    for r in runs[1:]:
        _same(sh, r, _cols(key))
        for case in ('bau', 'ss'):
            assert (r[case]['avg_bill_transmission'] <= prev[case]['avg_bill_transmission'] + 1e-12).all()
        assert r['bau']['bill_transmission'].iloc[4] < prev['bau']['bill_transmission'].iloc[4]
        prev = r
    _same(LY.project_layers(_with(uj, p, 0, start=300, treat='shared'), p),
          LY.project_layers(_with(uj, p, 0, start=300, capex_share=0.75), p))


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
        LY.project_layers(_with(uj, p, 1, treat='direct'), p)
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
    for treat in LY.LARGE_LOAD_TX:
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


@pytest.mark.parametrize('key,nb', [u for u in UTILS if u[0] in ('PECO', 'PPL')])
def test_large_load_scenarios(key, nb):
    """Central is today's tariff; the arrival and growth-removed inputs do what their labels say; savings and earnings
    are the same in every scenario; the data-centre effect on the line adds up."""
    uj, p = _utility(key, nb)
    S = LY.large_load_scenarios(uj, p)
    assert list(S) == list(LY.LARGE_LOAD_SCENARIOS)
    _same(LY.project_layers(uj, p, scenario='Central'), S['todays_tariff']['run'])
    ll = {k: v['run']['bau']['large_load_mw'].values for k, v in S.items()}
    np.testing.assert_allclose(ll['built_half_load'] - ll['built_no_load'], (ll['todays_tariff'] - ll['built_no_load']) / 2)
    assert np.ptp(ll['built_no_load']) == np.ptp(ll['no_data_centres']) == 0
    tx = {k: v['run']['bau'].set_index('year')['avg_bill_transmission'] for k, v in S.items()}
    assert (tx['no_data_centres'].loc[2027:] < tx['built_no_load'].loc[2027:]).all()
    assert (tx['built_half_load'].loc[2027:].between(tx['todays_tariff'].loc[2027:] - 1e-9, tx['built_no_load'].loc[2027:] + 1e-9)).all()
    t = LY.large_load_scenario_table(uj, p, scenarios=S)
    for c in t.columns:
        if c.startswith(('Customer', 'Shared')):
            np.testing.assert_allclose(t[c].astype(float), float(t[c].iloc[0]), rtol=1e-12)
    e = LY.large_load_transmission_effect(uj, p, scenarios=S)
    for case in ('bau', 'ss'):
        np.testing.assert_allclose(e[f'{case}_building'] + e[f'{case}_sharing'], e[f'{case}_net'], atol=1e-9)
    with pytest.raises(ValueError, match='added_load_arrival_share'):
        LY.project_layers(uj, p, overrides={('large_load', 'added_load_arrival_share'): 1.2})


def test_ppl_cost_causation_cross_check():
    """Independent check: on the July-November 2026 charge (3.326 cents), half the growth caused by large loads puts
    PPL's Central transmission line at about $21 a month in 2030."""
    uj, p = _utility(*next(u for u in UTILS if u[0] == 'PPL'))
    uj = copy.deepcopy(uj)
    next(l for l in uj['starting_bill']['lines'] if l['id'] == 'transmission')['rate'] = 0.03326
    r = LY.project_layers(uj, p, overrides={('large_load', 'transmission_cost_treatment'): 'cost_causation'})
    assert r['bau'].set_index('year').loc[2030, 'bill_transmission'] == pytest.approx(21.3, abs=0.1)
