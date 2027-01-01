# PECO: data notes

*Key `PECO`; notebook `GridDividend_Pennsylvania.ipynb`; data `utilities/PECO.json` and `utilities/PECO_lookback.json`. As of 30 December 2026.*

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
| Monthly saving 2035 / 2050 | 1.55 / 5.47 | 4.34 / 17.72 | 8.73 / 35.68 |
| Customer savings 2026–50, $B undiscounted (NPV 3%) | 1.46 (0.88) | 5.62 (3.39) | 12.81 (7.75) |
| Shared savings earnings, $B undiscounted | 0.63 | 2.41 | 5.49 |

At the state-policy pace Central is $4.35 / $18.08 a month and $5.97B. It adds little ($0.35B), because PJM's EV forecast is close to the utility forecast.

**Where the savings come from** (Central, $B undiscounted nominal, 2026–50):

| Source | Gross value | Earnings | To customers |
|---|---:|---:|---:|
| Delivery (deferred and right-sized capex) | 5.63 | 1.69 | 3.94 |
| Capacity | 1.39 | 0.42 | 0.97 |
| Distribution losses | 0.38 | 0.11 | 0.26 |
| Wholesale energy | 0.10 | 0.03 | 0.07 |
| Efficiency energy | 2.53 | 0.76 | 1.77 |
| Program costs | −1.99 | −0.60 | −1.40 |
| **Total** | **8.03** | **2.41** | **5.62** |

Every source is in the pool, so earnings are 30% of the net value.

**Sensitivities, Central** (apart from the scenarios and the tornado):

| Case | Saving 2035 | Saving 2050 | Customer savings, $B undiscounted (NPV 3%) | Earnings, $B |
|---|---:|---:|---:|---:|
| Central | 4.34 | 17.72 | 5.62 (3.39) | 2.41 |
| Distribution capex −20% | 3.64 | 14.59 | 4.83 (2.92) | 2.07 |
| ROE 7.0% (HB 2224) in both cases | 3.82 | 15.44 | 5.08 (3.07) | 2.18 |
| Capacity price +5% a year | 4.37 | 17.92 | 5.71 (3.44) | 2.45 |
| Core load −0.5% a year (PJM without large loads; growth link off) | 4.21 | 15.18 | 4.47 (2.74) | 1.92 |
| Settings before 30 December 2026 (METHODOLOGY 3.8b, 3.9b) | 5.40 | 20.48 | 6.38 (3.87) | 1.65 |

- **ROE.** The 2026 revenue requirement is held at the rate-case level, so this case shows how a lower return changes the value of deferral. It does not show the rate cut a lower ROE would bring.
- **Capex.** The plan predates the withdrawal of the 2026 rate case. If PECO spends less, BAU and the saving are both lower.

## Published-plan BAU

- **Distribution capex:** $1,325M / $1,125M / $1,275M / $1,475M for 2026–2029 (`_VERIFY`). **It may be too high** after the withdrawal.
- **Category split:** RG&E's as a proxy. PECO's infrastructure filing (P-2025-3056987) has no growth category.
- **Transmission rests on an unconfirmed plan** (`_VERIFY`). The line goes from $9.22 a month in 2026 to $21.80 in 2030 and $33.17 in 2035 (nominal), in BAU and shared savings alike. No saving or earnings figure depends on it.
  - *2025–2029:* Exelon's published capex, $200M / $450M / $800M / $825M / $925M (Q1 2026 deck, 6 May 2026, slide 25; the series is labelled "Electric Transmission"). The February 2025 plan had $200M / $250M / $325M / $350M for 2025–2028. Rate base rolls forward from $1.39B to about $4.1B.
  - *What was checked:* PECO's FERC formula-rate filings give a 13-month average transmission rate base of $1,362M for 2025 (actual) and $1,430M for 2026 (projected). The model averages $1,591M in 2026, so its path probably runs early. The filings stop at 2026. PJM's project list shows $71M / $277M / $200M of open PECO projects entering service in 2027 / 2028 / 2029, by in-service date and without customer-driven projects not yet approved. Neither confirms the plan, and neither contradicts it.
  - *After 2029:* a range, in 2029 $ rising with inflation: low $200M, central $640M (2025–2029 average), high $925M. The line in 2035 is $20.88, $33.17 and $41.14, and the 2050 BAU bill $389, $428 and $454 a month.
