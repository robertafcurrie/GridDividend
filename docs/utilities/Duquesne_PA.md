# Duquesne Light: data notes

*Key `DLC`; notebook `GridDividend_Pennsylvania.ipynb`; data `utilities/Duquesne_PA.json` and `utilities/Duquesne_PA_lookback.json`. As of 1 January 2027.*

Every input with its value, source and status is in [../ASSUMPTIONS.md](../ASSUMPTIONS.md); the method is in [../METHODOLOGY.md](../METHODOLOGY.md). The rules for all Pennsylvania utilities (ROE proxy, DSIC, Act 129, proposals not in BAU) are in [PECO.md](PECO.md#pennsylvania-context).

## Starting point

**Rate case R-2024-3046523.** Filed 20 March 2024; $133.1M requested, or $101.1M net of revenue already collected in surcharges, at an 11.5% ROE. Settled at **$85.1M ($53.0M net)**, approved 7 November 2024, effective 20 December 2024. The settlement states no ROE, rate base or capital structure. No newer case was located. The company is privately owned and has no investor deck.

| Field | Value | Notes |
|---|---|---|
| Rate base | $2,890M | `_VERIFY`; distribution, as filed for 2025. Quarterly earnings report, 12 months to September 2026: $3,094.5M. Starting there moves the 2050 saving by $0.04 |
| ROE | 10.05% | `_VERIFY` proxy |
| Equity ratio | 52.9% | Distribution, 12 months to September 2026. The securities filing projected 54.7% |
| Annual capex | $466M | Average of the two plan years |
| Total revenue | $1,345.5M | 2025 Form 1. Distribution share 0.515: $692.5M at settlement rates |
| Customers, peak, energy | 616,011; 2,695 MW; 12,310 GWh | PUC outlook, 2025 |
| Property tax | 0.048% | Derived, Form 1 |

**Residential bill.** Rate RS with default service at 600 kWh/month: **$162.82/month** in December 2026.

| Category | $/month | Notes |
|---|---:|---|
| Distribution base | 62.49 | Customer charge $13.00; 8.248¢/kWh |
| Distribution riders | 2.46 | DSIC 3.36% (`_VERIFY`: secondary site; the July to September rate, 2.17%, is from the PUC) |
| Program surcharges | 10.61 | Core: Act 129 $1.02. Not core: universal service $9.59 |
| Supply, including capacity | 68.23 | 11.372¢/kWh. The model splits capacity out |
| Transmission | 19.10 | 3.184¢/kWh |
| State tax adjustment | −0.07 | |

- **Checks.** The utility's own line-item bill was $159.51 in June 2026; supply and the DSIC have risen since. A secondary site gives $162.92 for December, before the state tax adjustment ($162.89 here on that basis).
- **$138.68 for 20 December 2024 was not found** in a PUC or company document. The PUC release gives $130.67 rising to $135.88.

## Results (nominal $)

| | Cautious | Central | Ambitious |
|---|---:|---:|---:|
| Utility-forecast pace: monthly saving 2035 / 2050 | 2.06 / 5.98 | 3.92 / 12.73 | 7.07 / 23.00 |
| Utility-forecast pace: customer savings 2026–50, $B undiscounted (NPV 3%) | 0.94 (0.58) | 1.94 (1.19) | 3.85 (2.37) |
| Utility-forecast pace: shared savings earnings, $B undiscounted | 0.40 | 0.83 | 1.65 |
| State-policy pace: monthly saving 2035 / 2050 | 1.99 / 5.75 | 3.85 / 12.29 | 6.86 / 22.23 |
| State-policy pace: customer savings 2026–50, $B undiscounted (NPV 3%) | 1.08 (0.67) | 2.25 (1.37) | 4.38 (2.67) |
| State-policy pace: shared savings earnings, $B undiscounted | 0.46 | 0.96 | 1.88 |

**Where the savings come from** (Central, $B undiscounted nominal, 2026–50):

| Source | Gross value | Earnings | To customers |
|---|---:|---:|---:|
| Delivery (deferred and right-sized capex) | 1.50 | 0.45 | 1.05 |
| Capacity | 0.60 | 0.18 | 0.42 |
| Distribution losses | 0.16 | 0.05 | 0.11 |
| Wholesale energy | 0.03 | 0.01 | 0.02 |
| Efficiency energy | 1.43 | 0.43 | 1.00 |
| Program costs | −0.96 | −0.29 | −0.67 |
| **Total** | 2.77 | 0.83 | 1.94 |

**Nothing waits for an upgrade in BAU at the utility-forecast pace.** Core peak is forecast to fall 0.27% a year, so there is no Upgrade Delay to avoid. At the state-policy pace, 21 MW-years are avoided at Central.

| Sensitivity, Central | Saving 2035 / 2050 | Customer savings, $B undiscounted (NPV 3%) | Earnings, $B |
|---|---:|---:|---:|
| Central | 3.92 / 12.73 | 1.94 (1.19) | 0.83 |
| ROE 7.0% (HB 2224) in both cases | 3.51 / 11.28 | 1.81 (1.12) | 0.77 |
| Settings before 30 December 2026 (METHODOLOGY 3.8b, 3.9b) | 5.60 / 16.40 | 2.37 (1.46) | 0.40 |
| RG&E category split instead of the plan's | 3.31 / 10.76 | 1.75 | 0.75 |
| Plan's fall (−7% a year) continued into the taper | 3.37 / 10.54 | 1.72 | 0.74 |

**Top ten inputs:**

| Input | Swing in the 2050 saving, $/month | Status |
|---|---:|---|
| `objective.objective_pct` | 12.00 | setting |
| `bau_plan.addressable_replacement` | 11.12 | setting |
| `roe.roe_delta` | 6.10 | derived |
| `mechanism.utility_share` | 3.88 | derived |
| `bau_plan.category_shares` | 2.76 | `_VERIFY` |
| `projection.supply_energy_growth` | 2.27 | `_VERIFY` |
| `programs.ee_incremental_savings_pct` | 1.38 | derived |
| `projection.program_surcharge_growth` | 1.18 | `_VERIFY` |
| `programs.ee_levelised_cost_kwh` | 1.08 | derived |
| `programs.mw_2050_dr` | 0.97 | derived |

## Published-plan BAU

- **Distribution capex:** $483.0M (2026) and $449.3M (2027), `_VERIFY`. Derived: total capital in the securities filing of 31 July 2025 ($542.4M and $484.1M, excluding AFUDC) less transmission in the FERC filing of April 2026 ($59.4M and $34.8M). It includes information technology and general plant.
  - After 2027 it starts flat, then tapers. Two years don't make a trend, and the infrastructure plan rises again in 2028.
  - The company's "$2.7 billion through 2030" could not be tied to years or spending types, so it is not used.
- **Category split** (`_VERIFY`): growth 7.8%, replacement 69.7%, other 22.5%, from the same filing. Resiliency projects also address capacity needs, so growth may be higher. RG&E's split is the high case.
- **Load:** −0.27% a year. The PUC outlook gives +0.07%, which includes 46 MW of large load. The growth link is off (below the 0.25% rule).
- **Transmission:** rate base $808M (2025) and $869M (2026) from the FERC formula rate, then rolled forward with its FERC-730 capex to $970M in 2030 (derived). None is counted as avoidable: core peak is falling.
- **Act 129 Phase V** is BAU: 274.7 GWh over five years and 4.6 MW a year of daily load shifting.
- **Zone:** the whole DLCO zone, so the transmission cost shift is zero without large loads ($0.01B moves to them at Central).

## Large loads

Low none; Central 46 / 75 / 87 MW (2030 / 2031 / 2032), the adjustment PJM accepted; High 250 MW by 2030, the company's 2025 request. **Its September 2026 request is smaller and later**: 4 MW in 2031, 109 MW in 2035, 130 MW from 2037. No contract is above 50 MW. Savings and earnings are the same in every scenario. **The 25, 50 and 75% shares are illustrative:**

| Transmission line 2030 / 2035, $/month nominal | Duquesne Light |
|---|---|
| Today's tariff (Central) | 21.19 / 25.61 |
| Large loads pay their way, 25% of growth (illustrative) | 20.64 / 24.40 |
| Large loads pay their way, 50% (illustrative) | 20.09 / 23.18 |
| Large loads pay their way, 75% (illustrative) | 19.54 / 21.96 |
| Built, but the load doesn't come: 0% arrives | 21.55 / 26.46 |
| Built, but the load doesn't come: 50% arrives | 21.37 / 26.03 |
| No data centres (illustrative) | 20.43 / 23.95 |

## Utility-specific vs borrowed

**Utility-specific:** bill, rate case, capex, category split, transmission, load, large loads, efficiency, demand response, capacity zone and price, losses (7.2%, transmission and distribution).

**Borrowed (proxies):** as for [PECO](PECO.md#utility-specific-vs-borrowed), except the category split.

## Look-back 2021–2026

| Line-item bill, $/month nominal | Duquesne Light: May 2021 → Dec 2026 |
|---|---|
| Distribution base | 48.64 → 62.49 |
| Distribution riders | 2.22 → 2.46 |
| Program surcharges | 6.88 → 10.61 |
| Supply, including capacity | 31.20 → 68.23 |
| Transmission | 11.19 → 19.10 |
| Taxes | 0.00 → -0.07 |
| **Total** | 100.12 → 162.82 |

| Distribution revenue requirement, $M nominal | 2021 | Capital | Cost of capital | Operating | Pension credits | Last Form 1 year | Approved step | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Duquesne Light | 624 | +89 | +5 | +44 | 0 | 763 (2025) | 0 | 763 |

- **EIA-861 at 600 kWh:** $97.27 (2021) → $140.82 (2025). Supply is $27.50 of the $43.56 rise.
- **No step in 2026:** the last increase took effect on 20 December 2024, before the 2025 accounts.
- **Asked against granted, net of surcharges:** $98.0M of $186.9M (52%) in two cases (2021: $45.0M of $85.8M; 2024: $53.0M of $101.1M). Residential customers took 55.9% and 56.5% of the increases on about a third of sales.
- General and intangible plant falls from $643M to $383M in Form 1 and unclassified plant rises by $541M. The cause was not located, so part of the capital change may be classification.
