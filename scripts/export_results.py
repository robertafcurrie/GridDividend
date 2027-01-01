"""
Results export for the web explorer.

Writes exports/<utility>.json for every utility in UTILITIES: every scenario (Cautious /
Central / Ambitious) x electrification pace (utility forecast / state policy),
from the layered model as it stands (no model changes here):
  - yearly 2026-2050: BAU and shared-savings average residential bill by bill
    category ($/month nominal), customer savings ($M nominal), rate base
    (wires + program regulatory asset, $M), equity return and shared savings
    earnings ($M nominal);
  - waterfall by layer, 2035 and 2050 ($/month nominal, average residential bill);
  - Sankey value flows, cumulative 2026-2050 ($M undiscounted nominal and NPV 3%,
    2026 $): gross value by source, program costs as a deduction, and the split to
    residential customers, business customers and shared savings earnings;
  - share_sweep per scenario and pace: utility_share 0.20 / 0.30 / 0.40, every
    other input fixed (customer savings, earnings, 2035 / 2050 monthly saving,
    and yearly customer savings, earnings and pool);
  - objective_sweep per scenario and pace: additional savings objective 0 / 2.5 /
    5 / 10%, same fields, plus the full chart data for each level under 'run'
    (yearly, waterfall_usd_month, value_flows_m);
  - advance per scenario and pace (customer dividend advance on, default sizing) and
    advance_stress per pace (sized on Central, realized Cautious): yearly bills,
    earnings and pool with the advance, and the worst year against BAU;
  - fast_start per scenario and pace (fast start on): chart data and headline;
    advance_fast_start per scenario and advance_fast_start_stress per pace;
  - allocation_sweep per scenario and pace: the pool's customer share split between
    residential and non-residential customers by_sales (default) / per_customer /
    custom (0.5): yearly residential bills and savings by class, value flows split
    by class, and headline savings by class;
  - tornado rows per pace (Central, 2035 and 2050 monthly saving);
  - lookback: the starting point 2021-2026 (engine/lookback.py): bill comparison,
    revenue-requirement bridge, supply-side series, asked against granted, class
    allocation;
  - metadata: source commit, date, dollar basis, pool setting.
Also writes exports/Pennsylvania_summary.json (state_summary()): the seven
Pennsylvania utilities added up in dollars, their starting bills, the four small
utilities as context, and every base rate case since 2021.

    python scripts/export_results.py                        # everything
    python scripts/export_results.py ConEd                  # one utility
    python scripts/export_results.py Pennsylvania_summary   # the state summary only

tests/test_export.py checks that each export's flows balance and its totals
match the headline figures (system_summary(), bill differences).
"""
import contextlib
import copy
import io
import json
import os
import subprocess
import sys
from datetime import date

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from engine import layers as LY  # noqa: E402
from engine import lookback as LB  # noqa: E402

OUT_DIR = os.path.join(ROOT, 'exports')
UTILITIES = {'ConEd': 'GridDividend_NewYork.ipynb', 'RGE': 'GridDividend_NewYork.ipynb',
             'DomVA': 'GridDividend_Virginia.ipynb', 'PepcoMD': 'GridDividend_Maryland.ipynb',
             'EversourceCT': 'GridDividend_Connecticut.ipynb', 'UI_CT': 'GridDividend_Connecticut.ipynb',
             'PECO': 'GridDividend_Pennsylvania.ipynb', 'PPL': 'GridDividend_Pennsylvania.ipynb',
             'DLC': 'GridDividend_Pennsylvania.ipynb',
             'MetEd': 'GridDividend_Pennsylvania.ipynb',
             'Penelec': 'GridDividend_Pennsylvania.ipynb',
             'PennPower': 'GridDividend_Pennsylvania.ipynb',
             'WestPenn': 'GridDividend_Pennsylvania.ipynb'}
SETUP = ('# ============================================================\n# SECTION 0: SETUP',
         '# ============================================================\n# SECTION 1: USER-ADJUSTABLE',
         '# ============================================================\n# SECTION 1b: NEAR-TERM',
         'def load_utility(key):')
YEARS = LY.YEARS
PENNSYLVANIA = tuple(k for k, nb in UTILITIES.items() if nb == 'GridDividend_Pennsylvania.ipynb')
FE_PA = ('MetEd', 'Penelec', 'PennPower', 'WestPenn')     # FirstEnergy Pennsylvania's rate districts
STATE_SUMMARY, STATE_BILL_KWH = 'Pennsylvania_summary', 1000
DISTRICT_NOTE = ('This utility is a rate district of FirstEnergy Pennsylvania Electric Company. District look-back figures stop in '
                 '2023: the bridge runs 2021 -> 2023, then the rate-case step of 1 January 2025. lookback.company_series holds the '
                 'merged company for 2024-2025; the two are not joined.')
WATERFALL_YEARS = (2035, 2050)
SHARE_SWEEP = (0.20, 0.30, 0.40)                 # utility share of the savings pool (default 0.30)
OBJECTIVE_SWEEP = (0.0, 0.025, 0.05, 0.10)       # additional savings objective (default 0%)
ALLOCATION_CUSTOM_SHARE = 0.5                    # residential share of the pool's customer share, 'custom' option
# Customer allocation: costs follow the benefits they buy; only savings are reallocated
LOAD_FOLLOWING = ('capacity', 'transmission_load_following', 'losses', 'wholesale', 'efficiency_energy', 'program_costs',
                  'network_negative_remainder')                       # stay allocated by sales
POOL_PARTS = ('network_net_of_earnings',)                              # reallocated (positive years)
# Tornado driver type: a choice regulators or utilities make (policy) or a condition they do not control (external)
POLICY_LAYERS = {'programs', 'deferral', 'load_enabled', 'mechanism', 'roe', 'objective'}
POLICY_PARAMS = {('bau_plan', 'addressable_growth'), ('bau_plan', 'addressable_replacement'),
                 ('bau_plan', 'addressable_gridmod'), ('network', 'flex_targeting_share')}
FLOW_SOURCES = ('deferral', 'capacity', 'transmission', 'losses', 'wholesale', 'efficiency_energy',
                'additional_objective')