- **Load:** 0.48% a year without large loads, from the PUC outlook. PJM's 2026 forecast without large loads *falls* about 0.5% a year to 2030, so this may be high; the −0.5% case is in the sensitivities. The growth link is on (0.48% is above the 0.25% rule).
- **Large loads:** 0 / 537 / 1,074 MW by 2030, sharing transmission costs. Low keeps the transmission plan and adds no load; it is not a world without data centres.
- **Rate-base check.** PECO publishes no distribution rate-base path, so nothing is reconciled. The only published year is 2025 ($13.9B total, 65% distribution). As an indirect check, Exelon's company-wide path (2025–2029) falls 5.4–7.7% a year before new capex, against 3.5% in the model. At those rates PECO would reach about $11.8B in 2029, not the model's $12.8B. Customer savings would not change; the 2050 BAU bill would be about $6 a month lower.
- **Act 129 Phase V daily load shifting** is BAU: 8.9 / 9.9 / 10.9 / 11.9 / 13.0 MW for 2026–2030. PECO's 264.5 MW plan also counts 253.5 MW from efficiency, which is BAU too. Shared savings counts only what is above both.
- **Zone:** PECO is the whole PJM zone (share 1.0). The transmission cost shift is zero without large loads, and $0.06B (undiscounted) moves to them at Central.

## Large-load scenarios

Central shared savings; nominal $/month, 700 kWh. Customer savings, earnings and the monthly saving are the same in all of them.

**The 25, 50 and 75% shares are illustrative.** There is no PECO evidence for the share of transmission growth that data centres cause, and PECO has not proposed a cost-causation rule, as far as was located. The table shows what each assumption would do. It is not a finding about PECO's bill, and no net effect is stated.

| Scenario | Transmission line 2030 / 2035 |
|---|---|
| Today's tariff (Central) | 21.80 / 33.17 |
| Large loads pay their way, 25% of growth (illustrative) | 18.48 / 28.12 |
| Large loads pay their way, 50% (illustrative) | 15.15 / 23.06 |
| Large loads pay their way, 75% (illustrative) | 11.83 / 18.01 |
| Built, but the load doesn't come: 0% arrives | 23.17 / 35.21 |
| Built, but the load doesn't come: 50% arrives | 22.46 / 34.16 |
| No data centres (illustrative) | 16.11 / 24.48 |

The scenarios are described in [METHODOLOGY 3.2a](../METHODOLOGY.md). Any effect occurs in BAU and shared savings alike, so it is not a shared saving.

## Utility-specific vs borrowed

**Utility-specific:** bill, rate cases, load, efficiency (state potential study), demand response path, capacity zone and price, transmission rate, losses.

**Borrowed (proxies):** network bands and sub-band (Dominion); upgrade delays (Con Edison); capex split (RG&E); ramp limits, upgrade cost, demand response cost and efficiency kW per MWh (Pepco / EmPOWER); storage and other DER (DOE low end).

## Main `_VERIFY` gaps, by effect on the 2050 saving

| Input | Range tested | Change in 2050 saving, $/month |
|---|---|---:|
| Distribution revenue (total revenue × share) | ±10% | +2.09 / −1.71 |
| Transmission load-driven share | 0 to 0.30 | 0 / +1.40 |
| Distribution capex plan | ±10% | ±1.57 |
| Supply price growth | low / high | −0.51 / +1.01 |
| Capex category split | no growth category / Con Edison's split | −0.82 / −1.24 |
| Reinforcement lead time | low / high | +0.48 / −1.06 |
| Locational match of flexible MW | low / high | −0.91 / +0.87 |
| Planning headroom | low / high | −0.66 / −0.78 |
| Network loading bands (mean) | 70% / 90% | −0.76 / −0.27 |
| Peak demand | ±10% | +0.74 / −0.62 |
| Storage cost | low / high | −0.48 / +0.24 |
| ROE | ±60 basis points | ±0.45 |

Every other `_VERIFY` input moves it by $0.40 or less.

## Look-back 2021–2026

- **Bill (EIA-861 at 700 kWh, $/month):** $88.19 (2021) → $126.11 (2025). Delivery is $22.98 of the $37.93 rise.
- **Tariff bill, January 2022 → December 2026:** $106.95 → $174.53. Distribution and riders +$23.73; supply with transmission +$43.86. The 2022 split between base rate and riders was not located, and the 2022 supply price is from a secondary site (`_VERIFY`).
- **Distribution revenue requirement ($M):** 1,431 (2021) → 1,895 (2025) → 1,959 (2026). Capital +241, operating +211, cost of capital +12, end of the one-time credit +64.
- **Asked against granted:** $486M of $710M (68%), two settled cases.
- **Not located:** requested ROE in 2021 and 2026, and the residential share of either increase.
