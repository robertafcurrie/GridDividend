# PECO: data notes

*Key `PECO`; notebook `GridDividend_Pennsylvania.ipynb`; data `utilities/PECO.json` and `utilities/PECO_lookback.json`. As of 27 December 2026.*

Every input with its value, source and status is in [../ASSUMPTIONS.md](../ASSUMPTIONS.md); the method is in [../METHODOLOGY.md](../METHODOLOGY.md). The Pennsylvania rules that apply to both utilities are in the first section.

## Pennsylvania context

- **Regulator and market:** Pennsylvania PUC; PJM; wires-only. Default service is bought at auction under PUC-approved plans.
- **Return on equity.** Rate cases usually end in a settlement that states no ROE. The model uses **10.05%**, the PUC's benchmark equity return for the electric distribution improvement charge. It is a proxy (`_VERIFY`), **not an authorised base-rate return**.
- **DSIC** (66 Pa.C.S. § 1350 et seq.): a quarterly tracker that recovers part of distribution capex between cases and resets to zero when base rates change. It is a `distribution_rider`.
- **Act 129 Phase V** (June 2026 to May 2031) is BAU. Shared savings counts only efficiency above the approved plan, and Phase V's daily load shifting is in `programs.bau_path_dr`. The law caps spending at 2% of 2006 revenue (§ 2806.1(g)), a limit shared savings could relax.
- **Act 58 of 2018** (66 Pa.C.S. § 1330) already lets a utility propose performance-based rates, decoupling or a multiyear plan in a base rate case.
- **Proposals, not law, and not in BAU:** HB 2224 (default ROE at the 10-year Treasury plus 2 points; passed the House 202–0 on 22 June 2026), HB 2264 (virtual power plants; passed the House in June 2026; Senate status not confirmed) and HB 2380 (utility storage; 3,000 MW by 2033 in PUC testimony of 1 June 2026).
- **PUC working group on ratemaking** (set up 10 September 2026): a technical conference on large-load cost allocation was held on 17 November; comments closed on 18 December.
- **Taxes:** no sales tax on residential electricity. The 5.9% gross receipts tax is inside the rates, so its line is zero.
- **Electrification.** Pennsylvania has no enacted target. The state-policy pace uses PJM's own EV forecast; no other state's target is borrowed.

## Starting point

**Rate cases.**

| Docket | Requested | Settled | Status |
|---|---:|---:|---|
| R-2021-3024601 | $246M | $132M | Rates from 1 January 2022 |
| R-2024-3046931 | $464M | $354M, less a one-time $64M credit in 2025 | Rates from 1 January 2025 |
| R-2026-3060859 | $429M (12.5%; +$20.08/month at 700 kWh) | – | Filed 30 March 2026, withdrawn 16 April 2026 |

| Field | Value | Notes |
|---|---|---|
| Rate base | $9,035M | `_VERIFY`; Exelon Q1 2026 deck |
| ROE | 10.05% | `_VERIFY` proxy |
| Equity ratio | 54.6% | `_VERIFY`; transmission formula rate |
| Annual capex | $1,300M | `_VERIFY`; plan average |
| Total revenue | $3,828M | FERC Form 1 2025; distribution share 0.552 derived |
| Customers | 1,706,342 | |
| Peak | 8,379 MW | 2025 actual |
| Energy | 35,988 GWh | |
| Property tax | 0.12% | Derived, Form 1 |

**Residential bill.** Rate R with default service at 700 kWh/month, rates from 1 December 2026. The total is **$174.53/month**, against $174.46 on a secondary site (GreenCalculus). PECO folds its riders into one distribution price; the lines below split it with the rider pages.

| Category | $/month | Main lines |
|---|---:|---|
| Distribution base | 77.54 | Fixed charge $11.29; variable charge without riders |
| Distribution riders | 0.80 | DSIC 1.05%; small COVID-19 and fibre riders |
| Program surcharges | 3.21 | Core: Act 129 $1.62. Not core: universal service $2.01, nuclear decommissioning −$0.42 |
| Supply, including capacity | 83.79 | The model splits capacity out |
| Transmission | 9.22 | Transmission charge $6.97; non-bypassable part $2.25 |
| Taxes and fees | −0.03 | State tax adjustment |

