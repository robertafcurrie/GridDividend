# Layer engine (engine/layers.py) checks. Run: python -m pytest tests/
import contextlib
import copy
import importlib.util
import io
import json
import os
import sys

import matplotlib
matplotlib.use('Agg')
import numpy as np
import pandas as pd
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from engine import layers as LY                       # noqa: E402
from engine import delivery_rr_reconciliation          # noqa: E402

SETUP = ('# ============================================================\n# SECTION 0: SETUP',
         '# ============================================================\n# SECTION 1: USER-ADJUSTABLE',
         '# ============================================================\n# SECTION 1b: NEAR-TERM',
         'def load_utility(key):')
UTILS = [('ConEd', 'GridDividend_NewYork.ipynb'), ('RGE', 'GridDividend_NewYork.ipynb'),
         ('DomVA', 'GridDividend_Virginia.ipynb'), ('PepcoMD', 'GridDividend_Maryland.ipynb'),
         ('EversourceCT', 'GridDividend_Connecticut.ipynb'), ('UI_CT', 'GridDividend_Connecticut.ipynb'),
         ('PECO', 'GridDividend_Pennsylvania.ipynb'), ('PPL', 'GridDividend_Pennsylvania.ipynb'),
         ('DLC', 'GridDividend_Pennsylvania.ipynb'),
         ('MetEd', 'GridDividend_Pennsylvania.ipynb'),
         ('Penelec', 'GridDividend_Pennsylvania.ipynb'),
         ('PennPower', 'GridDividend_Pennsylvania.ipynb'),
         ('WestPenn', 'GridDividend_Pennsylvania.ipynb')]
PA = [u for u in UTILS if u[1] == 'GridDividend_Pennsylvania.ipynb']
FE_PA = ('MetEd', 'Penelec', 'PennPower', 'WestPenn')     # FirstEnergy Pennsylvania's rate districts
FALLING = ('DLC', 'Penelec', 'WestPenn')                   # core peak forecast falls: no new load waits for an upgrade
# Fixture tests pin outputs at earlier commits: only the utilities that existed then
PINNED = ('ConEd', 'RGE', 'DomVA', 'PepcoMD')
PINNED_UTILS = [u for u in UTILS if u[0] in PINNED]
_CACHE = {}


def _ns(nb_name):
    if nb_name not in _CACHE:
        nb_dir = os.path.join(ROOT, 'notebooks')
        nb = json.load(open(os.path.join(nb_dir, nb_name)))
        src = [''.join(c['source']) for c in nb['cells'] if c['cell_type'] == 'code']
        ns, cwd = {}, os.getcwd()
        os.chdir(nb_dir)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                for p in SETUP:
                    exec([s for s in src if s.startswith(p)][0], ns)
        finally:
            os.chdir(cwd)
        _CACHE[nb_name] = ns
    return _CACHE[nb_name]


def _core_share(uj, bau):
    """Core customers' share of total peak: 1 without a large-load block or where large loads pay their own transmission."""
    ll = uj['forward_assumptions'].get('large_load')
    if not ll or ll['params']['transmission_cost_treatment']['value'] != 'shared':
        return np.ones(len(bau))
    return (bau['peak_mw'] / (bau['peak_mw'] + bau['large_load_mw'])).values


def _utility(key, nb_name):
    ns = _ns(nb_name)
    return ns['UTILITIES'][key], ns['utility_data'][key]


