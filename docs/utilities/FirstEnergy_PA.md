# FirstEnergy Pennsylvania: data notes

*Four rate districts of one company: Met-Ed (`MetEd`), Penelec (`Penelec`), Penn Power (`PennPower`) and West Penn Power (`WestPenn`). Notebook `GridDividend_Pennsylvania.ipynb`; data `utilities/<district>_PA.json`, `utilities/<district>_PA_lookback.json` and the company file `shared/firstenergy_pa/company.json`. As of 1 January 2027.*

Every input with its value, source and status is in [../ASSUMPTIONS.md](../ASSUMPTIONS.md); the method is in [../METHODOLOGY.md](../METHODOLOGY.md). The rules for all Pennsylvania utilities (ROE proxy, DSIC, Act 129, proposals not in BAU) are in [PECO.md](PECO.md#pennsylvania-context).

## One company, four districts

The four utilities merged into FirstEnergy Pennsylvania Electric Company on 1 January 2024. Rates and bills stay separate by district. The capital plan and rate base are published for the company only, so they are allocated:

| | Met-Ed | Penelec | Penn Power | West Penn Power |
|---|---:|---:|---:|---:|
| **Share used:** rate base in the 2024 filing, less the deferral | **29.7%** | **32.0%** | **8.9%** | **29.5%** |
| Check: plant in service, 2024 filing | 29.5% | 32.1% | 8.4% | 30.0% |
| Check: plant added in 2025 | 28.0% | 31.1% | 8.3% | 32.6% |
| Check: infrastructure plan 2025–2029 | 26.9% | 37.8% | 9.4% | 25.9% |
| Check: customers | 28.4% | 28.0% | 8.2% | 35.4% |

- The district figures behind the shares add up to $6,932.6M, against the $6.9B FirstEnergy publishes for 2025.
- `tests/test_firstenergy_pa.py` checks that rate base, capex, customers and large loads add back to the company.
- **The shares are held constant.** The infrastructure plan puts more into Penelec than the share does (37.8% against 32.0%), so Penelec's BAU capex may be low and the others' high.

## Starting point

**Rate case R-2024-3047068.** Filed 2 April 2024; $502M requested at an 11.3% ROE. Settled at **$225M**, approved 21 November 2024, effective 1 January 2025. No new base rates before 1 January 2027. No new filing was located, which does not prove that there is none.

| | Met-Ed | Penelec | Penn Power | West Penn Power |
|---|---:|---:|---:|---:|
| Settled increase (requested), $M a year | 39.6 (146.3) | 57.7 (133.0) | 25.0 (54.8) | 102.7 (169.8) |
| Rate base at the start, $M (`_VERIFY`) | 2,048 | 2,207 | 612 | 2,034 |
| Average capex 2026–2030, $M (`_VERIFY`) | 399 | 430 | 119 | 396 |
| Distribution revenue, $M | 508 | 529 | 152 | 531 |
| Customers | 596,196 | 588,827 | 172,848 | 743,007 |
| Peak 2025, MW | 3,003 | 2,895 | 895 | 3,912 |
| Sales 2025, GWh | 14,677 | 15,868 | 4,833 | 20,253 |
| Core peak growth a year | +0.13% | −0.05% | +0.80% | −0.85% |

ROE is the 10.05% proxy (`_VERIFY`). The equity ratio is the company's actual 54%.

**Residential bills.** Rate RS with default service at 1,000 kWh/month, December 2026:

| | Met-Ed | Penelec | Penn Power | West Penn Power |
|---|---:|---:|---:|---:|
| Distribution base | 62.63 | 79.40 | 65.80 | 52.06 |
| Distribution riders | 4.02 | 5.68 | 4.10 | 2.22 |
| Program surcharges | 14.98 | 20.66 | 14.25 | 12.82 |
| Supply, including capacity | 117.67 | 111.77 | 113.39 | 115.70 |
| Transmission | 29.86 | 24.87 | 24.67 | 12.62 |
| Taxes | −0.05 | −0.05 | −0.02 | 0.00 |
| **Total** | **229.12** | **242.33** | **222.19** | **195.42** |
| Secondary site, for comparison | 228.75 | 241.71 | 221.84 | 195.28 |

- **The totals are slightly above the secondary site** because the tariff applies the DSIC to every delivery line, and the site to fewer.
- **Transmission sits in two places.** Network service is inside the Price to Compare until 31 May 2027. Regional projects are in the Default Service Support Rider, charged to every customer (a small credit for Penn Power).
- **The network part is derived (`_VERIFY`)** from the November 2025 auction components, and may be high. FirstEnergy shows about $12 a month for the company on 1 January 2026; on the December 2026 rates here the districts pay $12.62 to $29.86. The total bill does not depend on it.
- FirstEnergy's own 1 January 2026 bill is $203: $107 generation, $12 transmission, $84 distribution.
- Met-Ed's Price to Compare is 14.422¢, as filed. The 14.442¢ figure was found only on a secondary site.

## Results (nominal $)

**Monthly saving on the average residential bill, 2035 / 2050:**

| | Met-Ed | Penelec | Penn Power | West Penn Power |
|---|---:|---:|---:|---:|
| Cautious, utility forecast | 2.28 / 4.42 | 2.17 / 3.98 | 2.09 / 4.96 | 1.85 / 3.42 |
| Central, utility forecast | 4.04 / 11.33 | 3.61 / 11.00 | 4.23 / 12.19 | 3.27 / 9.40 |
| Ambitious, utility forecast | 7.19 / 23.16 | 5.65 / 21.91 | 7.51 / 23.44 | 6.08 / 20.68 |
| Cautious, state policy | 2.11 / 4.13 | 2.12 / 3.84 | 2.06 / 4.85 | 1.73 / 3.18 |
| Central, state policy | 3.81 / 10.26 | 3.59 / 10.43 | 4.17 / 11.91 | 3.10 / 8.40 |
| Ambitious, state policy | 6.75 / 20.32 | 5.57 / 20.51 | 7.41 / 22.80 | 5.68 / 17.63 |

**Customer savings 2026–50, $B undiscounted (NPV 3%, 2026 $):**

| | Met-Ed | Penelec | Penn Power | West Penn Power |
|---|---:|---:|---:|---:|
| Cautious, utility forecast | 1.09 (0.69) | 1.23 (0.78) | 0.28 (0.18) | 1.15 (0.73) |
| Central, utility forecast | 2.27 (1.41) | 2.26 (1.40) | 0.63 (0.38) | 2.49 (1.55) |
| Ambitious, utility forecast | 4.47 (2.75) | 4.20 (2.59) | 1.28 (0.79) | 5.01 (3.11) |
| Cautious, state policy | 1.28 (0.80) | 1.33 (0.83) | 0.29 (0.18) | 1.38 (0.87) |
| Central, state policy | 2.62 (1.61) | 2.41 (1.49) | 0.64 (0.39) | 2.94 (1.82) |
| Ambitious, state policy | 5.03 (3.07) | 4.42 (2.71) | 1.31 (0.80) | 5.76 (3.54) |

**Shared savings earnings, $B undiscounted:**

| | Met-Ed | Penelec | Penn Power | West Penn Power |
|---|---:|---:|---:|---:|
| Cautious, utility forecast | 0.47 | 0.53 | 0.12 | 0.49 |
| Central, utility forecast | 0.97 | 0.97 | 0.27 | 1.07 |
| Ambitious, utility forecast | 1.91 | 1.80 | 0.55 | 2.15 |
| Cautious, state policy | 0.55 | 0.57 | 0.12 | 0.59 |
| Central, state policy | 1.12 | 1.03 | 0.28 | 1.26 |
| Ambitious, state policy | 2.16 | 1.89 | 0.56 | 2.47 |

**Where the savings come from** (Central, $B undiscounted nominal, 2026–50; 30% of each goes to earnings):

| Source (gross value) | Met-Ed | Penelec | Penn Power | West Penn Power |
|---|---:|---:|---:|---:|
| Delivery (deferred and right-sized capex) | 1.14 | 1.21 | 0.35 | 1.06 |
| Capacity | 0.79 | 0.76 | 0.23 | 0.97 |
| Distribution losses | 0.15 | 0.19 | 0.02 | 0.22 |
| Wholesale energy | 0.04 | 0.04 | 0.01 | 0.05 |
| Efficiency energy | 2.44 | 2.27 | 0.65 | 2.80 |
| Program costs | −1.31 | −1.24 | −0.38 | −1.54 |
| **Total** | 3.25 | 3.23 | 0.89 | 3.56 |

- **Efficiency energy is the largest source in every district**, and delivery is small, because there is almost no load growth to defer.
- **Penelec and West Penn Power: growth-driven deferral is nil.** Their core peaks are forecast to fall, so no load waits for an upgrade in BAU either.
- **West Penn Power's fall is mostly one step.** The outlook goes from 3,912 MW (2025) to 3,650 MW (2026) and then rises 0.66% a year. The −0.85% a year used here spreads that step and carries it past 2030, to 3,187 MW in 2050. Starting at 3,650 MW and growing 0.66% a year instead gives $2.87B of customer savings and $1.23B of earnings (undiscounted), and $3.22 / $8.81 a month.

**ROE 7.0% (HB 2224) in both cases, Central:**

| | Saving 2035 / 2050 | Customer savings, $B undiscounted (NPV 3%) | Earnings, $B |
|---|---:|---:|---:|
| Met-Ed | 3.72 / 10.19 | 2.19 (1.36) | 0.94 |
| Penelec | 3.14 / 9.34 | 2.17 (1.34) | 0.93 |
| Penn Power | 3.85 / 10.91 | 0.60 (0.37) | 0.26 |
| West Penn Power | 3.01 / 8.41 | 2.42 (1.51) | 1.04 |

**Top ten inputs, by swing in the 2050 saving ($/month):**

| | Met-Ed | Penelec | Penn Power | West Penn Power |
|---|---|---|---|---|
| 1 | `objective_pct` 11.48 | `objective_pct` 15.42 | `objective_pct` 11.37 | `objective_pct` 11.14 |
| 2 | `addressable_replacement` 8.27 | `addressable_replacement` 11.24 | `addressable_replacement` 8.40 | `addressable_replacement` 7.41 |
| 3 | `utility_share` 7.40 | `utility_share` 8.98 | `roe_delta` 6.20 | `utility_share` 7.30 |
| 4 | `roe_delta` 6.58 | `roe_delta` 8.87 | `utility_share` 5.00 | `roe_delta` 6.00 |
| 5 | `supply_energy_growth` 4.14 **V** | `addressable_gridmod` 5.45 | `addressable_gridmod` 4.08 | `supply_energy_growth` 3.93 **V** |
| 6 | `addressable_gridmod` 4.01 | `ee_levelised_cost_kwh` 3.26 | `category_shares` 3.44 **V** | `addressable_gridmod` 3.60 |
| 7 | `category_shares` 2.93 **V** | `supply_energy_growth` 2.96 **V** | `supply_energy_growth` 3.26 **V** | `ee_levelised_cost_kwh` 3.12 |
| 8 | `ee_levelised_cost_kwh` 2.91 | `program_surcharge_growth` 2.44 **V** | `ee_incremental_savings_pct` 2.47 | `program_surcharge_growth` 1.54 **V** |
| 9 | `program_surcharge_growth` 1.91 **V** | `mw_2050_storage` 2.11 **V** | `ee_levelised_cost_kwh` 1.93 | `mw_2050_storage` 1.42 **V** |
| 10 | `ee_incremental_savings_pct` 1.89 **V** | `mw_2050_dr` 1.71 **V** | `program_surcharge_growth` 1.38 **V** | `cost_kw_yr_storage` 1.41 **V** |

**V** = still `_VERIFY`.

## Capital plan and its categories

- **Distribution capex, company:** $1,110M / $1,505M / $1,660M / $1,220M / $1,220M (2026–2030), published by year (FactBook, 17 February 2026, slide 26).
- **Rate base, company, year end:** $6.9B (2025), then $7.7B / $8.8B / $10.1B / $10.8B / $11.7B (slide 27). The model follows this path, with the same non-cash adjustment as for PPL Electric.
- **Check with a flat $1,340M a year:** Central customer savings rise 1% to 2% in every district.
- **About 46% of the investment is recovered through formula mechanisms.** The model does not separate them.

**The plan has no growth category.** It gives $3.4B for infrastructure renewal and $3.3B for grid modernisation. Both options, Central:

| | FirstEnergy's split (renewal 50.7%, grid modernisation 49.3%): saving 2035 / 2050; customer savings / earnings, $B | RG&E proxy (growth 25.8%, replacement 53.0%, grid modernisation 8.3%, other 12.8%) |
|---|---|---|
| Met-Ed | 4.04 / 11.33; 2.27 / 0.97 | 4.04 / 14.25; 2.40 / 1.03 |
| Penelec | 3.61 / 11.00; 2.26 / 0.97 | 3.50 / 11.21; 2.26 / 0.97 |
| Penn Power | 4.23 / 12.19; 0.63 / 0.27 | 4.23 / 15.63; 0.68 / 0.29 |
| West Penn Power | 3.27 / 9.40; 2.49 / 1.07 | 3.00 / 8.71; 2.42 / 1.04 |

**FirstEnergy's split is used** because it is the company's own. New connections sit inside renewal, so growth is above zero by an unpublished amount. The proxy is kept as the high case, and the tornado varies it. To use it, set `bau_plan.category_shares` to its high level.

## Load, efficiency and demand response

- **Growth link:** on for Penn Power only (0.80% a year); the others are below the 0.25% rule.
- **Act 129 Phase V** is BAU: 1,116 GWh over five years, allocated by the plan's own district figures, and 14.9 to 22.8 MW of daily load shifting, allocated by peak (`_VERIFY`).
- **Efficiency above BAU** comes from the state potential study by district. The study gives Met-Ed and Penelec the same program figures, which may be a copying error (`_VERIFY`).

## Transmission

The lines are owned by affiliates regulated by FERC. Their earnings are not in the utility's figures. The line rises in BAU and shared savings alike, and no saving depends on it.

| | Owner and zone | District's share of the zone | Rate base path | Who takes on a shifted cost |
|---|---|---:|---|---|
| Met-Ed | MAIT, METED zone | 0.508 of METED + PENELEC | $2.9B (2025) to $6.4B (2030): filings to 2027, then derived | Mostly Penelec |
| Penelec | MAIT, PENELEC zone | 0.490 of METED + PENELEC | Same path | Mostly Met-Ed |
| Penn Power | ATSI | 0.071 | $4.4B to $7.4B (`_VERIFY`) | Ohio customers |
| West Penn Power | South FirstEnergy companies and KATCo, APS zone | 0.400 | 16% a year (`_VERIFY`): no published path for the zone | Customers in Maryland, West Virginia and Virginia |

- **Cost shift at Central, $B undiscounted, in no savings figure:** Met-Ed 0.65, Penelec 0.66, Penn Power 0.20, West Penn Power 0.26. Met-Ed and Penelec shift costs to each other, so the two must not be added.
- **The transmission line rises steeply.** Met-Ed's goes from $29.86 a month in 2026 to $87.04 in 2035 and $126 in 2050 (nominal, BAU), because MAIT's rate base more than doubles by 2030.
- **Load-driven share is zero** for Met-Ed, Penelec and West Penn Power, whose core peaks are flat or falling, and 0 to 0.3 for Penn Power.

## Large loads

- **Path, company, MW above 2026:** Low none. Central 220 by 2031 (contracted). High 1,570 by 2031 and 2,920 by 2035: the pipeline in the April 2026 presentation, which is larger than the FactBook's (770 and 2,150).
- **275 MW is contracted for 2026.** FirstEnergy does not say whether any of it is energised, or where, so none is assumed to be in the 2025 peak.
- **Allocated by industrial sales (`_VERIFY`)**, because no source names sites by district. PJM's forecast has none in the Penelec zone.
- **The 25, 50 and 75% shares are illustrative.** Savings and earnings are the same in every scenario:

| Transmission line 2030 / 2035, $/month nominal | Met-Ed | Penelec | Penn Power | West Penn Power |
|---|---|---|---|---|
| Today's tariff (Central) | 54.11 / 87.04 | 45.35 / 73.21 | 35.44 / 44.38 | 23.22 / 34.28 |
| Large loads pay their way, 25% of growth (illustrative) | 47.90 / 75.26 | 40.15 / 63.30 | 32.45 / 40.10 | 20.62 / 29.89 |
| Large loads pay their way, 50% (illustrative) | 41.69 / 63.47 | 34.95 / 53.39 | 29.46 / 35.83 | 18.02 / 25.51 |
| Large loads pay their way, 75% (illustrative) | 35.48 / 51.69 | 29.74 / 43.48 | 26.46 / 31.55 | 15.42 / 21.12 |
| Built, but the load doesn't come: 0% arrives | 54.91 / 88.64 | 46.06 / 74.64 | 36.09 / 45.36 | 23.65 / 35.10 |
| Built, but the load doesn't come: 50% arrives | 54.50 / 87.83 | 45.70 / 73.92 | 35.77 / 44.86 | 23.43 / 34.69 |
| No data centres (illustrative) | 42.31 / 64.64 | 35.49 / 54.44 | 30.00 / 36.62 | 18.35 / 26.12 |

## Look-back 2021–2026

**District accounts stop in 2023.** From 2024 the four report to FERC and EIA as one company. The district bridge runs 2021 → 2023, then adds the increase of 1 January 2025; cost changes in 2024 and 2025 are not shown. The company series is separate:

| | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---:|---:|---:|---:|---:|
| Basis | four districts added | four districts added | four districts added | merged company | merged company |
| Residential price, full service, ¢/kWh | 12.27 | 14.16 | 16.72 | 17.37 | 18.77 |
| Residential price, delivery only, ¢/kWh | 6.26 | 6.29 | 6.83 | 7.16 | 7.75 |
| Net distribution plant, $M | 6,651 | 6,749 | 7,024 | 7,316 | 8,233 |
| Administrative and general costs, $M | −57 | 108 | 188 | 121 | 69 |

| Distribution revenue requirement, $M nominal | 2021 | Capital | Cost of capital | Operating | Pension credits | Last Form 1 year | Approved step | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Met-Ed | 429 | +1 | +3 | +42 | +68 | 542 (2023) | +40 | 582 |
| Penelec | 426 | +8 | −5 | +59 | +53 | 541 (2023) | +58 | 599 |
| Penn Power | 128 | +4 | −3 | +23 | +7 | 159 (2023) | +25 | 184 |
| West Penn Power | 418 | +12 | +6 | +48 | +20 | 503 (2023) | +103 | 606 |

| Line-item bill, $/month nominal | Met-Ed: Jan 2021 → Dec 2026 | Penelec: Jan 2021 → Dec 2026 | Penn Power: Jan 2021 → Dec 2026 | West Penn Power: Jan 2021 → Dec 2026 |
|---|---|---|---|---|
| Distribution base | 59.25 → 62.63 | 71.99 → 79.40 | 55.38 → 65.80 | 42.32 → 52.06 |
| Distribution riders | -3.49 → 4.02 | -1.26 → 5.68 | 0.00 → 4.10 | 2.86 → 2.22 |
| Program surcharges | 5.74 → 14.98 | 7.60 → 20.66 | 6.52 → 14.25 | 4.92 → 12.82 |
| Supply, including capacity | 61.74 → 117.67 | 56.68 → 111.77 | 64.36 → 113.39 | 51.98 → 115.70 |
| Transmission | 0.00 → 29.86 | 0.00 → 24.87 | 0.00 → 24.67 | 0.00 → 12.62 |
| Taxes | 0.00 → -0.05 | 0.00 → -0.05 | 0.00 → -0.02 | 0.00 → 0.00 |
| **Total** | 123.24 → 229.12 | 135.01 → 242.33 | 126.26 → 222.19 | 102.08 → 195.42 |

- **Operating costs in 2021 were flattered by pension credits** (account 926 was negative). The bridge takes that account out of operating costs in both years and shows it apart.
- **Transmission was inside supply in 2021**, so read the two lines together.
- **Asked against granted:** $225M of $502M (45%): Met-Ed 27%, Penelec 43%, Penn Power 46%, West Penn Power 61%.

## Utility-specific vs borrowed

**Utility-specific:** bills, settled revenue, load, peak, losses, efficiency potential, capacity zone and price, network service rates.

**Allocated from the company:** rate base, capex, demand response, large loads, total revenue after 2023.

**Borrowed (proxies):** as for [PECO](PECO.md#utility-specific-vs-borrowed), except the category split.