The DSIC applies to the whole distribution charge, which includes the non-bypassable transmission charge, so it moves slightly with transmission.

## Results (nominal $)

| | Cautious | Central | Ambitious |
|---|---:|---:|---:|
| Monthly saving 2035 / 2050 | 1.55 / 5.47 | 5.47 / 20.16 | 11.01 / 40.61 |
| Customer savings 2026–50, $B undiscounted (NPV 3%) | 1.46 (0.88) | 6.38 (3.87) | 14.35 (8.71) |
| Shared savings earnings, $B undiscounted | 0.63 | 1.65 | 3.96 |

At the state-policy pace Central is $5.47 / $20.48 a month and $6.75B. It adds little ($0.37B), because PJM's EV forecast is close to the utility forecast.

**Where the savings come from** (Central, $B undiscounted nominal, 2026–50):

| Source | Gross value | In the pool | Earnings | To customers |
|---|---:|---|---:|---:|
| Delivery (deferred and right-sized capex) | 5.63 | yes | 1.69 | 3.94 |
| Capacity | 1.39 | yes | 0.42 | 0.97 |
| Distribution losses | 0.38 | yes | 0.11 | 0.26 |
| Wholesale energy | 0.10 | yes | 0.03 | 0.07 |
| Efficiency energy | 2.53 | **no** | 0 | 2.53 |
| Program costs | −1.99 | yes | −0.60 | −1.40 |
| **Total** | **8.03** | pool 5.50 | **1.65** | **6.38** |

Delivery is the largest source, and it is in the pool. PECO therefore earns more per dollar of customer savings than PPL Electric.

**Sensitivities, Central** (apart from the scenarios and the tornado):

| Case | Saving 2035 | Saving 2050 | Customer savings, $B undiscounted (NPV 3%) | Earnings, $B |
|---|---:|---:|---:|---:|
| Central | 5.47 | 20.16 | 6.38 (3.87) | 1.65 |
| Distribution capex −20% | 4.77 | 17.03 | 5.59 (3.40) | 1.31 |
| ROE 7.0% (HB 2224) in both cases | 4.95 | 17.88 | 5.84 (3.55) | 1.42 |
| Capacity price +5% a year | 5.50 | 20.36 | 6.47 (3.92) | 1.69 |
| Core load −0.5% a year (PJM without large loads; growth link off) | 5.42 | 17.82 | 5.16 (3.17) | 1.24 |
| `transmission_usage_recovery` `respread` | 4.78 | 18.66 | 6.38 (3.87) | 1.65 |

- **ROE.** The 2026 revenue requirement is held at the rate-case level, so this case shows how a lower return changes the value of deferral. It does not show the rate cut a lower ROE would bring.
- **Capex.** The plan predates the withdrawal of the 2026 rate case. If PECO spends less, BAU and the saving are both lower.

## Published-plan BAU

- **Distribution capex:** $1,325M / $1,125M / $1,275M / $1,475M for 2026–2029 (`_VERIFY`). **It may be too high** after the withdrawal.
- **Category split:** RG&E's as a proxy. PECO's infrastructure filing (P-2025-3056987) has no growth category.
- **Transmission:** rate base rolled forward from $1.39B to about $4.1B in 2029 on Exelon's plan. That takes the transmission line from $9.22 to $23.46 a month by 2030.
- **Load:** 0.48% a year without large loads, from the PUC outlook. PJM's 2026 forecast without large loads *falls* about 0.5% a year to 2030, so this may be high; the −0.5% case is in the sensitivities. The growth link is on (0.48% is above the 0.25% rule).
- **Large loads:** 0 / 537 / 1,074 MW by 2030, sharing transmission costs. Low keeps the transmission plan and adds no load; it is not a world without data centres.
- **Rate-base check.** PECO publishes no distribution rate-base path, so nothing is reconciled. The only published year is 2025 ($13.9B total, 65% distribution). As an indirect check, Exelon's company-wide path (2025–2029) falls 5.4–7.7% a year before new capex, against 3.5% in the model. At those rates PECO would reach about $11.8B in 2029, not the model's $12.8B. Customer savings would not change; the 2050 BAU bill would be about $6 a month lower. Its transmission path is the model's own (below), with no published figure to compare.
- **Act 129 Phase V daily load shifting** is BAU: 8.9 / 9.9 / 10.9 / 11.9 / 13.0 MW for 2026–2030. PECO's 264.5 MW plan also counts 253.5 MW from efficiency, which is BAU too. Shared savings counts only what is above both.
- **Zone:** PECO is the whole PJM zone (share 1.0). The transmission cost shift is zero without large loads, and $0.06B (undiscounted) moves to them at Central.

