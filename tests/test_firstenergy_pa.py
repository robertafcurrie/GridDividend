# tests/test_firstenergy_pa.py
# FirstEnergy Pennsylvania: one company plan, four rate districts. The district
# files take rate base, capex and large loads from shared/firstenergy_pa/company.json;
# these tests check that the districts add back to the published company figures,
# that nothing is counted twice, and that the company series is kept apart from
# the district look-backs.

import json
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tests'))

from engine import layers as LY, lookback as LB            # noqa: E402
from test_layers import FE_PA, UTILS, _utility             # noqa: E402

with open(os.path.join(ROOT, 'shared', 'firstenergy_pa', 'company.json')) as _f:
    COMPANY = json.load(_f)
CO, AL = COMPANY['company'], COMPANY['allocation']
UJ = {k: _utility(*next(u for u in UTILS if u[0] == k))[0] for k in FE_PA}
BP = {k: u['forward_assumptions']['bau_plan']['params'] for k, u in UJ.items()}


def _sum(f):
    return np.sum([f(k) for k in FE_PA], axis=0)


def test_districts_sum_to_company():
    """Rate base (start and path), capex and customers of the four districts equal the company's."""
    assert tuple(COMPANY['districts']) == FE_PA
    assert _sum(lambda k: UJ[k]['rate_base_start_m']) == pytest.approx(CO['rate_base_2025_m']['value'], abs=0.01)
    np.testing.assert_allclose(_sum(lambda k: BP[k]['plan_dist_capex_m']['value']), CO['plan_dist_capex_m']['value'], atol=0.01)
    np.testing.assert_allclose(_sum(lambda k: BP[k]['dist_rate_base_published_m']['value']), CO['rate_base_path_m']['value'], atol=0.01)
    assert _sum(lambda k: UJ[k]['electric_customers']) == CO['electric_customers']['value']
    for k in FE_PA:
        assert BP[k]['plan_years']['value'] == BP[k]['dist_rate_base_years']['value'] == CO['plan_years']['value']


def test_allocation_shares():
    """Shares sum to 1, follow the stated basis, and every district figure is the company figure x its share."""
    sh, rb = AL['share']['value'], AL['rate_base_settled_estimate_m']['value']
    for s in (sh, AL['large_load_share']['value']):
        assert sum(s.values()) == pytest.approx(1.0, abs=1e-9)
    for k in FE_PA:
        assert rb[k] == pytest.approx(AL['rate_base_filed_m']['value'][k] - AL['unamortised_deferral_m']['value'][k], abs=1e-6)
        assert sh[k] == pytest.approx(rb[k] / sum(rb.values()), abs=2e-6)
        np.testing.assert_allclose(BP[k]['plan_dist_capex_m']['value'], np.array(CO['plan_dist_capex_m']['value']) * sh[k], atol=0.11)
        # no alternative basis differs by more than ten points of share
        for c in AL['checks'].values():
            assert abs(c['value'][k] - sh[k]) < 0.10
    assert sum(rb.values()) == pytest.approx(CO['rate_base_2025_m']['value'], rel=0.01)


def test_large_loads_sum_to_company():
    """Central = contracted MW above 2026; high adds the pipeline; districts add up to the company."""
    c, q = CO['large_load_contracted_mw']['value'], CO['large_load_pipeline_mw']['value']
    path = {k: UJ[k]['forward_assumptions']['large_load']['params']['path_mw_added'] for k in FE_PA}
    assert sum(path[k]['central']['2031'] for k in FE_PA) == pytest.approx(c['2031'] - c['2026'], abs=0.3)
    for y in ('2031', '2035'):
        assert sum(path[k]['high'][y] for k in FE_PA) == pytest.approx(c[y] + q[y] - c['2026'], abs=0.3)
    assert all(set(path[k]['low'].values()) == {0} for k in FE_PA)


@pytest.mark.parametrize('key', FE_PA)
def test_published_rate_base_path(key):
    """BAU distribution rate base equals the district's share of the published path, without moving savings or earnings."""
    uj, p = _utility(*next(u for u in UTILS if u[0] == key))
    a = LY.project_layers(uj, p, overrides={('bau_plan', 'rate_base_reconciliation'): 'none'})
    b = LY.project_layers(uj, p)
    rb = b['bau'].set_index('year')['wires_rate_base_m']
    np.testing.assert_allclose(rb.loc[BP[key]['dist_rate_base_years']['value']], BP[key]['dist_rate_base_published_m']['value'], rtol=1e-12)
    for c in ('savings_pool_m', 'shared_savings_earnings_m', 'capex_m'):
        np.testing.assert_allclose(a['ss'][c], b['ss'][c], rtol=1e-9, atol=1e-9)


def test_company_series_is_separate():
    """District look-backs stop in 2023; the company series says which respondent each year comes from."""
    s = COMPANY['company_series']
    assert s['break_year'] == 2024
    assert [r['basis'] for r in s['years'].values()] == ['Sum of the four districts'] * 3 + ['FirstEnergy Pennsylvania Electric Company'] * 2
    for k in FE_PA:
        lb = LB.load_lookback(k)
        assert max(lb['bill']['eia_series']) == '2023' == LB.mid_year(lb) and '2025' not in lb['rr_bridge']['form1']
    tot = sum(LB.load_lookback(k)['rr_bridge']['form1']['2023']['np_distribution']['value'] for k in FE_PA)
    assert s['years']['2023']['np_distribution_m']['value'] == pytest.approx(tot, abs=0.1)


def test_settled_increase_sums_to_company():
    pr = {k: LB.load_lookback(k)['proceedings'][0] for k in FE_PA}
    assert sum(p['comparison']['approved_m']['value'] for p in pr.values()) == pytest.approx(225.0, abs=0.01)
    assert sum(p['comparison']['requested_m']['value'] for p in pr.values()) == pytest.approx(502.0, rel=0.005)
