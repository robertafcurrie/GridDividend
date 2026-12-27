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

**Sensitivities, Central** (apart from the scenarios and the tornado):

| Case | Saving 2035 | Saving 2050 | Customer savings, $B undiscounted (NPV 3%) | Earnings, $B |
|---|---:|---:|---:|---:|
| Central | 5.47 | 20.16 | 6.38 (3.87) | 1.65 |
| Distribution capex −20% | 4.77 | 17.03 | 5.59 (3.40) | 1.31 |
| ROE 7.0% (HB 2224) in both cases | 4.95 | 17.88 | 5.84 (3.55) | 1.42 |
| Capacity price +5% a year | 5.50 | 20.36 | 6.47 (3.92) | 1.69 |

- **ROE.** The 2026 revenue requirement is held at the rate-case level, so this case shows how a lower return changes the value of deferral. It does not show the rate cut a lower ROE would bring.
- **Capex.** The plan predates the withdrawal of the 2026 rate case. If PECO spends less, BAU and the saving are both lower.

## Published-plan BAU

- **Distribution capex:** $1,325M / $1,125M / $1,275M / $1,475M for 2026–2029 (`_VERIFY`). **It may be too high** after the withdrawal.
- **Category split:** RG&E's as a proxy. PECO's infrastructure filing (P-2025-3056987) has no growth category.
- **Transmission:** rate base rolled forward from $1.39B to about $4.1B in 2029 on Exelon's plan. That takes the transmission line from $9.22 to $23.46 a month by 2030.
- **Load:** 0.48% a year without large loads, from the PUC outlook. PJM's 2026 forecast without large loads *falls* about 0.5% a year to 2030, so this may be high.
- **Large loads:** 0 / 537 / 1,074 MW by 2030, sharing transmission costs.
- **Zone:** PECO is the whole PJM zone (share 1.0). The transmission cost shift is zero without large loads, and $0.06B (undiscounted) moves to them at Central.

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
| Reinforcement lead time | low / high | +0.48 / −1.06 |
| Locational match of flexible MW | low / high | −0.91 / +0.87 |
| Transmission growth after the plan | low / high | −0.25 / +0.83 |
| Planning headroom | low / high | −0.66 / −0.78 |
| Peak demand | ±10% | +0.73 / −0.61 |
| Storage cost | low / high | −0.48 / +0.24 |
| ROE | ±60 basis points | ±0.45 |

Every other `_VERIFY` input moves it by $0.42 or less. Network bands and the category split were not varied here.

## Look-back 2021–2026

- **Bill (EIA-861 at 700 kWh, $/month):** $88.19 (2021) → $126.11 (2025). Delivery is $22.98 of the $37.93 rise.
- **Tariff bill, January 2022 → December 2026:** $106.95 → $174.53. Distribution and riders +$23.73; supply with transmission +$43.86. The 2022 split between base rate and riders was not located.
- **Distribution revenue requirement ($M):** 1,431 (2021) → 1,895 (2025) → 1,959 (2026). Capital +241, operating +211, cost of capital +12, end of the one-time credit +64.
- **Asked against granted:** $486M of $710M (68%), two settled cases.
- **Not located:** requested ROE in 2021 and 2026, and the residential share of either increase.