## Large-load scenarios

Central shared savings; nominal $/month, 700 kWh. Customer savings ($6.38B) and earnings ($1.65B) are the same in all of them:

| Scenario | Transmission line 2030 / 2035 | Monthly saving 2035 / 2050 |
|---|---|---|
| Today's tariff (Central) | 23.46 / 37.20 | 5.47 / 20.16 |
| Large loads pay their way, 25% of growth | 19.73 / 31.27 | 5.36 / 19.92 |
| Large loads pay their way, 50% | 15.99 / 25.35 | 5.25 / 19.68 |
| Large loads pay their way, 75% | 12.25 / 19.42 | 5.14 / 19.45 |
| Built, but the load doesn't come: 0% arrives | 24.94 / 39.48 | 5.51 / 20.25 |
| Built, but the load doesn't come: 50% arrives | 24.18 / 38.31 | 5.49 / 20.20 |
| No data centres | 16.99 / 26.90 | 5.28 / 19.74 |

The scenarios are described in [METHODOLOGY 3.2a](../METHODOLOGY.md). PECO has not proposed a cost-causation rule, as far as was located; the share is an assumption (`_VERIFY`). The transmission data centres cause adds $7.95 a month in 2030 and their share of the system takes off $1.48. This happens in BAU and shared savings alike, so it is not a shared saving.

## Utility-specific vs borrowed

**Utility-specific:** bill, rate cases, load, efficiency (state potential study), demand response path, capacity zone and price, transmission rate, losses.

**Borrowed (proxies):** network bands and sub-band (Dominion); upgrade delays (Con Edison); capex split (RG&E); ramp limits, upgrade cost, demand response cost and efficiency kW per MWh (Pepco / EmPOWER); storage and other DER (DOE low end).

## Main `_VERIFY` gaps, by effect on the 2050 saving

| Input | Range tested | Change in 2050 saving, $/month |
|---|---|---:|
| Distribution revenue (total revenue × share) | ±10% | +2.09 / −1.71 |
| Transmission load-driven share | 0 to 0.30 | 0 / +1.95 |
| Distribution capex plan | ±10% | ±1.57 |
| Supply price growth | low / high | −0.70 / +1.40 |
| Capex category split | no growth category / Con Edison's split | −0.82 / −1.24 |
| Reinforcement lead time | low / high | +0.48 / −1.06 |
| Locational match of flexible MW | low / high | −0.91 / +0.87 |
| Transmission growth after the plan | low / high | −0.25 / +0.83 |
| Planning headroom | low / high | −0.66 / −0.78 |
| Network loading bands (mean) | 70% / 90% | −0.76 / −0.27 |
| Peak demand | ±10% | +0.73 / −0.61 |
| Storage cost | low / high | −0.48 / +0.24 |
| ROE | ±60 basis points | ±0.45 |

Every other `_VERIFY` input moves it by $0.42 or less.

## Look-back 2021–2026

- **Bill (EIA-861 at 700 kWh, $/month):** $88.19 (2021) → $126.11 (2025). Delivery is $22.98 of the $37.93 rise.
- **Tariff bill, January 2022 → December 2026:** $106.95 → $174.53. Distribution and riders +$23.73; supply with transmission +$43.86. The 2022 split between base rate and riders was not located, and the 2022 supply price is from a secondary site (`_VERIFY`).
- **Distribution revenue requirement ($M):** 1,431 (2021) → 1,895 (2025) → 1,959 (2026). Capital +241, operating +211, cost of capital +12, end of the one-time credit +64.
- **Asked against granted:** $486M of $710M (68%), two settled cases.
- **Not located:** requested ROE in 2021 and 2026, and the residential share of either increase.