_NS = {}
# Market-specific addition to metadata.transmission_note (none for PJM and NYISO, so their exports are unchanged)
TX_NOTE_MARKET = {'ISONE': ' Connecticut (ISO-NE): the zone is New England. Regional Network Service pools all transmission owners\' revenue requirements by 12-coincident-peak network load, so (a) is a cost shift to other New England customers; it is measured on the annual peak and so overstated.'}


def load_utility(key):
    """(utility_json, params) as the state notebook builds them (Sections 0, 1, 1b, 2 setup cells)."""
    nb_name = UTILITIES[key]
    if nb_name not in _NS:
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
        _NS[nb_name] = ns
    ns = _NS[nb_name]
    return ns['UTILITIES'][key], ns['utility_data'][key]


def with_objective(utility_json, pct):
    """Copy of utility_json with the additional savings objective set to pct at every level (waterfall sees it too)."""
    uj = copy.deepcopy(utility_json)
    spec = uj['forward_assumptions']['layers']['objective']['params']['objective_pct']
    for lev in LY.LEVELS:
        spec[lev] = pct
    return uj


def with_fast_start(utility_json):
    """Copy of utility_json with mechanism.fast_start on (first savings year 2027; near-term ramps at their defaults)."""
    uj = copy.deepcopy(utility_json)
    uj['forward_assumptions']['layers']['mechanism']['params']['fast_start']['value'] = True
    return uj


def with_pace(utility_json, pace):
    """Copy of utility_json with bau_plan.electrification_pace set (so every engine function sees it)."""
    uj = copy.deepcopy(utility_json)
    uj['forward_assumptions']['bau_plan']['params']['electrification_pace']['value'] = pace
    return uj


def _npv(v):
    return float(np.sum(np.asarray(v) / 1.03 ** (np.asarray(YEARS) - YEARS[0])))


def value_flows(run, params):
    """
    Customer savings decomposed by source, $M nominal per year (arrays), exactly as
    system_summary() adds them up:
      deferral          = BAU - SS wires revenue requirement (deferral, load enabled,
                          connection capex, any ROE change on wires), less the
                          additional objective's share
      additional_objective = the objective's net reduction in the wires revenue
                          requirement (objective_saving_m)
      capacity          = BAU - SS capacity cost
      transmission, losses, wholesale = the value-stream layers
      efficiency_energy = efficiency GWh x today's residential supply rate, grown
      program_costs     = BAU program surcharges - SS program revenue requirement (a deduction)
      earnings          = shared savings earnings (recovered in rates)
    customers = sum of sources + program_costs - earnings = customer savings;
    residential / business split by the residential share of sales (EIA-861), except
    that under mechanism.customer_allocation the positive network RR reduction net of
    earnings (network_net_of_earnings) is split at the option's residential share. In New
    York the transmission upgrades deferred (transmission_network: in the utility's rate
    base, recovered in delivery rates) count with the network saving; the rest of the
    transmission source (transmission_load_following, PJM) stays split by sales.
    """
    b, s = run['bau'], run['ss']
    t = np.arange(len(YEARS))
    g = run['assumptions']['projection']['supply_energy_growth']
    col = lambda d, c: d[c].values if c in d.columns else np.zeros(len(d))
    obj = col(s, 'objective_saving_m')
    f = {'deferral': (b['rr_dist_m'] - s['rr_dist_m']).values - obj,
         'additional_objective': obj,
         'capacity': (b['capacity_cost_m'] - s['capacity_cost_m']).values,
         'transmission': col(s, 'transmission_avoided_m'),
         'losses': col(s, 'losses_energy_value_m') + col(s, 'losses_peak_value_m'),
         'wholesale': col(s, 'wholesale_value_m'),
         'efficiency_energy': s['ee_gwh'].values * LY.supply_rate_kwh(run) * (1 + g) ** t,
         'program_costs': ((b['program_rr_m'] + b['program_bill_cost_m']) - (s['program_rr_m'] + s['program_bill_cost_m'])).values,
         'earnings': (s['rr_m'] - s['rr_core_m']).values - (b['rr_m'] - b['rr_core_m']).values}
    f['customers'] = sum(f[k] for k in FLOW_SOURCES) + f['program_costs'] - f['earnings']
    rs = params['residential_sales_share']
    # customer allocation (METHODOLOGY 3.10b): the network RR reduction net of earnings, where
    # positive, is reallocated; everything else (and negative years) stays by sales
    # New York transmission upgrades deferred (split formulation, transmission in delivery rates and the
    # utility's rate base) count with the network saving; PJM's stay load-following (by sales)
    tx = run['assumptions'].get('transmission', {})
    ny_tx = (tx.get('formulation') == 'split' and tx.get('bill_basis') == 'delivery')
    f['transmission_network'] = col(s, 'transmission_build_avoided_m') if ny_tx else np.zeros(len(s))
    f['transmission_load_following'] = f['transmission'] - f['transmission_network']
    net = f['deferral'] + f['additional_objective'] + f['transmission_network'] - f['earnings']
    f['network_net_of_earnings'] = np.maximum(net, 0.0)
    f['network_negative_remainder'] = np.minimum(net, 0.0)
    mech = run['assumptions']['mechanism']
    opt = mech.get('customer_allocation', 'by_sales') or 'by_sales'
    a = None if opt == 'by_sales' else LY.residential_pool_share(mech, rs, opt)
    f['residential'], f['business'] = LY.allocation_split(f['customers'], f['network_net_of_earnings'], rs, a)
    return f


def sankey(flows):
    """Cumulative flows ($M) for a Sankey, undiscounted nominal and NPV 3% (2026 $); they balance."""
    out = {}
    for basis, agg in (('undiscounted_nominal', lambda v: float(np.sum(v))), ('npv3_2026', _npv)):
        src = {k: agg(flows[k]) for k in FLOW_SOURCES}
        prog = agg(flows['program_costs'])
        net = sum(src.values()) + prog
        out[basis] = {'sources': src, 'program_costs': prog, 'net_value': net,
                      'to': {'residential_customers': agg(flows['residential']),
                             'business_customers': agg(flows['business']),
                             'shared_savings_earnings': agg(flows['earnings'])},
                      'links': ([{'source': k, 'target': 'net_value', 'value': v} for k, v in src.items()]
                                + [{'source': 'net_value', 'target': 'program_costs', 'value': -prog}]
                                + [{'source': 'net_value', 'target': k, 'value': agg(flows[kk])}
                                   for k, kk in (('residential_customers', 'residential'),
                                                 ('business_customers', 'business'),
                                                 ('shared_savings_earnings', 'earnings'))])}
    return out