def _check_script():
    spec = importlib.util.spec_from_file_location('check_starting_bill',
                                                  os.path.join(ROOT, 'scripts', 'check_starting_bill.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize('key,nb', UTILS)
def test_all_layers_off_equals_bau(key, nb):
    uj, p = _utility(key, nb)
    for level in LY.LEVELS:
        r = LY.project_layers(uj, p, level, enabled={l: False for l in LY.SAVINGS_LAYERS})
        np.testing.assert_array_equal(r['ss']['bill_total'].values, r['bau']['bill_total'].values)
        np.testing.assert_array_equal(r['ss']['rr_m'].values, r['bau']['rr_m'].values)
        assert (r['ss']['shared_savings_earnings_m'] == 0).all()


@pytest.mark.parametrize('key,nb', UTILS)
def test_starting_total_equals_starting_bill(key, nb):
    uj, _ = _utility(key, nb)
    script_total = _check_script().check(key)['total_month']
    raw = sum(d['month'] for d in LY.starting_lines(uj, carve_out=False, adjustments=False))
    carved = sum(d['month'] for d in LY.starting_lines(uj, carve_out=True, adjustments=False))
    assert raw == pytest.approx(script_total, abs=0.005)
    assert carved == pytest.approx(raw, abs=1e-9)                 # carve-out keeps the total


@pytest.mark.parametrize('key,nb', [u for u in UTILS if u[0] in ('EversourceCT', 'UI_CT')])
def test_temporary_rate_revert(key, nb):
    """Connecticut's public-benefits credit moves toward its pre-credit level from May 2027 (8/12 of 2027) by
    projection.public_benefits_revert_share (low 0 = the credit persists, central = the bonded amount, high 1 = full
    revert), then grows like any program surcharge. Lines without 'revert' are untouched."""
    uj, p = _utility(key, nb)
    kwh = uj['starting_bill']['benchmark_kwh_month']
    lines = {d['id']: d for d in LY.starting_lines(uj)}
    assert lines['nbfmcc']['month'] < 0 and lines['sbc']['month'] < 0
    assert [d['id'] for d in LY.starting_lines(uj) if d.get('revert')] == ['nbfmcc', 'sbc']
    pj = LY.resolve(uj['forward_assumptions'])['projection']
    g, sh = pj['program_surcharge_growth'], pj['public_benefits_revert_share']
    assert 0 < sh < 1
    b = LY.project_layers(uj, p)['bau'].set_index('year')
    non_core = sum(d['month'] for d in lines.values() if d['category'] == 'program_surcharge' and not d['core'])
    rev = sum((d['revert']['month'] if d.get('revert') else d['month'])
              for d in lines.values() if d['category'] == 'program_surcharge' and not d['core'])
    core = sum(d['month'] for d in lines.values() if d['category'] == 'program_surcharge' and d['core'])
    assert b.loc[2026, 'bill_program_surcharge'] == pytest.approx(non_core + core, abs=1e-9)
    w = lines['nbfmcc']['revert']['first_year_share']
    assert b.loc[2027, 'bill_program_surcharge'] == pytest.approx((non_core + (rev - non_core) * w * sh + core) * (1 + g), rel=1e-9)
    assert b.loc[2030, 'bill_program_surcharge'] == pytest.approx((non_core + (rev - non_core) * sh + core) * (1 + g) ** 4, rel=1e-9)
    for lev, f in (('low', 0.0), ('high', 1.0)):
        bl = LY.project_layers(uj, p, overrides={('projection', 'public_benefits_revert_share'): lev})['bau'].set_index('year')
        assert bl.loc[2030, 'bill_program_surcharge'] == pytest.approx((non_core + (rev - non_core) * f + core) * (1 + g) ** 4, rel=1e-9)
    assert rev == pytest.approx((0.033 + 0.001) * kwh, abs=1e-9)    # NBFMCC + SBC at 3.3 c, plus RE investment
    plain = copy.deepcopy(uj)
    for ln in plain['starting_bill']['lines']:
        ln.pop('revert', None)
    b0 = LY.project_layers(plain, p)['bau'].set_index('year')
    assert b0.loc[2030, 'bill_program_surcharge'] == pytest.approx((non_core + core) * (1 + g) ** 4, rel=1e-9)


@pytest.mark.parametrize('key,nb', [u for u in UTILS if u[0] in ('EversourceCT', 'UI_CT')])
def test_bau_storage_path_and_incremental_cost(key, nb):
    """Energy Storage Solutions is BAU: BAU storage follows bau_path_storage (flat after 2030), shared-savings storage
    never falls below it, and only the MW above it are costed (the ESS cost stays in the NBFMCC line in both cases)."""
    uj, p = _utility(key, nb)
    pr = LY.resolve(uj['forward_assumptions'])['programs']
    path = {int(y): v for y, v in pr['bau_path_storage'].items()}
    r = LY.project_layers(uj, p)
    mw = r['mw'].set_index('year')
    assert mw.loc[2026, 'storage_bau_mw'] == pytest.approx(path[2026])
    assert mw.loc[2030, 'storage_bau_mw'] == pytest.approx(path[2030]) and mw.loc[2050, 'storage_bau_mw'] == pytest.approx(path[2030])
    assert (mw['storage_ss_mw'] >= mw['storage_bau_mw'] - 1e-9).all()
    assert (mw['storage_incremental_mw'] - (mw['storage_ss_mw'] - mw['storage_bau_mw'])).abs().max() < 1e-9
    cau = LY.project_layers(uj, p, scenario='Cautious')['mw']
    assert (cau['storage_incremental_mw'].abs() < 1e-9).all()       # Cautious: ESS only
    # without the BAU path the same targets would all count as shared-savings storage
    plain = copy.deepcopy(uj)
    del plain['forward_assumptions']['layers']['programs']['params']['bau_path_storage']
    m0 = LY.project_layers(plain, p)['mw'].set_index('year')
    assert (m0['storage_bau_mw'] == path[2026]).all() and m0.loc[2050, 'storage_incremental_mw'] > mw.loc[2050, 'storage_incremental_mw']


@pytest.mark.parametrize('key,nb', [u for u in UTILS if u[0] in ('EversourceCT', 'UI_CT')])
def test_allocation_peak_factor_scales_cost_shift_only(key, nb):
    """ISO-NE allocates RNS on 12 monthly peaks: allocation_peak_factor scales the cost-shift line (a) only."""
    uj, p = _utility(key, nb)
    runs = {f: LY.project_layers(uj, p, overrides={('transmission', 'allocation_peak_factor'): f})['ss'] for f in (0.5, 1.0)}
    assert runs[0.5]['transmission_allocation_m'].sum() == pytest.approx(0.5 * runs[1.0]['transmission_allocation_m'].sum(), rel=1e-9)
    assert runs[0.5]['transmission_allocation_m'].sum() > 0
    np.testing.assert_allclose(runs[0.5]['avg_bill_total'].values, runs[1.0]['avg_bill_total'].values, rtol=0, atol=1e-12)


def test_pepco_order_adjustment():
    uj, _ = _utility('PepcoMD', 'GridDividend_Maryland.ipynb')
    base = sum(d['month'] for d in LY.starting_lines(uj, adjustments=False))
    adj = sum(d['month'] for d in LY.starting_lines(uj, adjustments=True))
    grt = next(l['rate'] for l in uj['starting_bill']['lines'] if l['id'] == 'gross_receipts') / 100
    assert adj - base == pytest.approx(3.94 * (1 + grt))


@pytest.mark.parametrize('key,nb', UTILS)
def test_bau_year_zero_rr_matches_rate_case_target(key, nb):
    uj, p = _utility(key, nb)
    r = LY.project_layers(uj, p)
    target = delivery_rr_reconciliation(p, {})['target_delivery_rr_m']
    assert r['bau']['rr_m'].iloc[0] == pytest.approx(target)
    assert r['bau']['bill_total'].iloc[0] == pytest.approx(
        sum(d['month'] for d in LY.starting_lines(uj)))


def test_placeholder_layers_cannot_be_enabled():
    """Older forward_assumptions carry wholesale_energy and roe as placeholders (hook: true)."""
    uj, p = _utility('ConEd', 'GridDividend_NewYork.ipynb')
    legacy = json.load(open(os.path.join(ROOT, 'tests', 'fixtures', 'layers_1b09e20.json')))['ConEd']
    uj = {**uj, 'forward_assumptions': legacy['forward_assumptions']}
    with pytest.raises(NotImplementedError):
        LY.project_layers(uj, p, enabled={'roe': True})


@pytest.mark.parametrize('key,nb', UTILS)
def test_program_transfer_is_neutral_without_new_resources(key, nb):
    """
    Moving today's core programs from surcharges into rates, with no new MW or EE, leaves bills at BAU.
    Checked with no load waiting (sub-band off): in shared savings core programs are recovered per kWh
    served, so load waiting for an upgrade raises the per-kWh rider slightly, while the BAU surcharge does
    not depend on served kWh.
    """
    uj, p = _utility(key, nb)
    pr = uj['forward_assumptions']['layers']['programs']['params']
    ov = {('programs', 'ee_incremental_savings_pct'): 0.0, ('programs', 'flex_conn_share'): 0.0}
    for k in LY.FLEX_TYPES:
        for y in (2035, 2050):
            ov[('programs', f'mw_{y}_{k}')] = pr[f'mw_start_{k}']['value']
    en = {l: False for l in LY.SAVINGS_LAYERS}
    en['programs'] = True
    r = LY.project_layers(uj, p, overrides=ov, enabled=en, network={'subband_enabled': False})
    np.testing.assert_allclose(r['ss']['bill_total'], r['bau']['bill_total'], rtol=0, atol=1e-9)


@pytest.mark.parametrize('key,nb', UTILS)
def test_flex_spend_is_mw_times_cost(key, nb):
    uj, p = _utility(key, nb)
    r = LY.project_layers(uj, p)
    pr, infl = r['assumptions']['programs'], r['assumptions']['projection']['inflation_rate']
    for t, (_, m) in enumerate(r['mw'].iterrows()):
        expect = sum(m[f'{k}_incremental_mw'] * 1000 * pr[f'cost_kw_yr_{k}'] for k in LY.FLEX_TYPES) \
            * (1 + infl) ** t / 1e6
        got = r['ss']['flex_spend_m'].iloc[t]
        assert got == pytest.approx(expect if m['year'] >= pr['transition_year'] else 0.0)


@pytest.mark.parametrize('key,nb', UTILS)
def test_energy_efficiency_lowers_sales_and_average_bill(key, nb):
    uj, p = _utility(key, nb)
    r = LY.project_layers(uj, p)
    s = r['ss'].set_index('year')
    assert (s.loc[2035, 'ee_gwh'] > 0) and (s.loc[2035, 'residential_usage_index'] < 1)
    assert s.loc[2035, 'avg_bill_total'] < s.loc[2035, 'bill_total']


@pytest.mark.parametrize('key,nb', UTILS)
def test_scenarios_are_ordered(key, nb):
    uj, p = _utility(key, nb)
    cum = [LY.cumulative_savings(LY.project_layers(uj, p, scenario=sc))['undiscounted nominal $']
           for sc in LY.SCENARIOS]
    assert cum[0] < cum[1] < cum[2]


@pytest.mark.parametrize('key,nb', UTILS)
@pytest.mark.parametrize('scenario', LY.SCENARIOS)
def test_headroom_used_never_exceeds_headroom_created(key, nb, scenario):
    """One use per MW of headroom: load enabled + deferral <= created, and used <= created."""
    uj, p = _utility(key, nb)
    for mode in ('derived', 'direct'):
        s = LY.project_layers(uj, p, scenario=scenario, uplift_mode=mode)['ss']
        tol = 1e-9
        assert (s['headroom_enable_mw'] + s['headroom_defer_mw'] <= s['headroom_created_mw'] + tol).all()
        assert (s['headroom_used_mw'] <= s['headroom_created_mw'] + tol).all()
        # only load-enabled headroom connects load sooner (efficiency is not counted)
        assert (s['enabled_mw'] <= s['headroom_enable_mw'] + tol).all()


@pytest.mark.parametrize('key,nb', UTILS)
def test_network_served_never_exceeds_demand_or_capacity(key, nb):
    uj, p = _utility(key, nb)
    r = LY.project_layers(uj, p)
    for case in ('bau', 'ss'):
        d = r[case]
        assert (d['served_mw'] <= d['network_demand_mw'] + 1e-9).all()
        # existing load above the planning limit is served up to the operating limit
        assert (d['served_mw'] <= r['operating_limit'] * d['network_capacity_mw'] + d['headroom_created_mw'] + 1e-9).all()


_FIXTURE = os.path.join(ROOT, 'tests', 'fixtures', 'layers_single_pool_ebb0c04.json')
# Columns renamed since the fixtures were written (values unchanged)
RENAMED = {'waiting_mw': 'upgrade_wait_mw', 'delay_mw_yr_avoided': 'upgrade_delay_mw_yr_avoided'}
# Shared-savings columns the code fixes after 50a3f96 change on purpose (efficiency counted once in
# capacity; MW connected sooner = served above BAU, so efficiency is not counted and flexible
# connections are not credited twice); each fix has its own test below. BAU and every other column
# must still reproduce the fixtures exactly.
FIXED_SS = {'capacity_cost_m', 'avg_bill_total', 'bill_total', 'rr_m', 'shared_savings_earnings_m',
            'connection_cost_avoided_m', 'enabled_mw'}
# Current-JSON data changed after 50a3f96: Pepco's capacity price aligned with its carve-out (moves
# its capacity line in both cases) and Dominion's demand-response path without embedded efficiency
# (moves its whole shared-savings case)
DATA_CHANGED = {'PepcoMD': {'bau': {'capacity_cost_m', 'avg_bill_total', 'bill_total', 'rr_m'}, 'ss': 'all'},
                'DomVA': {'bau': set(), 'ss': 'all'}}


def _compare_fixture(r, ref, name, skip=None):
    skip = skip or {}
    for col, d in ref.items():
        for case in ('bau', 'ss'):
            sk = skip.get(case, set())
            if sk == 'all' or col in sk or (case == 'ss' and col in FIXED_SS):
                continue
            np.testing.assert_array_equal(r[case][RENAMED.get(col, col)].values, np.array(d[case]),
                                          err_msg=f'{name} {col} {case}')


@pytest.mark.parametrize('key,nb', PINNED_UTILS)
def test_one_band_equals_single_pool_model(key, nb):
    """forward_assumptions as at ebb0c04 (no bands, no ramp limit) reproduce that commit's outputs exactly."""
    from engine.report import TIGHT_NETWORK
    fx = json.load(open(_FIXTURE))[key]
    uj, p = _utility(key, nb)
    uj = {**uj, 'forward_assumptions': fx['forward_assumptions']}
    for name, ref in fx['runs'].items():
        r = LY.project_layers(uj, p, scenario=name.replace('_tight', ''),
                              overrides={**(TIGHT_NETWORK if name.endswith('_tight') else {}), **BEFORE_DEC30})
        _compare_fixture(r, ref, name)


@pytest.mark.parametrize('key,nb', UTILS)
def test_bands_sum_to_network_totals(key, nb):
    uj, p = _utility(key, nb)
    r = LY.project_layers(uj, p)
    assert len(r['bands']) > 1
    assert sum(b['load_share'] for b in r['bands']) == pytest.approx(1.0)
    for case in ('bau', 'ss'):
        g = r['band_detail'][case].groupby('year')[['demand_mw', 'capacity_mw', 'upgrade_wait_mw', 'headroom_mw']].sum()
        d = r[case].set_index('year')
        np.testing.assert_allclose(g['demand_mw'], d['network_demand_mw'], rtol=1e-12)
        np.testing.assert_allclose(g['capacity_mw'], d['network_capacity_mw'], rtol=1e-12)
        np.testing.assert_allclose(g['upgrade_wait_mw'], d['upgrade_wait_mw'], rtol=1e-9, atol=1e-9)
        np.testing.assert_allclose(g['headroom_mw'], d['headroom_created_mw'], rtol=1e-12, atol=1e-12)


@pytest.mark.parametrize('key,nb', UTILS)
def test_ramp_limit_respected(key, nb):
    uj, p = _utility(key, nb)
    r = LY.project_layers(uj, p)
    pr, P0 = r['assumptions']['programs'], p['peak_demand_mw']
    m = r['mw']
    for k in LY.FLEX_TYPES:
        cap = pr[f'ramp_pct_peak_{k}'] * r['system']['peak_mw'].iloc[0]
        # the limit applies to growth above the BAU path (a BAU programme such as Connecticut's ESS grows on its own)
        ss, bau = m[f'{k}_ss_mw'].values, m[f'{k}_bau_mw'].values
        assert (ss[1:] <= np.maximum(ss[:-1], bau[1:]) + cap + 1e-9).all()
    free = LY.project_layers(uj, p, overrides=LY.no_ramp_overrides())['mw']
    for k in LY.FLEX_TYPES:
        assert (m[f'{k}_ss_mw'] <= free[f'{k}_ss_mw'] + 1e-9).all()


@pytest.mark.parametrize('key,nb', UTILS)
def test_access_zero_with_layers_off(key, nb):
    uj, p = _utility(key, nb)
    r = LY.project_layers(uj, p, enabled={l: False for l in LY.SAVINGS_LAYERS})
    a = LY.access_summary(r)
    assert a[f'{LY.UD} avoided (MW-years)'] == 0
    assert a['Connection cost avoided by new customers ($M, undiscounted nominal)'] == 0


# ── Network block: defaults, sub-band, override order ─────────────────────────

_FIXTURE_1B09 = os.path.join(ROOT, 'tests', 'fixtures', 'layers_1b09e20.json')
NEW_LAYERS_OFF = {'wholesale_energy': False, 'transmission': False, 'losses': False, 'roe': False}
MODEL_BAU = {('bau_plan', 'basis'): 'model',          # the BAU basis before published-plan BAU,
             ('bau_plan', 'electrification_pace'): 'state_policy'}   # with uncalibrated load
# Data changed after 7c9b6e6: Con Edison's layered data-centre growth (central 0%, was 6%); the
# pinned-output tests run the current JSON with the earlier value so they still reproduce exactly
# and RG&E's (central = NYISO Gold Book Zone B large loads, was 5%) after 94992aa
DATA_SINCE_7C9B = {'ConEd': {('system_needs', 'dc_growth'): 0.06}, 'RGE': {('system_needs', 'dc_growth'): 0.05}}
# Capacity formulation before 2 Nov 2026 (the default is now 'avoided_obligation'); the pinned-output
# tests written before then run the earlier formulation, which is kept as an option
EMBEDDED = {('capacity', 'formulation'): 'embedded'}
# The earlier transmission formulation, for fixtures written before split became the default
SINGLE_TX = {('transmission', 'formulation'): 'single'}
# Defaults before 30 Dec 2026: transmission line falls with usage, efficiency energy outside the pool. Every
# pinned-output test selects them; the current defaults have their own tests
BEFORE_DEC30 = {('transmission', 'transmission_usage_recovery'): 'none', ('mechanism', 'ee_energy_in_pool'): False}
PLAN_FIXED = {('bau_plan', 'link_growth_to_load'): False}   # plan capex fixed regardless of load
SUBBAND_ON = {'subband_enabled': True, 'flex_targeting_enabled': True}


@pytest.mark.parametrize('key,nb', PINNED_UTILS)
@pytest.mark.parametrize('source', ['current_json', 'legacy_json'])
def test_network_defaults_reproduce_1b09e20(key, nb, source):
    """
    The 1b09e20 JSON (no network block) reproduces 1b09e20 exactly, and so does
    the current JSON with the constrained sub-band switched off and the
    value-stream and ROE layers (added since) disabled.
    """
    from engine.report import TIGHT_NETWORK
    fx = json.load(open(_FIXTURE_1B09))[key]
    uj, p = _utility(key, nb)
    if source == 'legacy_json':
        uj = {**uj, 'forward_assumptions': fx['forward_assumptions']}
    for name, ref in fx['runs'].items():
        scn = name.replace('_tight', '')
        cur = source == 'current_json'
        ov = {**(TIGHT_NETWORK if name.endswith('_tight') else {}), **BEFORE_DEC30}
        if cur:
            ov.update(MODEL_BAU)
            ov.update(DATA_SINCE_7C9B.get(key, {}))
            ov.update(EMBEDDED)
            ov.update(SINGLE_TX)
        r = LY.project_layers(uj, p, scenario=scn, overrides=ov or None,
                              network={'subband_enabled': False} if cur else None,
                              enabled=NEW_LAYERS_OFF if cur else None)
        _compare_fixture(r, ref, name, DATA_CHANGED.get(key) if cur else None)


@pytest.mark.parametrize('key,nb', UTILS)
@pytest.mark.parametrize('scenario', LY.SCENARIOS)
def test_headroom_used_never_exceeds_created_with_subband(key, nb, scenario):
    uj, p = _utility(key, nb)
    for nw in (SUBBAND_ON, {**SUBBAND_ON, 'subband_load_share': 0.15, 'mean_utilisation': 0.95}):
        s = LY.project_layers(uj, p, scenario=scenario, network=nw)['ss']
        tol = 1e-9
        assert (s['headroom_enable_mw'] + s['headroom_defer_mw'] <= s['headroom_created_mw'] + tol).all()
        assert (s['headroom_used_mw'] <= s['headroom_created_mw'] + tol).all()
        # only load-enabled headroom connects load sooner (efficiency is not counted)
        assert (s['enabled_mw'] <= s['headroom_enable_mw'] + tol).all()


@pytest.mark.parametrize('key,nb', UTILS)
def test_served_never_exceeds_operating_limit(key, nb):
    uj, p = _utility(key, nb)
    for nw in (SUBBAND_ON, {**SUBBAND_ON, 'subband_load_share': 0.15, 'subband_utilisation': 1.3}):
        r = LY.project_layers(uj, p, network=nw)
        for case in ('bau', 'ss'):
            d = r['band_detail'][case]
            assert (d['served_mw'] <= d['operating_limit_mw'] + d['headroom_mw'] + 1e-9).all()
            assert (d['served_mw'] <= d['demand_mw'] + 1e-9).all()
        # utilisation above the operating limit: existing load is served up to the
        # operating limit on 2026 starting capacity; the excess waits from 2026
        b = r['band_detail']['bau']
        b0 = b[(b['year'] == 2026) & (b['band'] == 'Above planning limit')].iloc[0]
        sub = r['bands'][0]
        if nw.get('subband_utilisation', 1.125) > r['operating_limit']:
            assert b0['served_mw'] == pytest.approx(r['operating_limit'] * sub['C0'])
            assert b0['upgrade_wait_mw'] > 0


def test_full_utilisation_long_lead_gives_bau_queue():
    # network mechanism under state-policy load growth (the calibrated utility-forecast load is slower)
    uj, p = _utility('DomVA', 'GridDividend_Virginia.ipynb')
    sp = {('bau_plan', 'electrification_pace'): 'state_policy'}
    base = LY.project_layers(uj, p, network={'subband_enabled': False}, overrides=sp)
    assert base['bau']['upgrade_wait_mw'].max() == 0
    r = LY.project_layers(uj, p, network={'subband_enabled': False, 'mean_utilisation': 1.0,
                                          'reinforcement_lead_years': 'high'}, overrides=sp)
    assert r['bau']['upgrade_wait_mw'].max() > 0
    assert all(b['loading0'] == pytest.approx(1.0) for b in r['bands'])


@pytest.mark.parametrize('key,nb', UTILS)
def test_subband_gives_bau_queue_and_keeps_totals(key, nb):
    """Sub-band: load above the planning limit at 2026, new load waits in BAU; total load and capacity unchanged."""
    uj, p = _utility(key, nb)
    off = LY.project_layers(uj, p, network={'subband_enabled': False})
    on = LY.project_layers(uj, p, network={'subband_enabled': True})
    sub = on['bands'][0]
    assert sub['name'] == 'Above planning limit' and sub['load_share'] == pytest.approx(0.043)
    assert sub['loading0'] == pytest.approx(1.125)
    assert sum(b['load_share'] for b in on['bands']) == pytest.approx(1.0)
    assert sum(b['C0'] for b in on['bands']) == pytest.approx(sum(b['C0'] for b in off['bands']))
    assert on['bau']['above_planning_limit_mw'].iloc[0] > 0
    avoided = LY.access_summary(on)[f'{LY.UD} avoided (MW-years)']
    if key in FALLING:       # no growth, so nothing waits and there is no wait to avoid
        assert on['bau']['upgrade_wait_mw'].max() == 0 and avoided == 0
        return
    assert on['bau']['upgrade_wait_mw'].max() > 0
    assert avoided > 0


@pytest.mark.parametrize('mean', [0.6, 0.75, 0.9, 1.0])
def test_mean_utilisation_shift(mean):
    uj, p = _utility('ConEd', 'GridDividend_NewYork.ipynb')
    for mode in ('explicit', 'generated'):
        bands = LY.project_layers(uj, p, network={'mean_utilisation': mean, 'band_mode': mode})['bands']
        cw = sum(b['capacity_share'] * b['loading0'] for b in bands) / sum(b['capacity_share'] for b in bands)
        assert cw == pytest.approx(mean, abs=1e-9)
        assert max(b['loading0'] for b in bands if not b['subband']) <= 1.0 + 1e-12


def test_network_override_order():
    """JSON < scenario network values < notebook NETWORK_OVERRIDES < per-call network."""
    import copy
    uj, p = _utility('ConEd', 'GridDividend_NewYork.ipynb')
    uj = copy.deepcopy(uj)
    fa = uj['forward_assumptions']
    get = lambda **kw: LY.resolve(fa, **kw)['network']['reinforcement_lead_years']
    assert get() == 3
    fa['scenarios']['Ambitious']['network'] = {'reinforcement_lead_years': 'low'}
    fa['scenarios']['Central']['network'] = {'reinforcement_lead_years': 4}
    assert get(scenario='Ambitious') == 2 and get(scenario='Central') == 4 and get(scenario='Cautious') == 3
    try:
        LY.NETWORK_OVERRIDES.update({'reinforcement_lead_years': 6})
        assert get(scenario='Ambitious') == 6
        assert get(scenario='Ambitious', network={'reinforcement_lead_years': 7}) == 7
    finally:
        LY.NETWORK_OVERRIDES.clear()
    assert get(scenario='Ambitious') == 2


def test_headroom_sweep_grid():
    uj, p = _utility('DomVA', 'GridDividend_Virginia.ipynb')
    sw = LY.headroom_sweep(uj, p, means=(0.7, 0.8), shares=(0.0, 0.043))
    col = f'{LY.UD} avoided (MW-years)'
    assert len(sw) == 4 * len(LY.DELAY_CASES)
    zero = sw[sw['sub-band share'] == 0]
    assert (zero[col] == 0).all()
    assert (sw[sw['sub-band share'] > 0][col] > 0).all()
    c = sw[(sw['sub-band share'] > 0) & (sw['mean utilisation'] == 0.8)].set_index('delay case')[col]
    assert c['short'] < c['central'] < c['long']


# ── Upgrade Delay for Interconnection ─────────────────────────────────────────

@pytest.mark.parametrize('key,nb', UTILS)
def test_subband_on_in_every_scenario_and_switchable(key, nb):
    import copy
    uj, p = _utility(key, nb)
    for sc in (None,) + LY.SCENARIOS:
        r = LY.project_layers(uj, p, scenario=sc)
        assert any(b['subband'] for b in r['bands'])
        assert (r['bau']['upgrade_wait_mw'].max() > 0) == (key not in FALLING)
    uj2 = copy.deepcopy(uj)
    uj2['forward_assumptions']['scenarios']['Cautious']['network'] = {'subband_enabled': False}
    assert not any(b['subband'] for b in LY.project_layers(uj2, p, scenario='Cautious')['bands'])
    assert any(b['subband'] for b in LY.project_layers(uj2, p, scenario='Central')['bands'])
    assert not any(b['subband'] for b in LY.project_layers(uj, p, network={'subband_enabled': False})['bands'])


@pytest.mark.parametrize('key,nb', UTILS)
def test_upgrade_delay_mw_years_identity(key, nb):
    """MW-years by request year (first in, first out) = sum of MW waiting over the years; avoided = BAU - SS."""
    uj, p = _utility(key, nb)
    for nw in (None, {'subband_load_share': 0.15, 'flex_targeting_enabled': True}):
        r = LY.project_layers(uj, p, network=nw)
        for case in ('bau', 'ss'):
            d = r[case]
            assert d['upgrade_delay_mw_yr'].sum() == pytest.approx(d['upgrade_wait_mw'].sum(), rel=1e-9, abs=1e-6)
        assert r['ss']['upgrade_delay_mw_yr_avoided'].sum() == pytest.approx(
            r['bau']['upgrade_delay_mw_yr'].sum() - r['ss']['upgrade_delay_mw_yr'].sum(), rel=1e-9, abs=1e-6)


def test_upgrade_delay_inputs_drive_the_wait():
    """With the backlog cleared at once, BAU waits never exceed the upgrade delay; longer delays and slower clearance wait longer."""
    uj, p = _utility('DomVA', 'GridDividend_Virginia.ipynb')
    run = lambda **nw: LY.project_layers(uj, p, network=nw)
    r = run(upgrade_delay_ordinary_years=2, upgrade_delay_large_years=2, backlog_clearance_pct=1.0)
    b = r['bau']
    later = b[(b['year'] >= 2028) & (b['year'] <= 2045) & (b['upgrade_delay_mw_affected'] > 0)]
    assert len(later) > 0 and (later['upgrade_delay_yr'] <= 2.0 + 1e-9).all() and (later['upgrade_delay_yr'] > 0).all()
    mwyr = lambda r_: r_['bau']['upgrade_delay_mw_yr'].sum()
    assert mwyr(run(upgrade_delay_ordinary_years='low', upgrade_delay_large_years='low')) < mwyr(run()) < \
        mwyr(run(upgrade_delay_ordinary_years='high', upgrade_delay_large_years='high'))
    above = lambda r_: r_['bau']['above_planning_limit_mw'].sum()
    assert above(run(backlog_clearance_pct='high')) < above(run()) < above(run(backlog_clearance_pct='low'))
    assert mwyr(run(constrained_build_priority=False)) >= mwyr(run()) - 1e-9


@pytest.mark.parametrize('key,nb', UTILS)
@pytest.mark.parametrize('scenario', LY.SCENARIOS)
def test_flexibility_never_lengthens_upgrade_delay(key, nb, scenario):
    uj, p = _utility(key, nb)
    r = LY.project_layers(uj, p, scenario=scenario, network={'subband_enabled': True})
    assert r['ss']['upgrade_delay_mw_yr'].sum() <= r['bau']['upgrade_delay_mw_yr'].sum() + 1e-9
    assert r['ss']['upgrade_delay_mw_affected'].sum() <= r['bau']['upgrade_delay_mw_affected'].sum() + 1e-9


# ── Value-stream and ROE layers ───────────────────────────────────────────────

@pytest.mark.parametrize('key,nb', UTILS)
def test_value_layers_add_savings_and_sum(key, nb):
    """Each value layer adds customer savings; the waterfall and the contributions sum to the full case."""
    uj, p = _utility(key, nb)
    lc = LY.layer_contributions(uj, p)
    tx = LY.resolve(uj['forward_assumptions'])['transmission']
    for l in LY.VALUE_LAYERS:
        if l == 'transmission' and tx['load_driven_share'] == 0:
            # split default: (b) is 0 with no load-driven investment and (a) is outside the headline
            assert lc.loc[l, 'Customer savings ($B, undiscounted nominal)'] == pytest.approx(0, abs=1e-9)
            continue
        assert lc.loc[l, 'Customer savings ($B, undiscounted nominal)'] > 0
        assert lc.loc[l, 'Monthly bill 2050 ($, nominal)'] < 0
    full = LY.project_layers(uj, p)
    sm = LY.system_summary(full)
    assert lc['Customer savings ($B, undiscounted nominal)'].sum() == pytest.approx(
        sm['Customer savings ($B, undiscounted nominal)'], abs=1e-9)
    assert lc['Shared savings earnings attributable ($B, undiscounted nominal)'].sum() == pytest.approx(
        sm['Shared savings earnings ($B, undiscounted nominal)'], abs=1e-9)
    wf = LY.waterfall(uj, p, years=(2050,)).iloc[0]
    assert wf['BAU'] + wf.drop(['BAU', 'Shared savings']).sum() == pytest.approx(wf['Shared savings'], abs=1e-9)


@pytest.mark.parametrize('key,nb', UTILS)
def test_wholesale_counts_only_load_shifting(key, nb):
    """No incremental flexible MW -> no wholesale value, even with energy efficiency (already counted)."""
    uj, p = _utility(key, nb)
    pr = uj['forward_assumptions']['layers']['programs']['params']
    ov = {('programs', f'mw_{y}_{k}'): pr[f'mw_start_{k}']['value'] for k in LY.FLEX_TYPES for y in (2035, 2050)}
    s = LY.project_layers(uj, p, overrides=ov)['ss']
    assert (s['ee_gwh'] > 0).any() and (s['wholesale_value_m'] == 0).all()


@pytest.mark.parametrize('key,nb', UTILS)
def test_losses_energy_value_only_above_average(key, nb):
    uj, p = _utility(key, nb)
    s = LY.project_layers(uj, p, overrides={('losses', 'marginal_mult_energy'): 1.0})['ss']
    assert (s['losses_energy_value_m'] == 0).all() and (s['losses_peak_value_m'] > 0).any()


@pytest.mark.parametrize('key,nb', UTILS)
def test_roe_lever(key, nb):
    """ROE +delta raises the shared-savings bill and equity return; shared savings earnings unchanged (outside the pool)."""
    uj, p = _utility(key, nb)
    c = LY.project_layers(uj, p)
    hi = LY.project_layers(uj, p, overrides={('roe', 'roe_delta'): 'high'})
    lo = LY.project_layers(uj, p, overrides={('roe', 'roe_delta'): 'low'})
    np.testing.assert_array_equal(c['ss']['avg_bill_total'].values,
                                  LY.project_layers(uj, p, enabled={'roe': False})['ss']['avg_bill_total'].values)
    assert hi['ss']['avg_bill_total'].iloc[-1] > c['ss']['avg_bill_total'].iloc[-1] > lo['ss']['avg_bill_total'].iloc[-1]
    assert hi['ss']['equity_return_m'].sum() > c['ss']['equity_return_m'].sum() > lo['ss']['equity_return_m'].sum()
    np.testing.assert_allclose(hi['ss']['shared_savings_earnings_m'], c['ss']['shared_savings_earnings_m'], atol=1e-9)
    np.testing.assert_array_equal(hi['bau']['avg_bill_total'].values, c['bau']['avg_bill_total'].values)


def test_transmission_bill_basis():
    """New York: avoided transmission lowers the delivery bill; PJM: it lowers the transmission lines."""
    off = {'transmission': False}
    for key, nb, cat in (('ConEd', 'GridDividend_NewYork.ipynb', 'avg_bill_distribution_base'),
                         ('DomVA', 'GridDividend_Virginia.ipynb', 'avg_bill_transmission')):
        uj, p = _utility(key, nb)
        on_, off_ = LY.project_layers(uj, p)['ss'], LY.project_layers(uj, p, enabled=off)['ss']
        assert on_[cat].iloc[-1] < off_[cat].iloc[-1]


# ── Code fixes after 50a3f96 (independent documentation check) ────────────────

@pytest.mark.parametrize('key,nb', UTILS)
def test_efficiency_counted_once_in_capacity(key, nb):
    """Embedded formulation: capacity MW = peak - waiting - firm flexible MW - EE MW (layer on); peak -
    waiting (layer off). Avoided obligation: each EE MW enters the obligation once, at accr_ee."""
    uj, p = _utility(key, nb)
    for on in (True, False):
        s = LY.project_layers(uj, p, enabled={'capacity': on}, overrides=EMBEDDED)['ss']
        red = (s['firm_flex_mw'] + s['ee_mw']) if on else 0.0
        mw = s['peak_mw'] - s['upgrade_wait_mw'] - red
        np.testing.assert_allclose(s['capacity_cost_m'], mw * s['capacity_price_m_per_mw_yr'], rtol=1e-9)
        assert (s['ee_mw'] > 0).any()
    o1 = LY.project_layers(uj, p, overrides={('capacity', 'accr_ee'): 1.0})['ss']
    o0 = LY.project_layers(uj, p, overrides={('capacity', 'accr_ee'): 0.0})['ss']
    np.testing.assert_allclose((o1['capacity_obligation_mw'] - o0['capacity_obligation_mw']).values, o1['ee_mw'].values,
                               rtol=1e-9, atol=1e-9)
    off = LY.project_layers(uj, p, enabled={'capacity': False})['ss']
    np.testing.assert_allclose(off['capacity_cost_m'], (off['peak_mw'] - off['upgrade_wait_mw'])
                               * off['capacity_price_m_per_mw_yr'], rtol=1e-9)


def test_dominion_demand_response_excludes_efficiency():
    """Dominion's IRP DSM MW (EE + DR) less EE at ee_kw_per_mwh: 341 MW (2025) and 1,076 MW (2030)."""
    uj, _ = _utility('DomVA', 'GridDividend_Virginia.ipynb')
    pr = uj['forward_assumptions']['layers']['programs']['params']
    k = pr['ee_kw_per_mwh']['central']
    assert pr['mw_start_dr']['value'] == pytest.approx(341 - 1462 * k, abs=0.05)
    assert pr['mw_2035_dr']['central'] == pytest.approx(1076 - 3011 * k, abs=0.05)


@pytest.mark.parametrize('key,nb', UTILS)
def test_flexible_connections_counted_once(key, nb):
    """Connection cost avoided credits only MW connected sooner, never flexible-connection MW (already headroom)."""
    uj, p = _utility(key, nb)
    r = LY.project_layers(uj, p)
    s, a = r['ss'], r['assumptions']
    t = s['year'].values - 2026
    new = np.diff(np.maximum.accumulate(s['enabled_mw'].values), prepend=0.0)
    exp = (new * a['system_needs']['dist_upgrade_cost_per_mw'] * a['load_enabled']['customer_funded_share']
           * (1 + a['projection']['inflation_rate']) ** t)
    np.testing.assert_allclose(s['connection_cost_avoided_m'], exp, rtol=1e-9, atol=1e-9)
    # large loads outside the core path leave only EV hubs on flexible connections, and PPL's forecast has no
    # electrification growth: use the state-policy pace there
    ov = {('bau_plan', 'electrification_pace'): 'state_policy'} if 'large_load' in uj['forward_assumptions'] else None
    off = LY.project_layers(uj, p, enabled={'deferral': False, 'load_enabled': False}, overrides=ov)['ss']
    assert (off['flex_conn_mw'] > 0).any()
    assert off['connection_cost_avoided_m'].abs().sum() == 0


@pytest.mark.parametrize('key,nb', UTILS)
def test_earnings_attributed_in_proportion_to_pool(key, nb):
    uj, p = _utility(key, nb)
    lc = LY.layer_contributions(uj, p)
    full = LY.project_layers(uj, p)['ss']['shared_savings_earnings_m'].sum() / 1e3
    for basis in ('undiscounted nominal', 'NPV 3%, 2026 $'):
        attr = lc[f'Shared savings earnings attributable ($B, {basis})']
        pool = lc[f'Savings pool contribution ($B, {basis})']
        np.testing.assert_allclose(attr.values, (pool / pool.sum() * attr.sum()).values, rtol=1e-9, atol=1e-12)
    assert lc['Shared savings earnings attributable ($B, undiscounted nominal)'].sum() == pytest.approx(full, rel=1e-9)
    # deferral lowers what customers pay, so it earns a positive share wherever the pool earns anything
    # (United Illuminating's Central pool is negative in every year: no earnings to attribute)
    if key in PINNED or full > 0:
        assert lc.loc['deferral', 'Shared savings earnings attributable ($B, undiscounted nominal)'] > 0


@pytest.mark.parametrize('key,nb', UTILS)
def test_efficiency_not_counted_as_connected_sooner(key, nb):
    """With deferral and load enabled off, efficiency connects nobody and is charged no connection cost."""
    uj, p = _utility(key, nb)
    s = LY.project_layers(uj, p, enabled={'deferral': False, 'load_enabled': False})['ss']
    assert (s['ee_mw'] > 0).any()
    for col in ('enabled_mw', 'conn_capex_m', 'connection_cost_avoided_m', 'electrification_gwh_brought_forward'):
        assert s[col].abs().sum() == 0, col


def test_capex_pool_basis_removed():
    uj, p = _utility('ConEd', 'GridDividend_NewYork.ipynb')
    with pytest.raises(TypeError):
        LY.project_layers(uj, p, pool_basis='capex')
    fa = json.loads(json.dumps(uj['forward_assumptions']))
    fa['layers']['mechanism']['params']['pool_basis']['value'] = 'capex'
    with pytest.raises(ValueError):
        LY.project_layers({**uj, 'forward_assumptions': fa}, p)
    assert 'customer_credit_m' not in LY.project_layers(uj, p)['ss'].columns


@pytest.mark.parametrize('key,nb', UTILS)
def test_settings_are_labelled_setting(key, nb):
    """Every forward_assumptions input whose source says it is a setting carries status 'setting'."""
    uj, _ = _utility(key, nb)
    fa = uj['forward_assumptions']
    groups = [fa['projection'], fa['network']['params']] + [l.get('params', {}) for l in fa['layers'].values()]
    wrong = [n for g in groups for n, sp in g.items()
             if isinstance(sp, dict) and str(sp.get('source', '')).startswith('Setting') and sp.get('status') != 'setting']
    assert not wrong, wrong
    for n in ('transition_year', 'existing_capitalised'):
        assert fa['layers']['programs']['params'][n]['status'] == 'setting'


def test_pepco_capacity_prices_aligned():
    """Pepco's carve-out and capacity layer start from the same year-zero price ($/MW-day x 365 / 1e6)."""
    uj, _ = _utility('PepcoMD', 'GridDividend_Maryland.ipynb')
    fa = uj['forward_assumptions']
    layer = fa['layers']['capacity']['params']['price_m_per_mw_yr']['value']
    assert layer == pytest.approx(fa['capacity_carve_out']['price_usd_per_mw_day'] * 365 / 1e6, rel=1e-6)


# ── Published-plan BAU ────────────────────────────────────────────────────────

_FIXTURE_23FE = os.path.join(ROOT, 'tests', 'fixtures', 'layers_23fec60_model_bau.json')


@pytest.mark.parametrize('key,nb', PINNED_UTILS)
def test_model_bau_basis_reproduces_23fec60(key, nb):
    """With bau_plan.basis = 'model' the current JSON reproduces the layered outputs at 23fec60 exactly."""
    ref = json.load(open(_FIXTURE_23FE))['runs'][key]
    uj, p = _utility(key, nb)
    for sc, cols in ref.items():
        r = LY.project_layers(uj, p, scenario=sc, overrides={**MODEL_BAU, **DATA_SINCE_7C9B.get(key, {}), **EMBEDDED, **SINGLE_TX, **BEFORE_DEC30})
        for col, d in cols.items():
            for case in ('bau', 'ss'):
                exp = np.array([np.nan if v is None else v for v in d[case]], float)
                np.testing.assert_array_equal(r[case][col].values, exp, err_msg=f'{sc} {col} {case}')


@pytest.mark.parametrize('key,nb', UTILS)
def test_published_plan_capex_and_beyond_paths(key, nb):
    """BAU capex = the published plan in plan years; beyond it, the three paths behave as specified."""
    uj, p = _utility(key, nb)
    bp = uj['forward_assumptions']['bau_plan']['params']
    yrs, plan = bp['plan_years']['value'], bp['plan_dist_capex_m']['value']
    b = LY.project_layers(uj, p, overrides=PLAN_FIXED)['bau'].set_index('year')
    np.testing.assert_allclose(b.loc[yrs, 'capex_m'].values, plan, rtol=1e-12)
    np.testing.assert_allclose(b.loc[yrs, 'plan_capex_m'].values, plan, rtol=1e-12)
    runs = {path: LY.project_layers(uj, p, overrides={**PLAN_FIXED, ('bau_plan', 'beyond_path'): path})['bau'].set_index('year')
            for path in LY.BEYOND_PATHS}
    g_plan = (bp['plan_cagr_override']['value'] if 'plan_cagr_override' in bp
              else (plan[-1] / plan[0]) ** (1 / (len(plan) - 1)) - 1)
    c = runs['continue']['capex_m']
    np.testing.assert_allclose(c.loc[2050] / c.loc[yrs[-1]], (1 + g_plan) ** (2050 - yrs[-1]), rtol=1e-9)
    # taper: after taper_year capex grows with nominal network peak growth, like the policy path's formula
    infl = uj['forward_assumptions']['projection']['inflation_rate']['value']
    tp, dn = runs['taper'], b['network_demand_mw']
    ty = bp['taper_year']['central']
    sysdf = LY.project_layers(uj, p, overrides=PLAN_FIXED)['system'].set_index('year')['net_peak_mw']
    for y in (ty + 1, 2050):
        assert tp.loc[y, 'capex_m'] / tp.loc[y - 1, 'capex_m'] == pytest.approx(sysdf.loc[y] / sysdf.loc[y - 1] * (1 + infl), rel=1e-9)
    # policy: from the first year after the plan, nominal network peak growth with electrification at high
    run = LY.project_layers(uj, p, overrides=PLAN_FIXED)
    a_hi = {**run['assumptions'], 'system_needs': {**run['assumptions']['system_needs'],
            'electrification_growth': uj['forward_assumptions']['layers']['system_needs']['params']['electrification_growth']['high']}}
    hi = LY.system_path(p, a_hi, True).set_index('year')['net_peak_mw']
    pol = runs['policy']['capex_m']
    for y in (yrs[-1] + 1, 2040, 2050):
        assert pol.loc[y] / pol.loc[y - 1] == pytest.approx(hi.loc[y] / hi.loc[y - 1] * (1 + infl), rel=1e-9)
    # model basis is still selectable and differs
    m = LY.project_layers(uj, p, overrides=MODEL_BAU)['bau'].set_index('year')
    assert m.loc[2026, 'capex_m'] == p['annual_capex_m']


@pytest.mark.parametrize('key,nb', UTILS)
def test_plan_capex_avoidance_by_category(key, nb):
    """SS capex = plan - avoided; growth avoided <= share x cap; replacement and grid mod at their addressable shares."""
    uj, p = _utility(key, nb)
    r = LY.project_layers(uj, p)
    b, s, a = r['bau'].set_index('year'), r['ss'].set_index('year'), r['assumptions']['bau_plan']
    av = b['capex_m'] - s['capex_m']
    np.testing.assert_allclose(b['capex_m'].values, b[[f'plan_{c}_capex_m' for c in LY.PLAN_CATEGORIES]].sum(axis=1).values, rtol=1e-12)
    parts = s[['capex_avoided_growth_m', 'capex_avoided_replacement_m', 'capex_avoided_gridmod_m', 'capex_avoided_other_m']].sum(axis=1)
    np.testing.assert_allclose(av.values, parts.values, rtol=1e-9, atol=1e-9)
    assert (s['capex_avoided_growth_m'] <= b['plan_growth_capex_m'] * a['addressable_growth'] + 1e-9).all()
    full = 2028 + int(a['addressable_ramp_years'])
    np.testing.assert_allclose(s.loc[full:, 'capex_avoided_replacement_m'],
                               b.loc[full:, 'plan_replacement_capex_m'] * a['addressable_replacement'], rtol=1e-9)
    assert (s.loc[:2027, ['capex_avoided_growth_m', 'capex_avoided_replacement_m']].values == 0).all()
    off = LY.project_layers(uj, p, enabled={'deferral': False})
    np.testing.assert_allclose(off['ss']['capex_m'].values, off['bau']['capex_m'].values, rtol=1e-12)


@pytest.mark.parametrize('key,nb', UTILS)
def test_transmission_follows_its_own_plan(key, nb):
    """PJM utilities: the transmission line follows the plan's transmission rate base per MW of peak; New York: no line."""
    uj, p = _utility(key, nb)
    r = LY.project_layers(uj, p)
    bp = uj['forward_assumptions']['bau_plan']['params']
    b = r['bau'].set_index('year')
    if 'transmission_plan_rate_base_m' not in bp:
        assert (b['avg_bill_transmission'] == 0).all()
        return
    yrs, rb = bp['transmission_plan_years']['value'], bp['transmission_plan_rate_base_m']['value']
    pk = r['system'].set_index('year')['peak_mw']
    y = yrs[-1]
    cs = pd.Series(_core_share(uj, r['bau']), index=b.index)     # large loads that share the cost dilute the core line
    exp = (rb[yrs.index(y)] / pk.loc[y]) / (rb[yrs.index(2026)] / pk.loc[2026]) * cs.loc[y] / cs.loc[2026]
    assert b.loc[y, 'bill_transmission'] / b.loc[2026, 'bill_transmission'] == pytest.approx(exp, rel=1e-9)


@pytest.mark.parametrize('key,nb', UTILS)
def test_long_run_capacity_price(key, nb):
    """The long-run price path reaches the long-run cost of new entry (inflated) by long_run_year."""
    uj, p = _utility(key, nb)
    cap = uj['forward_assumptions']['layers']['capacity']['params']
    infl = uj['forward_assumptions']['projection']['inflation_rate']['value']
    r = LY.project_layers(uj, p, overrides={('capacity', 'price_path'): 'long_run'})['bau'].set_index('year')
    ly, lr = cap['long_run_year']['value'], cap['long_run_price_m_per_mw_yr']['value']
    exp = lr * (1 + infl) ** (ly - cap['long_run_price_year']['value'])
    assert r.loc[ly, 'capacity_price_m_per_mw_yr'] == pytest.approx(exp, rel=1e-9)
    today = LY.project_layers(uj, p)['bau'].set_index('year')
    assert r.loc[2050, 'capacity_cost_m'] > today.loc[2050, 'capacity_cost_m']


def test_coned_data_centre_growth_matches_forecasts():
    """Con Edison's central data-centre growth is 0% (CECONY forecast 0.7%/yr peak growth; Zone J flat in the Gold Book)."""
    uj, p = _utility('ConEd', 'GridDividend_NewYork.ipynb')
    sn = uj['forward_assumptions']['layers']['system_needs']['params']['dc_growth']
    assert sn['central'] == 0.0 and sn['status'] == 'derived'
    pk = LY.project_layers(uj, p)['system'].set_index('year')['peak_mw']
    # remaining system peak growth comes from baseline growth and electrification, not data centres
    assert (pk[2030] / pk[2026]) ** 0.25 - 1 < 0.015


def test_rge_plan_from_rate_case():
    """RG&E's plan covers 2026-2031 (Case 25-E-0379) and sums to the filed electric total, net of hydro, plus common."""
    uj, _ = _utility('RGE', 'GridDividend_NewYork.ipynb')
    bp = uj['forward_assumptions']['bau_plan']['params']
    assert bp['plan_years']['value'] == list(range(2026, 2032))
    hydro, common = 14735 / 336163, 471.6 * 0.7139
    assert sum(bp['plan_dist_capex_m']['value']) == pytest.approx(5060 * (1 - hydro) + common, abs=0.5)


@pytest.mark.parametrize('key,nb', UTILS)
def test_plan_growth_capex_linked_to_load(key, nb):
    """Linked: plan-year growth capex = plan x growth share x cumulative model growth / cumulative plan growth; other categories on plan."""
    uj, p = _utility(key, nb)
    bp = uj['forward_assumptions']['bau_plan']['params']
    if key in ('PPL', 'DLC', 'MetEd', 'Penelec', 'WestPenn'):     # plan load growth is about zero or negative, so a ratio to it is not meaningful: plan years stay on plan
        assert bp['link_growth_to_load']['value'] is False and bp['plan_load_growth']['value'] < 0.002
        b = LY.project_layers(uj, p)['bau'].set_index('year')
        np.testing.assert_allclose(b.loc[bp['plan_years']['value'], 'capex_m'], bp['plan_dist_capex_m']['value'], rtol=1e-12)
        return
    assert bp['link_growth_to_load']['value'] is True
    yrs, plan, g = bp['plan_years']['value'], bp['plan_dist_capex_m']['value'], bp['plan_load_growth']['value']
    cs = bp['category_shares']
    sh = dict(zip(LY.PLAN_CATEGORIES, cs.get('value', cs.get('central'))))
    r = LY.project_layers(uj, p)
    b, pk = r['bau'].set_index('year'), r['system'].set_index('year')['peak_mw']
    for y, cp in zip(yrs, plan):
        t = y - 2026
        sc = 1.0 if t == 0 else max(0.0, (pk[y] / pk[2026] - 1) / ((1 + g) ** t - 1))
        assert b.loc[y, 'plan_growth_capex_m'] == pytest.approx(cp * sh['growth'] * sc, rel=1e-9)
        for c in ('replacement', 'gridmod', 'other'):
            assert b.loc[y, f'plan_{c}_capex_m'] == pytest.approx(cp * sh[c], rel=1e-12)
    fixed = LY.project_layers(uj, p, overrides=PLAN_FIXED)['bau'].set_index('year')
    np.testing.assert_allclose(fixed.loc[yrs, 'capex_m'].values, plan, rtol=1e-12)
    # more model load growth than the plan assumes -> more growth capex, and vice versa
    if pk[yrs[-1]] / pk[2026] - 1 > (1 + g) ** (yrs[-1] - 2026) - 1:
        assert b.loc[yrs[-1], 'capex_m'] > fixed.loc[yrs[-1], 'capex_m']
    else:
        assert b.loc[yrs[-1], 'capex_m'] <= fixed.loc[yrs[-1], 'capex_m']


def test_rge_data_centres_follow_gold_book_zone_b():
    """RG&E central data-centre load = 300 MW + Gold Book Zone B large-load MW added since 2026 x RG&E share of Zone B; high 5%/yr."""
    uj, p = _utility('RGE', 'GridDividend_NewYork.ipynb')
    sy = LY.project_layers(uj, p)['system'].set_index('year')['dc_mw']
    sh = 1050 / 1828                                  # RG&E share of the Zone B peak
    added = {2026: 0, 2027: 0, 2028: round(150 * sh, 1), 2029: round(280 * sh, 1), 2030: round(400 * sh, 1),
             2040: round(400 * sh, 1), 2050: round(400 * sh, 1)}
    for y, mw in added.items():
        assert sy[y] == pytest.approx(p['dc_load_mw_start'] + mw)
    hi = LY.project_layers(uj, p, overrides={('system_needs', 'dc_growth'): 'high'})['system'].set_index('year')['dc_mw']
    assert hi[2050] == pytest.approx(p['dc_load_mw_start'] * 1.05 ** 24)


@pytest.mark.parametrize('key,nb', UTILS)
def test_utility_forecast_pace_calibrates_load(key, nb):
    """Central pace: system peak growth over the plan years equals the plan's forecast, so the scale factor is 1.0 at plan end."""
    uj, p = _utility(key, nb)
    bp = uj['forward_assumptions']['bau_plan']['params']
    assert bp['electrification_pace']['value'] == 'utility_forecast'
    end, g = bp['plan_years']['value'][-1], bp['plan_load_growth']['value']
    r = LY.project_layers(uj, p)
    pk = r['system'].set_index('year')['peak_mw']
    assert (pk[end] / pk[2026]) ** (1 / (end - 2026)) - 1 == pytest.approx(g, abs=1e-9)
    assert r['bau'].set_index('year').loc[end, 'plan_growth_scale'] == pytest.approx(1.0, abs=1e-6)
    c = r['load_calibration']
    assert c['electrification_multiplier'] >= 0
    sp = LY.project_layers(uj, p, overrides={('bau_plan', 'electrification_pace'): 'state_policy'})
    assert sp['load_calibration']['electrification_multiplier'] == 1.0


def test_electrification_pace_table():
    uj, p = _utility('PepcoMD', 'GridDividend_Maryland.ipynb')
    t = LY.electrification_pace_table(uj, p)
    assert len(t) == 6
    for sc in LY.SCENARIOS:
        u, s = t.loc[(sc, 'utility_forecast')], t.loc[(sc, 'state_policy')]
        assert s['Additional opportunity, customer savings ($B, undiscounted nominal)'] == pytest.approx(
            s['Customer savings ($B, undiscounted nominal)'] - u['Customer savings ($B, undiscounted nominal)'])


# ── Additional savings objective ──────────────────────────────────────────────

@pytest.mark.parametrize('key,nb', UTILS)
def test_objective_zero_is_a_no_op(key, nb):
    """At the default 0% every output equals the run with the objective layer switched off."""
    uj, p = _utility(key, nb)
    assert uj['forward_assumptions']['layers']['objective']['params']['objective_pct']['central'] == 0.0
    a = LY.project_layers(uj, p)
    b = LY.project_layers(uj, p, enabled={'objective': False})
    for case in ('bau', 'ss'):
        for col in b[case].columns:
            np.testing.assert_array_equal(a[case][col].values, b[case][col].values, err_msg=f'{case} {col}')
    assert (a['ss']['objective_saving_m'] == 0).all()


@pytest.mark.parametrize('key,nb', UTILS)
@pytest.mark.parametrize('base', LY.OBJECTIVE_BASES)
def test_objective_savings_rise_with_level(key, nb, base):
    uj, p = _utility(key, nb)
    cs, earn = [], []
    for pct in (0.0, 0.025, 0.05, 0.10):
        r = LY.project_layers(uj, p, overrides={('objective', 'objective_pct'): pct, ('objective', 'objective_base'): base})
        sm = LY.system_summary(r)
        cs.append(sm['Customer savings ($B, undiscounted nominal)'])
        earn.append(sm['Shared savings earnings ($B, undiscounted nominal)'])
        assert (r['bau']['objective_saving_m'] == 0).all()           # BAU is untouched
    assert all(x < y for x, y in zip(cs, cs[1:])), cs
    assert all(x <= y for x, y in zip(earn, earn[1:])), earn


def test_objective_capex_base_flows_through_rate_base():
    uj, p = _utility('ConEd', 'GridDividend_NewYork.ipynb')
    ov = {('objective', 'objective_pct'): 0.05, ('objective', 'objective_base'): 'capex_plan'}
    r, c = LY.project_layers(uj, p, overrides=ov), LY.project_layers(uj, p)
    s, s0 = r['ss'].set_index('year'), c['ss'].set_index('year')
    assert s.loc[2026, 'objective_level'] == 0 and s.loc[2027, 'objective_level'] == pytest.approx(0.05 / 3)
    assert s.loc[2029, 'objective_level'] == pytest.approx(0.05)
    # capex falls by the objective, rate base by its accumulation; the RR saving equals the RR difference
    np.testing.assert_allclose((s0['capex_m'] - s['capex_m']).values, s['objective_gross_m'].values, rtol=1e-9, atol=1e-9)
    assert s.loc[2050, 'wires_rate_base_m'] < s0.loc[2050, 'wires_rate_base_m']
    np.testing.assert_allclose((s0['rr_dist_m'] - s['rr_dist_m']).values, s['objective_saving_m'].values, rtol=1e-7, atol=1e-6)


def test_objective_persistence_fades():
    uj, p = _utility('PepcoMD', 'GridDividend_Maryland.ipynb')
    r = LY.project_layers(uj, p, overrides={('objective', 'objective_pct'): 0.05, ('objective', 'objective_persistence'): 5})
    lv = r['ss'].set_index('year')['objective_level']
    assert lv[2029] == pytest.approx(0.05) and lv[2031] == pytest.approx(0.03) and lv[2034] == 0


# ── Mechanism options: fast start and customer dividend advance ───────────────

NEW_MECH = ('fast_start', 'near_term_ramp_capacity', 'near_term_ramp_programs_mw', 'near_term_ramp_addressable',
            'advance_enabled', 'advance_start_year', 'advance_sizing_fraction', 'advance_sizing_scenario',
            'advance_credit_years', 'advance_financing', 'advance_securitized_rate', 'advance_cap')
ADV = {('mechanism', 'advance_enabled'): True}


@pytest.mark.parametrize('key,nb', UTILS)
def test_mechanism_option_defaults_change_nothing(key, nb):
    """Defaults (fast start off, ramps null, advance off) give exactly the outputs of a JSON without the new inputs."""
    import copy
    uj, p = _utility(key, nb)
    mp = uj['forward_assumptions']['layers']['mechanism']['params']
    assert all(k in mp for k in NEW_MECH) and mp['fast_start']['value'] is False and mp['advance_enabled']['value'] is False
    uj0 = copy.deepcopy(uj)
    for k in NEW_MECH:
        del uj0['forward_assumptions']['layers']['mechanism']['params'][k]
    for sc in LY.SCENARIOS:
        a, b = LY.project_layers(uj, p, scenario=sc), LY.project_layers(uj0, p, scenario=sc)
        for case in ('bau', 'ss'):
            for col in b[case].columns:
                np.testing.assert_array_equal(a[case][col].values, b[case][col].values, err_msg=f'{sc} {case} {col}')
        assert a['advance'] is None and (a['ss']['advance_credit_m'] == 0).all()


@pytest.mark.parametrize('key,nb', UTILS)
def test_fast_start_first_savings_year_2027(key, nb):
    uj, p = _utility(key, nb)
    base = LY.project_layers(uj, p)['ss'].set_index('year')
    fs = LY.project_layers(uj, p, overrides={('mechanism', 'fast_start'): True})
    s, b = fs['ss'].set_index('year'), fs['bau']
    assert base.loc[2027, 'ee_gwh'] == 0 and base.loc[2027, 'new_program_spend_m'] == 0
    assert s.loc[2027, 'ee_gwh'] > 0 and s.loc[2027, 'new_program_spend_m'] > 0 and s.loc[2027, 'savings_pool_m'] != 0
    assert s.loc[2027, 'program_bill_cost_m'] == 0          # core surcharges leave the bill in 2027
    np.testing.assert_array_equal(b['avg_bill_total'].values, LY.project_layers(uj, p)['bau']['avg_bill_total'].values)


def test_near_term_ramps():
    uj, p = _utility('ConEd', 'GridDividend_NewYork.ipynb')
    pr = uj['forward_assumptions']['layers']['programs']['params']
    ov = {('mechanism', 'fast_start'): True, **LY.no_ramp_overrides(),
          ('mechanism', 'near_term_ramp_programs_mw'): {'2027': 0.5}}
    m = LY.project_layers(uj, p, overrides=ov)['mw'].set_index('year')
    st, tg = pr['mw_start_dr']['value'], pr['mw_2035_dr']['central']
    assert m.loc[2027, 'dr_ss_mw'] == pytest.approx(st + 0.5 * (tg - st))
    r = LY.project_layers(uj, p, overrides={('mechanism', 'near_term_ramp_capacity'): {'2028': 0.0}})
    s = r['ss'].set_index('year')
    assert s.loc[2028, 'capacity_obligation_mw'] == 0 and s.loc[2029, 'capacity_obligation_mw'] > 0
    r = LY.project_layers(uj, p, overrides={('mechanism', 'near_term_ramp_capacity'): {'2028': 0.0}, **EMBEDDED})
    s = r['ss'].set_index('year')
    assert s.loc[2028, 'peak_reduction_mw'] == 0 and s.loc[2029, 'peak_reduction_mw'] > 0
    r = LY.project_layers(uj, p, overrides={('mechanism', 'near_term_ramp_addressable'): {'2028': 1.0}})
    s, b = r['ss'].set_index('year'), r['bau'].set_index('year')
    ad = r['assumptions']['bau_plan']['addressable_replacement']
    assert s.loc[2028, 'capex_avoided_replacement_m'] == pytest.approx(b.loc[2028, 'plan_replacement_capex_m'] * ad)


@pytest.mark.parametrize('key,nb', UTILS)
@pytest.mark.parametrize('fin', ['utility_regulatory_asset', 'securitized'])
def test_advance_npv_equals_recoveries_plus_financing(key, nb, fin):
    """Credits + financing - recoveries = 2050 balance; PV at the financing rate: credits = recoveries + balance."""
    uj, p = _utility(key, nb)
    r = LY.project_layers(uj, p, scenario='Central', overrides={**ADV, ('mechanism', 'advance_financing'): fin})
    s, ad = r['ss'], r['advance']
    c, rec, f, bal = (s[k].values for k in ('advance_credit_m', 'advance_recovery_m', 'advance_financing_m', 'advance_balance_m'))
    assert c.sum() + f.sum() - rec.sum() == pytest.approx(bal[-1], abs=1e-6)
    d = (1 + ad['rate']) ** -np.arange(len(LY.YEARS))
    assert (c * d).sum() == pytest.approx((rec * d).sum() + bal[-1] * d[-1], rel=1e-9, abs=1e-6)
    assert ad['rate'] == (p['wacc'] if fin == 'utility_regulatory_asset' else 0.04)
    if fin == 'utility_regulatory_asset':
        np.testing.assert_allclose(s['advance_return_m'].values, f)
    else:
        assert (s['advance_return_m'] == 0).all()


@pytest.mark.parametrize('key,nb', UTILS)
@pytest.mark.parametrize('src', LY.ADVANCE_SOURCES)
def test_advance_sizing_cap_and_true_up(key, nb, src):
    uj, p = _utility(key, nb)
    r = LY.project_layers(uj, p, scenario='Cautious', overrides={**ADV, ('mechanism', 'advance_recovery_source'): src})
    s, b, ad = r['ss'], r['bau'], r['advance']
    assert ad['financing'] == 'securitized' and ad['rate'] == 0.04 and ad['sizing_basis'] == 'recoverable'
    d = 1.04 ** -np.arange(len(LY.YEARS))
    base = np.array(ad['recoverable_base_m'])
    assert ad['size_m'] == pytest.approx(0.5 * (base * d).sum(), rel=1e-12)
    pc = np.array(ad['planned_credit_m'])
    assert (pc * d).sum() == pytest.approx(ad['size_m'], rel=1e-9)
    # a pool that is never positive (United Illuminating, Cautious) sizes no advance from the pool
    if key in PINNED or base.sum() > 0:
        assert pc[LY.YEARS.index(2027)] > 0
    else:
        assert ad['size_m'] == 0 and (pc == 0).all()
    assert pc[LY.YEARS.index(2026)] == 0
    # cap: customers' total net saving is never negative in a recovery year; no residential bill above BAU
    cust = LY._customer_saving_yearly(r)
    assert (cust[s['advance_recovery_m'].values > 0] >= -1e-6).all()
    # (United Illuminating, Cautious: the bill is $0.01 above BAU in 2041-2043 without the advance too)
    no_adv = LY.project_layers(uj, p, scenario='Cautious')['ss']['avg_bill_total'].values
    assert (s['avg_bill_total'].values <= np.maximum(b['avg_bill_total'].values, no_adv) + 1e-9).all()
    # true-up: a planned credit is paid unless last year's balance was above schedule
    sched, bal, cr = s['advance_schedule_m'].values, s['advance_balance_m'].values, s['advance_credit_m'].values
    for t in range(1, len(LY.YEARS)):
        if pc[t] > 0:
            assert (cr[t] == 0) == (bal[t - 1] > sched[t - 1] + 1e-9), LY.YEARS[t]


@pytest.mark.parametrize('key,nb', UTILS)
@pytest.mark.parametrize('src', LY.ADVANCE_SOURCES)
@pytest.mark.parametrize('fin', LY.ADVANCE_FINANCING)
def test_advance_cautious_sized_and_realized_clears(key, nb, src, fin):
    """Sized on Cautious recoverable savings and realized Cautious: no balance left in 2050 (within rounding), unless
    the cap that keeps the average residential bill at or below BAU stops recovery (Pepco, United Illuminating, Penelec and West Penn Power, where
    the monthly saving no longer counts transmission cost nobody avoids). Without the cap it clears everywhere."""
    uj, p = _utility(key, nb)
    ov = {**ADV, ('mechanism', 'advance_recovery_source'): src, ('mechanism', 'advance_financing'): fin}
    r = LY.project_layers(uj, p, scenario='Cautious', overrides=ov)
    if key in ('PepcoMD', 'UI_CT', 'Penelec', 'WestPenn'):
        assert r['ss']['advance_balance_m'].iloc[-1] > 1
        r = LY.project_layers(uj, p, scenario='Cautious', overrides={**ov, ('mechanism', 'advance_cap'): False})
    assert abs(r['ss']['advance_balance_m'].iloc[-1]) < 1e-3
    if key in PINNED or np.sum(r['advance']['recoverable_base_m']) > 0:
        assert r['ss']['advance_credit_m'].sum() > 0
    else:                                   # nothing recoverable (pool never positive): no credit
        assert r['ss']['advance_credit_m'].sum() == 0


# ── Capacity formulation ('avoided_obligation' default since 2 Nov 2026; 'embedded' option) ─

OBL = {('capacity', 'formulation'): 'avoided_obligation'}
_FIXTURE_212E = os.path.join(ROOT, 'tests', 'fixtures', 'layers_212efce_capacity.json')


@pytest.mark.parametrize('key,nb', UTILS)
def test_capacity_formulation_default_avoided_obligation(key, nb):
    """The JSON default is the avoided-obligation formulation; suppression is off; every new input has a
    status; local coincidence is in the tornado (0.5 to 1.0)."""
    uj, _ = _utility(key, nb)
    cp = uj['forward_assumptions']['layers']['capacity']['params']
    assert cp['formulation']['value'] == 'avoided_obligation'
    assert cp['suppression_enabled']['value'] is False
    for k in LY.CAPACITY_OBLIGATION_PARAMS:
        if k in cp:
            assert cp[k]['status'] in ('sourced', 'derived', '_VERIFY', 'setting'), k
    assert ('capacity', 'local_coincidence') in LY.assumption_keys(uj['forward_assumptions'])
    assert (cp['local_coincidence']['low'], cp['local_coincidence']['high']) == (0.5, 1.0)
    # obligation-only inputs stay out of the tornado when the formulation is 'embedded'
    fa = json.loads(json.dumps(uj['forward_assumptions']))
    fa['layers']['capacity']['params']['formulation']['value'] = 'embedded'
    assert not [k for k in LY.assumption_keys(fa) if k[0] == 'capacity' and k[1] in LY.CAPACITY_OBLIGATION_PARAMS]


@pytest.mark.parametrize('key,nb', PINNED_UTILS)
def test_capacity_formulations_reproduce_212efce(key, nb):
    """The default reproduces 212efce's avoided-obligation runs exactly; the embedded option reproduces
    that commit's default runs exactly (both with the transmission formulation of that time, 'single')."""
    ref = json.load(open(_FIXTURE_212E))['runs'][key]
    uj, p = _utility(key, nb)
    for sc, forms in ref.items():
        for form, cols in forms.items():
            r = LY.project_layers(uj, p, scenario=sc, overrides={**(EMBEDDED if form == 'embedded' else {}), **SINGLE_TX, **BEFORE_DEC30})
            for col, d in cols.items():
                for case in ('bau', 'ss'):
                    np.testing.assert_array_equal(r[case][col].values, np.array(d[case]), err_msg=f'{sc} {form} {col} {case}')


@pytest.mark.parametrize('key,nb', UTILS)
def test_capacity_obligation_neutral_settings_reproduce_embedded(key, nb):
    """With accreditation = the programs derates, coincidence 1, obligation 1, no lag and the bill-line
    price, the avoided-obligation formulation gives the embedded results."""
    uj, p = _utility(key, nb)
    neutral = {**OBL, ('capacity', 'obligation_factor'): 1.0, ('capacity', 'secondary_obligation_factor'): 0.0,
               ('capacity', 'system_coincidence'): 1.0, ('capacity', 'local_coincidence'): 1.0,
               ('capacity', 'accr_ee'): 1.0, ('capacity', 'auction_lag_years'): 0,
               ('capacity', 'avoided_price_path'): 'today', ('capacity', 'accr_storage_by_duration'): None}
    for k in LY.FLEX_TYPES:
        neutral[('capacity', f'accr_{k}')] = None
    for sc in LY.SCENARIOS:
        e = LY.project_layers(uj, p, scenario=sc, overrides=EMBEDDED)
        o = LY.project_layers(uj, p, scenario=sc, overrides=neutral)
        for c in ('capacity_cost_m', 'avg_bill_total', 'bill_total', 'shared_savings_earnings_m', 'rr_m'):
            np.testing.assert_allclose(o['ss'][c].values, e['ss'][c].values, rtol=1e-9, atol=1e-9, err_msg=c)


@pytest.mark.parametrize('key,nb', UTILS)
def test_capacity_obligation_identities(key, nb):
    """BAU is unchanged; the credit is the obligation lagged by the auction cycle, x obligation factor x the
    long-run avoided price; the capacity bill line falls with the capacity cost; no suppression unless enabled."""
    uj, p = _utility(key, nb)
    e = LY.project_layers(uj, p, scenario='Central', overrides=EMBEDDED)
    o = LY.project_layers(uj, p, scenario='Central', overrides=OBL)
    a = o['assumptions']['capacity']
    for c in ('capacity_cost_m', 'avg_bill_total', 'bill_total', 'rr_m'):
        np.testing.assert_allclose(o['bau'][c].values, e['bau'][c].values, rtol=1e-12, err_msg=c)
    s = o['ss']
    lag = int(a['auction_lag_years'])
    obl = s['capacity_obligation_mw'].values
    credit = np.minimum(np.r_[np.zeros(lag), obl[:len(obl) - lag]], s['peak_mw'].values)
    assert np.all(s['peak_reduction_mw'].values <= credit + 1e-9)
    mult = a['obligation_factor'] + (a.get('secondary_obligation_factor') or 0) * (a.get('secondary_price_ratio') or 0)
    np.testing.assert_allclose(s['capacity_avoided_m'].values,
                               s['peak_reduction_mw'].values * mult * s['capacity_avoided_price_m_per_mw_yr'].values,
                               rtol=1e-12)
    assert (s['peak_reduction_mw'].values[:lag] == 0).all()
    assert (s['capacity_suppression_m'] == 0).all()
    # long-run path reached by long_run_year
    y = int(a['long_run_year'])
    lr = a['long_run_price_m_per_mw_yr'] * (1 + o['assumptions']['projection']['inflation_rate']) ** (y - int(a['long_run_price_year']))
    assert s.set_index('year').loc[y, 'capacity_avoided_price_m_per_mw_yr'] == pytest.approx(lr, rel=1e-12)
    # gross capacity cost (served peak x bill-line price) is the same in both formulations
    np.testing.assert_allclose((s['capacity_cost_m'] + s['capacity_avoided_m']).values,
                               (e['ss']['capacity_cost_m'] + e['ss']['capacity_avoided_m']).values, rtol=1e-9)
    # a longer lag never raises the capacity layer
    o0 = LY.project_layers(uj, p, scenario='Central', overrides={**OBL, ('capacity', 'auction_lag_years'): 0})
    assert o0['ss']['capacity_avoided_m'].sum() >= s['capacity_avoided_m'].sum() - 1e-9
    # lower coincidence lowers it
    oc = LY.project_layers(uj, p, scenario='Central', overrides={**OBL, ('capacity', 'local_coincidence'): 'low'})
    assert oc['ss']['capacity_avoided_m'].sum() < s['capacity_avoided_m'].sum()


@pytest.mark.parametrize('key,nb', UTILS)
def test_capacity_price_suppression_sensitivity(key, nb):
    """Suppression is a separate sensitivity: zero before its start year and from long_run_year, never negative,
    and it adds to customer savings only when switched on."""
    uj, p = _utility(key, nb)
    o = LY.project_layers(uj, p, scenario='Central', overrides=OBL)
    on = LY.project_layers(uj, p, scenario='Central', overrides={**OBL, ('capacity', 'suppression_enabled'): True})
    a = on['assumptions']['capacity']
    s = on['ss'].set_index('year')['capacity_suppression_m']
    assert (s >= 0).all() and s.sum() > 0
    assert (s[s.index < int(a['suppression_start_year'])] == 0).all()
    assert (s[s.index >= int(a['long_run_year'])] == 0).all()
    gain = LY.system_summary(on)['Customer savings ($B, undiscounted nominal)'] - LY.system_summary(o)['Customer savings ($B, undiscounted nominal)']
    assert gain > 0
    # suppression is ignored under the embedded formulation
    e = LY.project_layers(uj, p, scenario='Central', overrides={**EMBEDDED, ('capacity', 'suppression_enabled'): True})
    assert (e['ss']['capacity_suppression_m'] == 0).all()


@pytest.mark.parametrize('key,nb', UTILS)
def test_capacity_formulation_table(key, nb):
    uj, p = _utility(key, nb)
    t = LY.capacity_formulation_table(uj, p)
    assert list(t.index) == [(sc, f) for sc in LY.SCENARIOS for f in LY.CAPACITY_FORMULATIONS]
    for sc in LY.SCENARIOS:
        sm = LY.system_summary(LY.project_layers(uj, p, scenario=sc))
        assert t.loc[(sc, 'avoided_obligation'), 'Customer savings ($B, undiscounted nominal)'] == pytest.approx(
            sm['Customer savings ($B, undiscounted nominal)'], rel=1e-12)
        assert t.loc[(sc, 'avoided_obligation'), 'of which price suppression ($B, undiscounted nominal)'] == 0
    with pytest.raises(ValueError):
        LY.project_layers(uj, p, overrides={('capacity', 'formulation'): 'other'})


@pytest.mark.parametrize('key,nb', UTILS)
@pytest.mark.parametrize('opt', ['per_customer', 'custom'])
def test_customer_allocation_drives_bill_and_advance_cap(key, nb, opt):
    """Non-default allocations move the residential bill by the adjustment line only; totals, earnings and BAU are
    unchanged; with the advance on, the cap holds on the allocated residential bill."""
    uj, p = _utility(key, nb)
    base = LY.project_layers(uj, p, scenario='Central')
    r = LY.project_layers(uj, p, scenario='Central', overrides={('mechanism', 'customer_allocation'): opt})
    for c in ('avg_bill_total', 'bill_total', 'rr_m'):
        np.testing.assert_array_equal(r['bau'][c].values, base['bau'][c].values)
    for c in ('shared_savings_earnings_m', 'rr_m', 'capacity_cost_m', 'allocation_pool_m'):
        np.testing.assert_allclose(r['ss'][c].values, base['ss'][c].values, rtol=1e-12, atol=1e-9)
    assert (base['ss']['allocation_adjustment_usd_month'] == 0).all()
    adj = r['ss']['allocation_adjustment_usd_month'].values
    assert (adj <= 1e-12).all() and adj.min() < 0          # residential share > sales share: a credit
    assert LY.system_summary(r)['Customer savings ($B, undiscounted nominal)'] == pytest.approx(
        LY.system_summary(base)['Customer savings ($B, undiscounted nominal)'], rel=1e-12)
    ra = LY.project_layers(uj, p, scenario='Cautious', overrides={**ADV, ('mechanism', 'customer_allocation'): opt})
    assert (ra['ss']['avg_bill_total'].values <= ra['bau']['avg_bill_total'].values + 1e-9).all()


# ── Transmission: split formulation (METHODOLOGY 3.7a) ───────────────────────

SPLIT = {('transmission', 'formulation'): 'split'}
TX_NEW = ('transmission_allocation_m', 'transmission_cost_shifted_m', 'transmission_build_avoided_m',
          'transmission_build_other_zone_m', 'transmission_avoided_capex_m', 'transmission_deferral_fraction')


_FIXTURE_TX = os.path.join(ROOT, 'tests', 'fixtures', 'layers_fe90816_transmission.json')


@pytest.mark.parametrize('key,nb', UTILS)
def test_transmission_default_split_and_inputs(key, nb):
    """The default is 'split' with the avoided build on and the allocation effect outside the headline;
    realisation by planner (New York = the growth-capex addressable share, PJM 0 / 0.5 / 1.0); split-only
    inputs have a status; avoidable_share (single only) is out of the tornado; the lag is 7 (5 to 10)."""
    uj, p = _utility(key, nb)
    fa = uj['forward_assumptions']
    tp = fa['layers']['transmission']['params']
    assert tp['formulation']['value'] == 'split'
    assert tp['avoided_build_enabled']['value'] is True and tp['allocation_in_headline']['value'] is False
    for k in LY.TRANSMISSION_SPLIT_PARAMS:
        if k in tp:
            assert tp[k]['status'] in ('sourced', 'derived', '_VERIFY', 'setting'), k
    ab = tp['avoided_build_share']
    if key in ('ConEd', 'RGE'):
        ag = fa['bau_plan']['params']['addressable_growth']
        assert (ab['low'], ab['central'], ab['high']) == (ag['low'], ag['central'], ag['high']) == (0.5, 0.8, 1.0)
        assert ab['status'] == 'setting'
    else:
        assert (ab['low'], ab['central'], ab['high']) == (0.0, 0.5, 1.0) and ab['status'] == '_VERIFY'
    assert (tp['planning_lag_years']['low'], tp['planning_lag_years']['central'], tp['planning_lag_years']['high']) == (5, 7, 10)
    assert fa['scenarios']['Cautious']['levels']['transmission.avoided_build_share'] == 'low'
    assert fa['scenarios']['Ambitious']['levels']['transmission.avoided_build_share'] == 'high'
    assert tp['load_driven_share']['status'] == ('_VERIFY' if key == 'RGE' or (key, nb) in PA else 'derived')
    keys = LY.assumption_keys(fa)
    assert ('transmission', 'planning_lag_years') in keys and ('transmission', 'avoidable_share') not in keys
    fs = json.loads(json.dumps(fa))
    fs['layers']['transmission']['params']['formulation']['value'] = 'single'
    ks = LY.assumption_keys(fs)
    assert not [k for k in ks if k[0] == 'transmission' and k[1] in LY.TRANSMISSION_SPLIT_PARAMS]
    assert ('transmission', 'avoidable_share') in ks
    s = LY.project_layers(uj, p, overrides=SINGLE_TX)['ss']
    for c in TX_NEW:
        assert (s[c] == 0).all(), c
    with pytest.raises(ValueError):
        LY.project_layers(uj, p, overrides={('transmission', 'formulation'): 'other'})


@pytest.mark.parametrize('key,nb', PINNED_UTILS)
def test_transmission_formulations_reproduce_fe90816(key, nb):
    """'single' reproduces fe90816's default runs exactly; the default reproduces this commit's split runs."""
    ref = json.load(open(_FIXTURE_TX))['runs'][key]
    uj, p = _utility(key, nb)
    for sc, forms in ref.items():
        for form, cols in forms.items():
            r = LY.project_layers(uj, p, scenario=sc, overrides={**(SINGLE_TX if form == 'single' else {}), **BEFORE_DEC30})
            for col, d in cols.items():
                for case in ('bau', 'ss'):
                    np.testing.assert_array_equal(r[case][col].values, np.array(d[case]), err_msg=f'{sc} {form} {col} {case}')


@pytest.mark.parametrize('key,nb', UTILS)
def test_transmission_split_identities(key, nb):
    uj, p = _utility(key, nb)
    tp = LY.resolve(uj['forward_assumptions'])['transmission']
    r = LY.project_layers(uj, p)
    s, b = r['ss'], r['bau']
    # by default only (b) is counted; (a) is reported separately
    assert np.allclose(s['transmission_avoided_m'], s['transmission_build_avoided_m'])
    for c in TX_NEW:
        assert (b[c] == 0).all(), c
    assert ((s['transmission_deferral_fraction'] >= 0) & (s['transmission_deferral_fraction'] <= 1)).all()
    assert (s['transmission_avoided_capex_m'] <= tp['avoided_build_share'] * s['transmission_load_driven_capex_m'] + 1e-9).all()
    if tp['allocation_effect'] == 'zonal_share':
        # (a): the fixed zonal ATRR is re-shared; what these customers save, the rest of the zone pays
        assert np.allclose(s['transmission_cost_shifted_m'], s['transmission_allocation_m'])
        sh = tp['utility_share_of_zone'] * _core_share(uj, b)     # large loads that share the cost are others in the zone
        assert (s['transmission_allocation_m'].sum() > 0) == bool((sh < 1).any())
        # gross charge avoided at the unchanged rate (single formulation, avoidable share 1) = firm MW x rate;
        # the customers' saving is the drop in their share of the fixed ATRR: gross x (1 - s) Pz / (Pz - d)
        gross = LY.project_layers(uj, p, overrides={**SINGLE_TX, ('transmission', 'avoidable_share'): 1.0})['ss']['transmission_avoided_m']
        pz, d = s['peak_mw'] / sh, s['firm_mw'].clip(upper=s['peak_mw'])
        # x allocation_peak_factor (ISO-NE: share of the annual-peak reduction that lowers the 12CP basis; 1 in PJM)
        expect = np.where(d > 0, gross * (1 - sh) * pz / (pz - d), 0.0) * tp.get('allocation_peak_factor', 1.0)
        assert np.allclose(s['transmission_allocation_m'], expect, rtol=1e-9, atol=1e-12)
        assert (s['transmission_allocation_m'] < gross + 1e-12).all()
        assert np.allclose(s['transmission_build_other_zone_m'] * sh, s['transmission_build_avoided_m'] * (1 - sh))
    else:
        assert (s['transmission_allocation_m'] == 0).all() and (s['transmission_cost_shifted_m'] == 0).all()
        assert (s['transmission_build_other_zone_m'] == 0).all()
    # no avoided build before the transition year + planning lag
    first = int(uj['forward_assumptions']['layers']['programs']['params']['transition_year']['value'])
    lag = int(tp['planning_lag_years'])
    assert (s.loc[s['year'] < first + lag, 'transmission_avoided_capex_m'] == 0).all()


@pytest.mark.parametrize('key,nb', UTILS)
def test_transmission_allocation_outside_pool_and_headline(key, nb):
    """(a) never enters the pool, so shared savings earnings are the same whatever its size; the
    off-by-default switch adds it to headline customer savings (and bills) exactly, and nothing else."""
    uj, p = _utility(key, nb)
    off = LY.project_layers(uj, p)
    on = LY.project_layers(uj, p, overrides={('transmission', 'allocation_in_headline'): True})
    s0, s1 = off['ss'], on['ss']
    alloc = s0['transmission_allocation_m']
    assert np.allclose(s0['savings_pool_m'], s1['savings_pool_m'])
    assert np.allclose(s0['shared_savings_earnings_m'], s1['shared_savings_earnings_m'])
    assert np.allclose(s1['transmission_avoided_m'], s0['transmission_build_avoided_m'] + alloc)
    sm0, sm1 = LY.system_summary(off), LY.system_summary(on)
    k = 'Customer savings ($B, undiscounted nominal)'
    assert sm1[k] - sm0[k] == pytest.approx(alloc.sum() / 1e3, abs=1e-9)
    assert sm0['Lower share of zonal transmission costs ($B, undiscounted nominal)'] == pytest.approx(alloc.sum() / 1e3)
    assert sm0['Cost shifted to other zone customers ($B, undiscounted nominal)'] == pytest.approx(
        s0['transmission_cost_shifted_m'].sum() / 1e3)
    if alloc.sum() > 0:
        assert s1.loc[s1['year'] == 2050, 'avg_bill_total'].iloc[0] < s0.loc[s0['year'] == 2050, 'avg_bill_total'].iloc[0]
    else:
        assert np.allclose(s0['avg_bill_total'], s1['avg_bill_total'])


@pytest.mark.parametrize('key,nb', UTILS)
def test_transmission_avoided_build_switch_and_scenarios(key, nb):
    uj, p = _utility(key, nb)
    off = LY.project_layers(uj, p, overrides={('transmission', 'avoided_build_enabled'): False})['ss']
    assert (off['transmission_build_avoided_m'] == 0).all() and (off['transmission_avoided_capex_m'] == 0).all()
    tp = LY.resolve(uj['forward_assumptions'])['transmission']
    cau = LY.project_layers(uj, p, scenario='Cautious')['ss']
    if key in ('DomVA', 'PepcoMD', 'EversourceCT', 'UI_CT'):
        assert (cau['transmission_build_avoided_m'] == 0).all()      # PJM / ISO-NE Cautious realisation 0
    on = LY.project_layers(uj, p)['ss']
    if tp['load_driven_share'] > 0:
        assert on['transmission_build_avoided_m'].sum() > 0
        # a longer planning lag never brings the avoided build forward
        late = LY.project_layers(uj, p, overrides={('transmission', 'planning_lag_years'): 10})['ss']
        assert late['transmission_avoided_capex_m'].cumsum().le(on['transmission_avoided_capex_m'].cumsum() + 1e-9).all()


@pytest.mark.parametrize('key,nb', [u for u in UTILS if u[0] in ('ConEd', 'RGE')])
def test_transmission_new_york_overlap_removed(key, nb):
    """New York plans include transmission: with (b) on, the deferral layer's growth deferral excludes the
    load-driven transmission spend (b) counts, so no dollar of plan capex is deferred twice."""
    uj, p = _utility(key, nb)
    ad = LY.resolve(uj['forward_assumptions'])['bau_plan']['addressable_growth']
    on = LY.project_layers(uj, p, overrides=SPLIT)['ss']
    off = LY.project_layers(uj, p, overrides={**SPLIT, ('transmission', 'avoided_build_enabled'): False})['ss']
    ld = on['transmission_load_driven_capex_m']
    assert ld.sum() > 0
    assert (on['capex_avoided_growth_m'] <= (on['plan_growth_capex_m'] - ld).clip(lower=0) * ad + 1e-9).all()
    assert (on['capex_avoided_growth_m'] <= off['capex_avoided_growth_m'] + 1e-9).all()
    # the two layers together never avoid more growth capex than the plan's growth category
    assert (on['capex_avoided_growth_m'] + on['transmission_avoided_capex_m'] <= on['plan_growth_capex_m'] + 1e-9).all()


@pytest.mark.parametrize('key,nb', UTILS)
def test_transmission_formulation_table(key, nb):
    uj, p = _utility(key, nb)
    t = LY.transmission_formulation_table(uj, p)
    assert list(t.index) == [(sc, c[0]) for sc in LY.SCENARIOS for c in LY.TRANSMISSION_CASES]
    for sc in LY.SCENARIOS:
        sm = LY.system_summary(LY.project_layers(uj, p, scenario=sc))
        assert t.loc[(sc, 'split, avoided build on'), 'Customer savings ($B, undiscounted nominal)'] == pytest.approx(
            sm['Customer savings ($B, undiscounted nominal)'], rel=1e-12)
        for c in LY.TRANSMISSION_CASES[1:]:          # split cases: only (b) is in customer savings by default
            row = t.loc[(sc, c[0])]
            assert row['Avoided transmission in customer savings ($B, undiscounted nominal)'] == pytest.approx(
                row['(b) transmission upgrades deferred ($B, undiscounted nominal)'], abs=1e-9)
            assert row['Cost shifted to other zone customers ($B, undiscounted nominal)'] == pytest.approx(
                row['(a) lower share of zonal transmission costs, reported separately ($B, undiscounted nominal)'], abs=1e-9)
        assert t.loc[(sc, 'split, avoided build off'), '(b) transmission upgrades deferred ($B, undiscounted nominal)'] == 0


def test_rge_transmission_cost_documented():
    uj, _ = _utility('RGE', 'GridDividend_NewYork.ipynb')
    c = uj['forward_assumptions']['layers']['transmission']['params']['cost_kw_yr']
    assert c['value'] == 3.25 and 'Table 9-3' in c['notes'] and 'v5.0' in c['notes']


# ---- Transmission usage recovery, published rate base, true-up share, growth-link rule (METHODOLOGY 3.8b, 3.3a, 2.3) ----
@pytest.mark.parametrize('key,nb', UTILS)
def test_transmission_usage_recovery(key, nb):
    """respread is the default (set by no utility). With no transmission build avoided, the average household's
    transmission line is the same in BAU and shared savings. 'none' is the earlier behaviour: BAU, system savings, the
    pool and the cost shift are the same under both."""
    uj, p = _utility(key, nb)
    assert 'transmission_usage_recovery' not in uj['forward_assumptions']['layers']['transmission']['params']
    assert LY.TRANSMISSION_USAGE_RECOVERY_DEFAULT == 'respread'
    k = ('transmission', 'transmission_usage_recovery')
    n, r = LY.project_layers(uj, p, overrides={k: 'none'}), LY.project_layers(uj, p)
    x = LY.project_layers(uj, p, overrides={k: 'respread'})
    for case in ('bau', 'ss'):
        for c in r[case].columns:
            np.testing.assert_array_equal(x[case][c].values, r[case][c].values)
    for c in r['bau'].columns:
        np.testing.assert_array_equal(n['bau'][c].values, r['bau'][c].values)
    for c in ('savings_pool_m', 'shared_savings_earnings_m', 'transmission_allocation_m', 'transmission_build_avoided_m'):
        np.testing.assert_array_equal(n['ss'][c].values, r['ss'][c].values)
    en, er = LY.usage_recovery_effect(n), LY.usage_recovery_effect(r)
    assert (er['transmission'] == 0).all() and (er['saving'] <= en['saving'] + 1e-9).all()
    nb_ = LY.project_layers(uj, p, overrides={('transmission', 'load_driven_share'): 0.0})
    np.testing.assert_allclose(nb_['ss']['avg_bill_transmission'], nb_['bau']['avg_bill_transmission'], rtol=1e-12)
    with pytest.raises(ValueError, match='transmission_usage_recovery'):
        LY.project_layers(uj, p, overrides={k: 'other'})


@pytest.mark.parametrize('key,nb', UTILS)
@pytest.mark.parametrize('sc', LY.SCENARIOS)
def test_efficiency_energy_in_pool(key, nb, sc):
    """The energy value joins the pool and nothing else changes: savings plus earnings, quantities, costs and BAU are the
    same; customers' saving falls by exactly what earnings rise. Only efficiency above BAU counts."""
    uj, p = _utility(key, nb)
    assert LY.EE_ENERGY_IN_POOL_DEFAULT is True
    k = ('mechanism', 'ee_energy_in_pool')
    a, b = LY.project_layers(uj, p, scenario=sc, overrides={k: False}), LY.project_layers(uj, p, scenario=sc)
    np.testing.assert_allclose(b['ss']['savings_pool_m'] - a['ss']['savings_pool_m'], b['ss']['ee_energy_value_m'], atol=1e-8)
    for c in ('ee_gwh', 'ee_spend_m', 'rr_core_m', 'capex_m', 'program_rr_m', 'capacity_cost_m', 'equity_return_m'):
        np.testing.assert_array_equal(a['ss'][c].values, b['ss'][c].values)
    for c in a['bau'].columns:
        np.testing.assert_array_equal(a['bau'][c].values, b['bau'][c].values)
    cs, e = 'Customer savings ($B, undiscounted nominal)', 'Shared savings earnings ($B, undiscounted nominal)'
    A, B = LY.system_summary(a), LY.system_summary(b)
    assert A[cs] + A[e] == pytest.approx(B[cs] + B[e], rel=1e-12)
    assert B[e] >= A[e] - 1e-12
    assert B['of which efficiency energy ($B, undiscounted nominal)'] == pytest.approx(b['ss']['ee_energy_value_m'].sum() / 1e3, rel=1e-12)
    z = LY.project_layers(uj, p, scenario=sc, overrides={('programs', 'ee_incremental_savings_pct'): 0.0})
    assert (z['ss']['ee_energy_value_m'] == 0).all()          # BAU efficiency programs earn no share


# Central, $B undiscounted nominal 2026-2050, respread on: the author's independent run at 4669a54
EE_POOL_CHECK = {'ConEd': (39.73, 37.48, 13.82, 16.06), 'RGE': (4.78, 4.50, 1.65, 1.93), 'DomVA': (18.90, 15.99, 3.95, 6.85),
                 'PepcoMD': (4.19, 3.18, 0.36, 1.36), 'EversourceCT': (4.77, 3.82, 0.68, 1.64), 'UI_CT': (0.67, 0.47, 0.00, 0.20),
                 'PECO': (6.38, 5.62, 1.65, 2.41), 'PPL': (6.81, 5.31, 0.77, 2.27)}


@pytest.mark.parametrize('key,nb', [u for u in UTILS if u[0] in EE_POOL_CHECK])
def test_efficiency_pool_independent_check(key, nb):
    uj, p = _utility(key, nb)
    got = []
    for m in ('Customer savings ($B, undiscounted nominal)', 'Shared savings earnings ($B, undiscounted nominal)'):
        for v in (False, True):
            got.append(LY.system_summary(LY.project_layers(uj, p, overrides={('mechanism', 'ee_energy_in_pool'): v}))[m])
    assert got == pytest.approx(EE_POOL_CHECK[key], abs=0.0151)


@pytest.mark.parametrize('key,nb', UTILS)
def test_efficiency_at_scale_and_income(key, nb):
    """1x at today's cost is Central; more efficiency saves more energy; dearer efficiency saves customers less; the cap
    is never exceeded. The capitalised cost earns a return in proportion to the share capitalised."""
    uj, p = _utility(key, nb)
    t = LY.efficiency_at_scale(uj, p)
    cs = 'Customer savings ($B, undiscounted nominal)'
    assert list(zip(t['scale'], t['cost scale'])) == [(m, c) for m in LY.EE_SCALES for c in LY.EE_COST_SCALES]
    assert t[cs].iloc[0] == LY.system_summary(LY.project_layers(uj, p, scenario='Central'))[cs]
    cap = LY.efficiency_potential(uj, p)[0]
    spec = uj['forward_assumptions']['efficiency_potential']['params']['max_incremental_pct']
    assert spec['status'] in ('sourced', 'derived', '_VERIFY') and spec['source'] and spec['as_of']
    assert (cap is None) == (key == 'PepcoMD')            # Maryland documents a lower bound only
    x0 = t['efficiency above BAU (share of sales a year)'].iloc[0]
    assert (t['efficiency above BAU (share of sales a year)'] <= max(cap or 1.0, x0) + 1e-15).all()
    one = t[t['cost scale'] == 1.0]
    assert one['Efficiency 2050 (GWh)'].is_monotonic_increasing
    assert (t[t['cost scale'] == 1.5][cs].values < one[cs].values).all()
    i = LY.efficiency_income(uj, p)
    r = i['equity return on capitalised cost']
    assert r[0.0] == 0 and r[1.0] == pytest.approx(2 * r[0.5], rel=1e-9) and r[0.5] > 0


def test_peco_transmission_after_plan():
    """After the plan (2029) PECO's transmission rate base follows a stated investment level, in 2029 $ rising with
    inflation, less 3.5% a year; the plan years do not move; no other utility has the input."""
    uj, p = _utility(*next(u for u in UTILS if u[0] == 'PECO'))
    k = ('bau_plan', 'transmission_post_plan_capex_m')
    sp = uj['forward_assumptions']['bau_plan']['params'][k[1]]
    assert (sp['low'], sp['central'], sp['high']) == (200, 640, 925) and sp['status'] == '_VERIFY'
    line = {lv: LY.project_layers(uj, p, overrides={k: lv})['bau'].set_index('year')['avg_bill_transmission'] for lv in LY.LEVELS}
    old = LY.project_layers(uj, p, overrides={k: None})['bau'].set_index('year')['avg_bill_transmission']
    for lv in LY.LEVELS:
        np.testing.assert_array_equal(line[lv].loc[:2029], old.loc[:2029])
    assert (line['low'].loc[2030:] < line['central'].loc[2030:]).all() and (line['central'].loc[2030:] < line['high'].loc[2030:]).all()
    r = LY.project_layers(uj, p, overrides={('large_load', 'path_mw_added'): 'low'})['bau'].set_index('year')
    rb = uj['forward_assumptions']['bau_plan']['params']['transmission_plan_rate_base_m']['value']
    rb30 = rb[-1] * 0.965 + 640 * 1.025
    ll0 = r['large_load_mw'].iloc[0]
    exp = (rb30 / rb[1]) * (r.loc[2026, 'peak_mw'] + ll0) / (r.loc[2030, 'peak_mw'] + ll0)
    assert r.loc[2030, 'bill_transmission'] / r.loc[2026, 'bill_transmission'] == pytest.approx(exp, rel=1e-3)
    for key, nb in UTILS:
        if key != 'PECO':
            assert k[1] not in _utility(key, nb)[0]['forward_assumptions']['bau_plan']['params']


def test_ppl_published_rate_base():
    """BAU distribution rate base equals PPL's published path in plan years. The adjustment is non-cash and the same in
    both cases, so capex, depreciation, savings, pool and earnings do not move, and 2026 stays at the rate case."""
    uj, p = _utility(*next(u for u in UTILS if u[0] == 'PPL'))
    bp = uj['forward_assumptions']['bau_plan']['params']
    a = LY.project_layers(uj, p, overrides={('bau_plan', 'rate_base_reconciliation'): 'none'})
    b = LY.project_layers(uj, p)
    rb = b['bau'].set_index('year')['wires_rate_base_m']
    np.testing.assert_allclose(rb.loc[bp['dist_rate_base_years']['value']], bp['dist_rate_base_published_m']['value'], rtol=1e-12)
    assert b['bau']['rr_dist_m'].iloc[0] == pytest.approx(a['bau']['rr_dist_m'].iloc[0], rel=1e-12)
    np.testing.assert_array_equal(b['bau']['rate_base_adjustment_m'].values, b['ss']['rate_base_adjustment_m'].values)
    adj = b['bau']['rate_base_adjustment_m'] / (b['bau']['wires_rate_base_m'] + b['bau']['rate_base_adjustment_m'])
    np.testing.assert_allclose(adj.iloc[5:], adj.iloc[4], rtol=1e-12)
    for c in ('savings_pool_m', 'shared_savings_earnings_m', 'capex_m'):
        np.testing.assert_allclose(a['ss'][c], b['ss'][c], rtol=1e-9, atol=1e-9)
    m = 'Customer savings ($B, undiscounted nominal)'
    assert LY.system_summary(a)[m] == pytest.approx(LY.system_summary(b)[m], rel=1e-12)
    np.testing.assert_allclose(a['bau']['rr_dist_m'] - a['ss']['rr_dist_m'], b['bau']['rr_dist_m'] - b['ss']['rr_dist_m'], atol=1e-8)


def test_ppl_transmission_true_up_share():
    """Central keeps the December 2026 charge; the high level returns to 3.326 cents from December 2027."""
    uj, p = _utility(*next(u for u in UTILS if u[0] == 'PPL'))
    c = LY.project_layers(uj, p)['bau'].set_index('year')['bill_transmission']
    h = LY.project_layers(uj, p, overrides={('projection', 'transmission_true_up_share'): 'high'})['bau'].set_index('year')['bill_transmission']
    assert c[2026] == h[2026] == pytest.approx(42.95)
    assert h[2027] / c[2027] == pytest.approx(1 - (1 - 3.326 / 4.295) / 12, rel=1e-4)
    np.testing.assert_allclose(h.loc[2028:] / c.loc[2028:], 3.326 / 4.295, rtol=1e-9)


@pytest.mark.parametrize('key,nb', UTILS)
def test_growth_link_rule(key, nb):
    """The growth link is off when the plan's core load growth is below 0.25% a year, or negative."""
    uj, _ = _utility(key, nb)
    bp = uj['forward_assumptions']['bau_plan']['params']
    link = bp['link_growth_to_load']
    assert link.get('value', link.get('central')) is (bp['plan_load_growth']['value'] >= 0.0025)


@pytest.mark.parametrize('key,nb', UTILS)
def test_savings_by_source(key, nb):
    """Sources add up to customer savings plus earnings; efficiency energy earns nothing only when it is outside the pool."""
    uj, p = _utility(key, nb)
    for sc in LY.SCENARIOS:
        r = LY.project_layers(uj, p, scenario=sc)
        t, m = LY.savings_by_source(r), LY.system_summary(r)
        assert t.loc['total', 'customers'] == pytest.approx(m['Customer savings ($B, undiscounted nominal)'], rel=1e-9)
        assert t.loc['total', 'earnings'] == pytest.approx(m['Shared savings earnings ($B, undiscounted nominal)'], rel=1e-9, abs=1e-12)
        assert t.loc['total', 'pool'] == pytest.approx(r['ss']['savings_pool_m'].sum() / 1e3, rel=1e-9, abs=1e-9)
        assert t.loc['efficiency energy', 'in_pool'] is True
        t = LY.savings_by_source(LY.project_layers(uj, p, scenario=sc, overrides=BEFORE_DEC30))
        assert t.loc['efficiency energy', 'earnings'] == 0