def _r(v, n=4):
    return [round(float(x), n) for x in v]


def _sweep(uj, params, scenario, key, values, label, fmt):
    """The scenario re-run at each value of one input, every other input fixed."""
    out = {}
    for sh in values:
        run = LY.project_layers(uj, params, scenario=scenario, overrides={key: sh})
        sm = LY.system_summary(run)
        b, s = run['bau'].set_index('year'), run['ss'].set_index('year')
        flows = value_flows(run, params)
        out[fmt.format(sh)] = {
            label: sh,
            'customer_savings_b_undiscounted': sm['Customer savings ($B, undiscounted nominal)'],
            'customer_savings_b_npv3': sm['Customer savings ($B, NPV 3%, 2026 $)'],
            'shared_savings_earnings_b': sm['Shared savings earnings ($B, undiscounted nominal)'],
            'shared_savings_earnings_b_npv3': sm['Shared savings earnings ($B, NPV 3%, 2026 $)'],
            'monthly_saving_2035': float(b.loc[2035, 'avg_bill_total'] - s.loc[2035, 'avg_bill_total']),
            'monthly_saving_2050': float(b.loc[2050, 'avg_bill_total'] - s.loc[2050, 'avg_bill_total']),
            'yearly': {'customer_savings_m': _r(flows['customers']),
                       'shared_savings_earnings_m': _r(run['ss']['shared_savings_earnings_m']),
                       'savings_pool_m': _r(np.nan_to_num(run['ss']['savings_pool_m'].values))}}
    return out


def share_sweep(uj, params, scenario, shares=SHARE_SWEEP):
    """
    The scenario re-run at each utility share of the savings pool, every other input
    fixed. The pool (value created) does not depend on the share, so customer savings
    + shared savings earnings is the same at every share; the share only moves value
    between them (see METHODOLOGY 3.10).
    """
    return _sweep(uj, params, scenario, ('mechanism', 'utility_share'), shares, 'utility_share', '{:.2f}')


def objective_sweep(uj, params, scenario, levels=OBJECTIVE_SWEEP):
    """
    The scenario re-run at each additional savings objective (share of its base),
    every other input fixed. Each entry also carries the full chart data for that
    level under 'run' (yearly, waterfall_usd_month, value_flows_m), built exactly as
    the top-level run block, so the explorer can redraw every chart at each level.
    """
    out = _sweep(uj, params, scenario, ('objective', 'objective_pct'), levels, 'objective_pct', '{:.3f}')
    for pct in levels:
        out[f'{pct:.3f}']['run'] = run_block(with_objective(uj, pct), params, scenario)
    return out


def _col(d, c):
    return d[c] if c in d.columns else d['year'] * 0.0


def run_block(uj, params, scenario, run=None):
    """The chart data for one run: yearly series, waterfalls and Sankey value flows."""
    run = run or LY.project_layers(uj, params, scenario=scenario)
    b, s = run['bau'], run['ss']
    flows = value_flows(run, params)
    bills = {case: {c: _r(d[f'avg_bill_{c}']) for c in LY.CATEGORIES} | {'total': _r(d['avg_bill_total'])}
             for case, d in (('bau', b), ('shared_savings', s))}
    wf = LY.waterfall(uj, params, years=WATERFALL_YEARS, scenario=scenario)
    return {
        'yearly': {'year': YEARS, 'avg_residential_bill_usd_month': bills,
                   'customer_savings_m': _r(flows['customers']),
                   'rate_base_m': {'bau': _r(b['rate_base_m'], 1), 'shared_savings': _r(s['rate_base_m'], 1)},
                   'equity_return_m': {'bau': _r(b['equity_return_m'], 2), 'shared_savings': _r(s['equity_return_m'], 2)},
                   'shared_savings_earnings_m': _r(s['shared_savings_earnings_m'], 3),
                   # transmission (a): a cost shift within the PJM zone, reported separately (not in
                   # customer_savings_m or the pool unless transmission.allocation_in_headline)
                   'lower_share_of_zonal_transmission_costs_m': _r(_col(s, 'transmission_allocation_m'), 3),
                   'cost_shifted_to_other_zone_customers_m': _r(_col(s, 'transmission_cost_shifted_m'), 3),
                   'earnings_total_m': {'bau': _r(b['utility_earnings_m'], 2), 'shared_savings': _r(s['utility_earnings_m'], 2)},
                   'earnings_per_rate_base': {'bau': _r(b['utility_earnings_m'] / b['rate_base_m'], 6),
                                              'shared_savings': _r(s['utility_earnings_m'] / s['rate_base_m'], 6)},
                   # large loads (forward_assumptions.large_load), outside every bill and savings figure
                   **({'large_load_mw': _r(b['large_load_mw'], 1), 'large_load_gwh': _r(b['large_load_gwh'], 1),
                       'core_peak_mw': _r(b['peak_mw'], 1)} if 'large_load_mw' in b.columns else {})},
        'waterfall_usd_month': {str(y): {k: round(float(v), 4) for k, v in wf.loc[y].items()} for y in WATERFALL_YEARS},
        'value_flows_m': sankey(flows)}


EFFICIENCY_NOTE = (
    "efficiency_at_scale[pace]: what-ifs, not forecasts. Central with 1x, 1.5x and 2x its efficiency above BAU, each at today's "
    "cost and at 1.5x that cost, capped at the documented potential (max_incremental_pct; cap_binds where the cap cuts the "
    "volume asked). Sharing the saving does not by itself make the model do more efficiency. efficiency_income[pace]: the "
    "utility's income from efficiency at ee_capitalised 0, 0.5 and 1: the equity return on the capitalised program cost and "
    "its share of the net saving, separately ($B undiscounted nominal). Only efficiency above BAU counts in either.")

LARGE_LOAD_NOTE = (
    "ILLUSTRATIVE shares: the 25 / 50 / 75% of transmission growth that large loads are assumed to cause, and the half "
    "removed in no_data_centres, are assumptions with no evidence from the utility; don't read a net effect on the bill "
    "from them as a finding. large_load_scenarios[pace]: Central with different large-load rules and outcomes. todays_tariff = the Central run "
    "(large loads take their peak-load share of all transmission cost). pay_their_way_25 / 50 / 75 = large loads also pay "
    "for 25 / 50 / 75% of the growth in transmission rate base (an assumption) and keep their share of the rest; for PPL "
    "this stands for a rule proposed in September 2026 and pending before the PUC, not policy. built_no_load / "
    "built_half_load = the transmission plan is built and 0 / 50% of the added load arrives; an upper bound, because "
    "collateral, minimum payments and exit fees are left out. no_data_centres = no added load, and half of the growth in "
    "transmission rate base (the same assumption) is not built. transmission_line_effect_usd_month: the data-centre effect on the "
    "average household's transmission line = building (built_no_load - no_data_centres) + sharing (todays_tariff - "
    "built_no_load). It occurs in BAU and shared savings alike, so it is not a shared saving. Customer savings, "
    "earnings and the monthly saving are the same in every scenario.")


def headline(run):
    """Headline figures for one run."""
    sm = LY.system_summary(run)
    by = run['bau'].set_index('year'); sy = run['ss'].set_index('year')
    return {'customer_savings_b_undiscounted': sm['Customer savings ($B, undiscounted nominal)'],
            'customer_savings_b_npv3': sm['Customer savings ($B, NPV 3%, 2026 $)'],
            'shared_savings_earnings_b': sm['Shared savings earnings ($B, undiscounted nominal)'],
            'monthly_saving_2035': float(by.loc[2035, 'avg_bill_total'] - sy.loc[2035, 'avg_bill_total']),
            'monthly_saving_2050': float(by.loc[2050, 'avg_bill_total'] - sy.loc[2050, 'avg_bill_total']),
            'bau_bill_2050': float(by.loc[2050, 'avg_bill_total']),
            'lower_share_of_zonal_transmission_costs_b': sm['Lower share of zonal transmission costs ($B, undiscounted nominal)'],
            'cost_shifted_to_other_zone_customers_b': sm['Cost shifted to other zone customers ($B, undiscounted nominal)']}


def large_load_block(uj, params):
    """
    Large-load scenarios at Central (engine.layers.LARGE_LOAD_SCENARIOS), for utilities with a large_load block:
    per scenario the average residential bill by line, earnings, large-load MW and the headline; and the data-centre
    effect on the transmission line, which is the same kind of effect in BAU and shared savings (not a shared saving).
    """
    sc = LY.large_load_scenarios(uj, params)
    e = LY.large_load_transmission_effect(uj, params, scenarios=sc)
    out = {'scenarios': {}, 'transmission_line_effect_usd_month': {
        'year': YEARS, **{case: {i: _r(e[f'{c}_{i}'], 4) for i in ('building', 'sharing', 'net')}
                          for c, case in (('bau', 'bau'), ('ss', 'shared_savings'))}}}
    for k, x in sc.items():
        b, s = x['run']['bau'], x['run']['ss']
        out['scenarios'][k] = {
            'label': x['label'], 'illustrative_share': k.startswith('pay_') or k == 'no_data_centres',
            'transmission_cost_treatment': x['rule'], 'inputs': x['inputs'],
            'yearly': {'year': YEARS,
                       'avg_residential_bill_usd_month': {
                           case: {c: _r(d[f'avg_bill_{c}']) for c in LY.CATEGORIES} | {'total': _r(d['avg_bill_total'])}
                           for case, d in (('bau', b), ('shared_savings', s))},
                       'shared_savings_earnings_m': _r(s['shared_savings_earnings_m'], 3),
                       'large_load_mw': _r(b['large_load_mw'], 1)},
            'headline': headline(x['run'])}
    return out


def efficiency_block(uj, params):
    """Efficiency at scale (what-ifs) and the utility's income from efficiency at Central, with the cap and its source."""
    cap, spec = LY.efficiency_potential(uj, params)
    rows = [{'scale': r['scale'], 'cost_scale': r['cost scale'], 'cap_binds': bool(r['cap binds']),
             'scale_achieved': float(r['scale achieved']),
             'efficiency_above_bau_pct_sales_yr': float(r['efficiency above BAU (share of sales a year)']),
             'efficiency_2050_gwh': float(r['Efficiency 2050 (GWh)']),
             'customer_savings_b_undiscounted': float(r['Customer savings ($B, undiscounted nominal)']),
             'customer_savings_b_npv3': float(r['Customer savings ($B, NPV 3%, 2026 $)']),
             'shared_savings_earnings_b': float(r['Shared savings earnings ($B, undiscounted nominal)']),
             'monthly_saving_2035': float(r['Monthly saving 2035 ($, nominal)']),
             'monthly_saving_2050': float(r['Monthly saving 2050 ($, nominal)'])}
            for _, r in LY.efficiency_at_scale(uj, params).iterrows()]
    inc = LY.efficiency_income(uj, params)
    names = {'program cost': 'program_cost_b', 'equity return on capitalised cost': 'equity_return_b',
             'share of the net saving': 'share_of_net_saving_b', 'both': 'both_b'}
    return ({'max_incremental_pct': cap, 'source': spec and spec['source'], 'status': spec and spec['status'], 'cases': rows},
            {f'{x:.1f}': {v: float(inc.loc[x, k]) for k, v in names.items()} for x in inc.index})


def fast_start_block(uj, params, scenario):
    """The scenario with fast start on (mechanism defaults otherwise): chart data and headline."""
    ujf = with_fast_start(uj)
    run = LY.project_layers(ujf, params, scenario=scenario)
    return {**run_block(ujf, params, scenario, run), 'headline': headline(run)}


def allocation_sweep(uj, params, scenario, run=None, custom_share=ALLOCATION_CUSTOM_SHARE):
    """
    The scenario under each customer_allocation option (by_sales = the default run;
    the others re-run the engine, so bills, the advance cap and headlines follow the
    option). Costs follow the benefits they buy; only savings are reallocated: the
    network revenue-requirement reduction net of shared savings earnings, in years it
    is positive, is split at the option's residential share; capacity, transmission,
    losses, wholesale, efficiency energy, program costs and any negative network
    remainder stay split by sales. Totals are the same under every option; by_sales
    reproduces the run block exactly.
    """
    rs = params['residential_sales_share']
    i35, i50 = YEARS.index(2035), YEARS.index(2050)
    out = {}
    for opt in LY.CUSTOMER_ALLOCATIONS:
        if opt == 'by_sales':
            r = run or LY.project_layers(uj, params, scenario=scenario)
        else:
            r = LY.project_layers(uj, params, scenario=scenario,
                                  overrides=LY.allocation_overrides(opt, custom_share if opt == 'custom' else None))
        flows = value_flows(r, params)
        al = LY.customer_allocation(r, params)
        a = al['residential_pool_share']
        res, non = flows['residential'], flows['business']
        mech = r['assumptions']['mechanism']
        vf = {}
        for basis, agg in (('undiscounted_nominal', lambda v: float(np.sum(v))), ('npv3_2026', _npv)):
            vf[basis] = {cls: {'load_following': {k: agg(flows[k]) * sh_lf
                                                  for k in LOAD_FOLLOWING},
                               'pool_customer_share': {k: agg(flows[k]) * sh_p for k in POOL_PARTS},
                               'total': agg(tot)}
                         for cls, sh_lf, sh_p, tot in (('residential', rs, a, res), ('non_residential', 1 - rs, 1 - a, non))}
        out[opt] = {'option': opt, 'residential_pool_share': a, 'residential_sales_share': rs,
                    **({'custom_residential_share': custom_share} if opt == 'custom' else {}),
                    'yearly': {'year': YEARS,
                               'avg_residential_bill_usd_month': {'bau': _r(al['residential_bill_bau']),
                                                                  'shared_savings': _r(al['residential_bill_ss'])},
                               'residential_saving_usd_month': _r(al['residential_saving_usd_month']),
                               'non_residential_saving_usd_month_per_customer': _r(non * 1e6 / (mech['nonresidential_customers'] * 12)),
                               'residential_savings_m': _r(res), 'non_residential_savings_m': _r(non),
                               'pool_customer_share_m': _r(flows['network_net_of_earnings'])},
                    'value_flows_m': vf,
                    'headline': {'customer_savings_b_undiscounted': float(np.sum(flows['customers'])) / 1e3,
                                 'residential_savings_b_undiscounted': float(np.sum(res)) / 1e3,
                                 'residential_savings_b_npv3': _npv(res) / 1e3,
                                 'non_residential_savings_b_undiscounted': float(np.sum(non)) / 1e3,
                                 'non_residential_savings_b_npv3': _npv(non) / 1e3,
                                 'residential_bill_saving_2035': float(al['residential_saving_usd_month'][i35]),
                                 'residential_bill_saving_2050': float(al['residential_saving_usd_month'][i50]),
                                 'non_residential_saving_per_customer_2035': float(non[i35] * 1e6 / (mech['nonresidential_customers'] * 12)),
                                 'non_residential_saving_per_customer_2050': float(non[i50] * 1e6 / (mech['nonresidential_customers'] * 12)),
                                 'residential_customers': mech['residential_customers'],
                                 'non_residential_customers': mech['nonresidential_customers']}}
    return out


def run_export(uj, params, scenario):
    run = LY.project_layers(uj, params, scenario=scenario)
    return {
        **run_block(uj, params, scenario, run),
        'headline': headline(run),
        'load_calibration': {k: (float(v) if isinstance(v, (int, float)) else v) for k, v in run['load_calibration'].items()},
        'share_sweep': share_sweep(uj, params, scenario),
        'objective_sweep': objective_sweep(uj, params, scenario),
        'advance': advance_block(uj, params, scenario),
        'fast_start': fast_start_block(uj, params, scenario),
        'advance_fast_start': advance_block(with_fast_start(uj), params, scenario),
        'allocation_sweep': allocation_sweep(uj, params, scenario, run),
    }


ADVANCE_ON = {('mechanism', 'advance_enabled'): True}


def advance_block(uj, params, scenario, sizing=None):
    """
    The scenario run with the customer dividend advance on (default sizing: 1.0 x the
    Cautious customer-savings NPV; or sizing = 'Central' for the stress case), with
    yearly bills, earnings, pool and the advance's credit, recovery, financing and
    balance, and a summary including the worst year against BAU.
    """
    ov = dict(ADVANCE_ON)
    base_run = LY.project_layers(uj, params, scenario=scenario)
    if sizing:
        ov[('mechanism', 'advance_sizing_scenario')] = sizing
    run = LY.project_layers(uj, params, scenario=scenario, overrides=ov)
    b, s = run['bau'], run['ss']
    gap = (s['avg_bill_total'] - b['avg_bill_total']).values
    i = int(np.argmax(gap))
    ad0 = run['advance']
    k0 = YEARS.index(ad0['start_year'])
    j = k0 + int(np.argmax(gap[k0:]))              # smallest saving (largest gap) from the advance start
    sm = LY.system_summary(run)
    ad = run['advance']
    yrs = np.array(YEARS)
    disc = (1 + ad['rate']) ** -(yrs - YEARS[0])
    return {
        'yearly': {'year': YEARS,
                   'avg_residential_bill_usd_month': {'bau': _r(b['avg_bill_total']), 'shared_savings': _r(s['avg_bill_total'])},
                   'shared_savings_earnings_m': _r(s['shared_savings_earnings_m'], 3),
                   'advance_return_m': _r(s['advance_return_m'], 3),
                   'earnings_total_m': {'bau': _r(b['utility_earnings_m'], 2),
                                        'shared_savings': _r(s['utility_earnings_m'] + s['advance_return_m'], 2)},
                   'savings_pool_m': _r(np.nan_to_num(s['savings_pool_m'].values)),
                   'advance_credit_m': _r(s['advance_credit_m'], 3), 'advance_recovery_m': _r(s['advance_recovery_m'], 3),
                   'advance_financing_m': _r(s['advance_financing_m'], 3), 'advance_balance_m': _r(s['advance_balance_m'], 3),
                   'advance_credit_usd_month': _r(s['advance_credit_usd_month']),
                   'advance_recovery_usd_month': _r(s['advance_recovery_usd_month'])},
        'summary': {'sizing_scenario': ad['sizing_scenario'], 'realized_scenario': scenario,
                    'advance_size_m_pv3_2026': ad['size_m'], 'planned_credit_per_year_m': ad['credit_per_year_m'],
                    'credit_years': ad['credit_years'], 'start_year': ad['start_year'],
                    'financing': ad['financing'], 'financing_rate': ad['rate'],
                    'recovery_source': ad['recovery_source'], 'sizing_basis': ad['sizing_basis'],
                    'schedule_share_of_recoverable_base': ad['schedule_share_of_base'],
                    'monthly_credit_2027_2031_usd': {str(y): float(s.set_index('year').loc[y, 'advance_credit_usd_month'])
                                                     for y in range(2027, 2032)},
                    'credits_paid_m': float(s['advance_credit_m'].sum()),
                    'recoveries_m': float(s['advance_recovery_m'].sum()),
                    'financing_cost_m': float(s['advance_financing_m'].sum()),
                    'balance_2050_m': float(s['advance_balance_m'].iloc[-1]),
                    'credits_pv_at_financing_rate_m': float(np.sum(s['advance_credit_m'].values * disc)),
                    'recoveries_pv_at_financing_rate_m': float(np.sum(s['advance_recovery_m'].values * disc)),
                    'years_credit_paused': [y for y, c, pl in zip(YEARS, s['advance_credit_m'], (YEARS[j] in range(ad['start_year'], ad['start_year'] + ad['credit_years']) for j in range(len(YEARS)))) if pl and c == 0],
                    'customer_savings_b_undiscounted': sm['Customer savings ($B, undiscounted nominal)'],
                    'customer_savings_b_npv3': sm['Customer savings ($B, NPV 3%, 2026 $)'],
                    'customer_savings_without_advance_b': LY.system_summary(base_run)['Customer savings ($B, undiscounted nominal)'],
                    'customer_savings_without_advance_b_npv3': LY.system_summary(base_run)['Customer savings ($B, NPV 3%, 2026 $)'],
                    'shared_savings_earnings_b': sm['Shared savings earnings ($B, undiscounted nominal)'],
                    'advance_return_b': float(s['advance_return_m'].sum()) / 1e3,
                    'customer_savings_less_unrecovered_balance_b': (sm['Customer savings ($B, undiscounted nominal)']
                                                                    - float(s['advance_balance_m'].iloc[-1]) / 1e3),
                    'customer_savings_less_unrecovered_balance_b_npv3': (
                        sm['Customer savings ($B, NPV 3%, 2026 $)']
                        - float(s['advance_balance_m'].iloc[-1]) / 1.03 ** (YEARS[-1] - YEARS[0]) / 1e3),
                    'worst_year_vs_bau': {'year': YEARS[i], 'shared_savings_minus_bau_usd_month': float(gap[i]),
                                          'exceeds_bau': bool(gap[i] > 1e-9)},
                    'smallest_saving_from_start': {'year': YEARS[j], 'bau_minus_shared_savings_usd_month': float(-gap[j])}}}


def tornado_rows(uj, params):
    tor, cen = LY.tornado(uj, params)
    rows = []
    for _, r in tor.iterrows():
        key = (r['layer'], r['assumption'])
        rows.append({'driver': f"{r['layer']}.{r['assumption']}", 'layer': r['layer'], 'assumption': r['assumption'],
                     'type': 'policy' if (r['layer'] in POLICY_LAYERS or key in POLICY_PARAMS) else 'external',
                     **{f'{lev}_{y}': round(float(r[f'{lev} {y}']), 4) for lev in ('low', 'high') for y in (2035, 2050)},
                     'swing_2050': round(float(r['swing 2050']), 4)})
    return {'central_saving_usd_month': {str(y): round(float(v), 4) for y, v in cen.items()}, 'rows': rows}


def source_commit():
    try:
        h = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
        dirty = bool(subprocess.check_output(['git', 'status', '--porcelain', '--', 'engine', 'utilities', 'scripts', 'shared'],
                                             cwd=ROOT, text=True).strip())
        return h, dirty
    except Exception:
        return None, None


def build_export(key):
    uj0, params = load_utility(key)
    h, dirty = source_commit()
    mech = LY.resolve(uj0['forward_assumptions'])['mechanism']
    out = {'metadata': {'utility': key, 'name': uj0.get('name'), 'short_name': uj0.get('short_name'),
                        'source_commit': h, 'source_modified_since_commit': dirty, 'generated': date.today().isoformat(),
                        'dollar_basis': 'Nominal dollars. Cumulative figures undiscounted unless labelled npv3_2026 (NPV at 3%, 2026 dollars). Bills are the average residential bill, $/month.',
                        'pool_setting': {'pool_basis': mech.get('pool_basis', 'revenue_requirement'),
                                         'utility_share_central': mech['utility_share'],
                                         'negative_pools': 'carried forward', 'roe_in_pool': False,
                                         'efficiency_energy_in_pool': LY.EE_ENERGY_IN_POOL_DEFAULT},
                        'transmission_usage_recovery': LY.TRANSMISSION_USAGE_RECOVERY_DEFAULT,
                        'efficiency_at_scale_note': EFFICIENCY_NOTE,
                        'bau_basis': 'published_plan',
                        'residential_sales_share': params['residential_sales_share'],
                        'flows_note': 'Customer savings split residential / business by the residential share of sales (EIA-861, 2024).',
                        'share_sweep_note': 'Each scenario and pace re-run at utility_share 0.20 / 0.30 / 0.40 with every other input fixed (default 0.30). Value creation is held constant across shares: the share moves value between customers and the utility; it does not change what flexibility delivers.',
                        'objective_sweep_note': 'Each scenario and pace re-run with an additional savings objective of 0 / 2.5 / 5 / 10% of its base (default 0%, base dist_revenue_requirement, net of 20% cost to achieve), every other input fixed. The objective is additional to the other layers by assumption.',
                        'objective_sweep_run_note': 'Each objective_sweep level carries its full chart data under run (yearly, waterfall_usd_month, value_flows_m), built exactly as the top-level run block.',
                        'earnings_note': 'earnings_total_m = equity return on rate base + shared savings earnings; earnings_per_rate_base = earnings_total_m / rate base (wires + program regulatory asset).',
                        'advance_note': 'advance: each scenario with the customer dividend advance on (default off in the model), at its enabled defaults: level bill credit for advance_credit_years from 2027 sized at 0.5 x the PV (at the financing rate) of the Cautious scenario recoverable savings, securitized at 4%, recovered through a rider withholding a share of each year total customer saving vs BAU (bill_savings), on a schedule that tracks credits actually paid; true-up pauses credits when behind schedule; recoveries capped so customers net saving is never negative. advance_stress: sized on Central, realized Cautious. worst_year_vs_bau = the largest shared-savings minus BAU average residential bill.',
                        'fast_start_note': 'fast_start: each scenario and pace with mechanism.fast_start on (first savings year 2027; near-term ramps at their defaults, i.e. none): yearly, waterfall_usd_month, value_flows_m and headline. advance_fast_start: the advance at its enabled defaults with fast start on; advance_fast_start_stress: the same, sized on Central and realized Cautious.',
                        'allocation_sweep_note': "allocation_sweep: each scenario and pace with the pool's customer share (the wires and program revenue-requirement reduction net of shared savings earnings, recovered through delivery rates) split between residential and non-residential customers by_sales (default: residential share of sales, EIA-861), per_customer (equal per customer: residential share of EIA-861 2024 customer counts) or custom (residential share 0.5). Capacity, transmission, losses, wholesale and efficiency energy savings follow load through existing rates and stay split by sales. Totals are the same under every option; by_sales equals the run block. Residential bills move by the reallocated amount per residential customer; non-residential savings per customer use EIA-861 2024 counts, held constant.",
                        'lookback_note': 'lookback: the starting point 2021-2026 from utilities/<utility>_lookback.json (engine/lookback.py; every figure with source, as_of and status). bill_trend: headline like-for-like trend, EIA-861 2021-2025 at the benchmark usage (delivery and supply where EIA reports delivery-only customers); bill_2026_tariff: the 2026 starting bill by category, shown separately; bill_levels_by_basis: 2021 (EIA) and 2026 (tariff) levels, different bases, not a change. rr_bridge: distribution revenue requirement on a FERC Form 1 functional basis 2021 -> 2025, then the approved 2026 rate-case step ($M nominal); rows (detailed) and grouped_rows (capital-driven, cost of capital, operating with normalised O&M, pension non-service, rate-case step). riders (Dominion): every Virginia rider, residential $/month at 1,000 kWh and revenue requirement by rate year, with the bill bridge. asked_granted_totals: requested against approved, cumulative and %, temporary rates separate. supply_side: influenced, not controlled, by the distribution utility.',
                        'transmission_note': 'Transmission (split formulation, METHODOLOGY 3.8a): customer savings, value flows and bills count (b), transmission upgrades deferred. (a), the lower share of zonal transmission costs (PJM: a lower network service peak load shifts part of the fixed zonal transmission cost to other customers in the zone), is reported separately as lower_share_of_zonal_transmission_costs (yearly $M and headline $B, undiscounted nominal) with cost_shifted_to_other_zone_customers alongside; it is not in customer savings, bills, the shared-savings pool or shared savings earnings (transmission.allocation_in_headline off). 0 in New York.' + TX_NOTE_MARKET.get(uj0.get('capacity_market'), ''),
                        'tornado_note': 'Tornado at Central (every input at central; low and high one at a time), per pace; change in the average residential monthly saving vs Central.',
                        'scenarios': list(LY.SCENARIOS), 'paces': list(LY.PACES), 'years': YEARS},
           'runs': {}, 'tornado': {}}
    out['lookback'] = LB.lookback_export(key, uj0)
    if uj0['forward_assumptions'].get('large_load'):
        out['metadata']['large_load_note'] = LARGE_LOAD_NOTE
    if uj0['forward_assumptions']['bau_plan'].get('_transmission_plan_note'):
        out['metadata']['transmission_plan_note'] = uj0['forward_assumptions']['bau_plan']['_transmission_plan_note']
    if 'company_series' in out['lookback']:
        out['metadata']['lookback_district_note'] = DISTRICT_NOTE
    for pace in LY.PACES:
        uj = with_pace(uj0, pace)
        out['runs'][pace] = {sc: run_export(uj, params, sc) for sc in LY.SCENARIOS}
        out['tornado'][pace] = tornado_rows(uj, params)
        at_scale, income = efficiency_block(uj, params)
        out.setdefault('efficiency_at_scale', {})[pace] = at_scale
        out.setdefault('efficiency_income', {})[pace] = income
        if uj0['forward_assumptions'].get('large_load'):
            out.setdefault('large_load_scenarios', {})[pace] = large_load_block(uj, params)
        out.setdefault('advance_stress', {})[pace] = advance_block(uj, params, 'Cautious', sizing='Central')
        out.setdefault('advance_fast_start_stress', {})[pace] = advance_block(with_fast_start(uj), params, 'Cautious',
                                                                              sizing='Central')
    return out


def _bill(uj, kwh):
    """Starting residential bill at a given usage, $/month nominal (the forward model's year-zero lines)."""
    u = copy.deepcopy(uj)
    u['starting_bill']['benchmark_kwh_month'] = kwh
    return float(sum(d['month'] for d in LY.starting_lines(u)))


def state_rate_cases(ctx):
    """
    Base rate cases since 2021: (decided rows, withdrawn rows, totals). The seven utilities come from their look-back
    files on the comparable basis stated there; the four FirstEnergy districts filed one case, so they are one row.
    """
    rows, out_, fe = [], [], []
    for k in PENNSYLVANIA:
        name = load_utility(k)[0]['short_name']
        for p in LB.load_lookback(k)['proceedings']:
            c = p['comparison']
            r = {'docket': p['docket'], 'utility': name, 'filed': LB._v(p['filed']), 'decided': LB._v(p['decided']),
                 'requested_m': LB._v(c['requested_m']), 'granted_m': LB._v(c['approved_m']), 'basis': c['basis'],
                 'roe_requested': LB._v(p['roe_requested']), 'roe_granted': LB._v(p['roe_granted']), 'small_utility': False}
            if p['status'] == 'withdrawn':
                out_.append({**r, 'status': 'withdrawn', 'notes': p['notes']})
            elif k in FE_PA:
                fe.append(r)
            else:
                rows.append({**r, 'status': 'decided'})
    rows.append({**fe[0], 'utility': 'FirstEnergy Pennsylvania (four rate districts, one filing)', 'status': 'decided',
                 'requested_m': sum(r['requested_m'] for r in fe), 'granted_m': sum(r['granted_m'] for r in fe),
                 'basis': 'annual increase requested against settled, sum of the four districts',
                 'districts': [{x: r[x] for x in ('utility', 'requested_m', 'granted_m')} for r in fe]})
    for c in ctx['small_utility_rate_cases']:
        rows.append({'docket': c['docket'], 'utility': c['utility'], 'filed': None, 'decided': c['decided'],
                     'effective': c['effective'], 'requested_m': LB._v(c['requested_m']), 'granted_m': LB._v(c['granted_m']),
                     'basis': 'annual increase requested against granted', 'roe_requested': None,
                     'roe_granted': LB._v(c['roe_granted']) if 'roe_granted' in c else None, 'small_utility': True,
                     'status': c['status'], 'source': c['requested_m']['source'], **({'notes': c['notes']} if 'notes' in c else {})})
    tot = lambda rs: {'cases': len(rs), 'requested_m': sum(r['requested_m'] for r in rs), 'granted_m': sum(r['granted_m'] for r in rs),
                      'granted_pct_of_requested': 100 * sum(r['granted_m'] for r in rs) / sum(r['requested_m'] for r in rs)}
    return rows, out_, {'seven_utilities': tot([r for r in rows if not r['small_utility']]),
                        'small_utilities': tot([r for r in rows if r['small_utility']]), 'all': tot(rows)}


def state_summary():
    """
    exports/Pennsylvania_summary.json: the seven modelled utilities together. Dollars are added; bills are never
    averaged without customer weights. Customer savings exclude the lower share of zonal transmission costs, which is a
    shift between customers (Met-Ed and Penelec share one transmission requirement), so the state total counts nothing twice.
    """
    with open(os.path.join(ROOT, 'shared', 'pennsylvania', 'context.json')) as f:
        ctx = json.load(f)
    h, dirty = source_commit()
    dollars = ('customer_savings_b_undiscounted', 'customer_savings_b_npv3', 'shared_savings_earnings_b')
    monthly = ('monthly_saving_2035', 'monthly_saving_2050')
    util, res = {}, {pace: {sc: {} for sc in LY.SCENARIOS} for pace in LY.PACES}
    for k in PENNSYLVANIA:
        uj0, params = load_utility(k)
        kwh = uj0['starting_bill']['benchmark_kwh_month']
        util[k] = {'short_name': uj0['short_name'], 'customers': uj0['electric_customers'],
                   'residential_customers': LB._v(uj0['forward_assumptions']['layers']['mechanism']['params']['residential_customers']),
                   'benchmark_kwh_month': kwh, 'starting_bill_usd_month': _bill(uj0, kwh),
                   f'starting_bill_usd_month_at_{STATE_BILL_KWH}_kwh': _bill(uj0, STATE_BILL_KWH),
                   'starting_bill_as_of': uj0['starting_bill']['as_of'], 'runs': {}}
        for pace in LY.PACES:
            uj = with_pace(uj0, pace)
            util[k]['runs'][pace] = {}
            for sc in LY.SCENARIOS:
                run = LY.project_layers(uj, params, scenario=sc)
                hd = headline(run)
                util[k]['runs'][pace][sc] = res[pace][sc][k] = {
                    **{x: hd[x] for x in dollars + monthly},
                    'of_which_avoided_distribution_losses_gross_b':
                        LY.system_summary(run)['of which avoided distribution losses ($B, undiscounted nominal)']}
    rc = {k: u['residential_customers'] for k, u in util.items()}
    w = lambda f: sum(rc[k] * f(k) for k in util) / sum(rc.values())
    add = dollars + ('of_which_avoided_distribution_losses_gross_b',)
    totals = {pace: {sc: {**{x: sum(r[x] for r in d.values()) for x in add},
                          **{f'{x}_customer_weighted': w(lambda k: d[k][x]) for x in monthly}}
                     for sc, d in by.items()} for pace, by in res.items()}
    seven = sum(u['customers'] for u in util.values())
    small = sum(LB._v(s['customers']) for s in ctx['small_utilities'])
    decided, withdrawn, rc_tot = state_rate_cases(ctx)
    return {'metadata': {'state': 'Pennsylvania', 'source_commit': h, 'source_modified_since_commit': dirty,
                         'generated': date.today().isoformat(), 'years': YEARS, 'scenarios': list(LY.SCENARIOS), 'paces': list(LY.PACES),
                         'dollar_basis': 'Nominal dollars. Cumulative 2026-2050 figures in $B, undiscounted unless labelled npv3 (NPV at 3%, 2026 $). Bills and monthly savings are residential, $/month nominal. Monthly savings are for each utility\'s average residential customer.',
                         'note': 'Illustrative scenarios, not forecasts. Totals add the seven utilities in dollars. Monthly figures for the state are weighted by residential customers.',
                         'no_double_counting_note': 'Customer savings leave out the lower share of zonal transmission costs, which moves cost to other customers (between Met-Ed and Penelec, which share one transmission requirement, and to Ohio, Maryland, West Virginia and Virginia for the ATSI and APS zones). Each utility\'s capacity saving is its own avoided obligation; no market-price effect is counted.',
                         'bill_note': f'starting_bill_usd_month uses each utility\'s own benchmark usage; starting_bill_usd_month_at_{STATE_BILL_KWH}_kwh prices the same tariffs at {STATE_BILL_KWH} kWh for a like-for-like comparison.'},
            'utilities': util, 'totals': totals,
            'customers': {'seven_utilities': seven, 'small_utilities': small, 'small_utilities_share': small / (seven + small)},
            'starting_bill_customer_weighted': {f'at_{STATE_BILL_KWH}_kwh_usd_month': w(lambda k: util[k][f'starting_bill_usd_month_at_{STATE_BILL_KWH}_kwh'])},
            'small_utilities': {'note': 'Context only: no forward model, because no published capital plan was located.', 'rows': ctx['small_utilities']},
            'rate_cases': {'note': 'Every base rate case located since 2021, $M a year nominal. Duquesne Light is net of revenue already collected in surcharges; PECO 2024 is before its one-time 2025 credit. Withdrawn cases are listed separately and are in no total.',
                           'decided': decided, 'withdrawn': withdrawn, 'totals': rc_tot}}


def main(argv):
    keys = argv or list(UTILITIES) + [STATE_SUMMARY]
    os.makedirs(OUT_DIR, exist_ok=True)
    for k in keys:
        data = state_summary() if k == STATE_SUMMARY else build_export(k)
        path = os.path.join(OUT_DIR, f'{k}.json')
        with open(path, 'w') as f:
            json.dump(data, f, indent=1)
        print(f'Wrote exports/{k}.json')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
