# PPL Electric: data notes

*Key `PPL`; notebook `GridDividend_Pennsylvania.ipynb`; data `utilities/PPL.json` and `utilities/PPL_lookback.json`. As of 30 December 2026.*

Every input with its value, source and status is in [../ASSUMPTIONS.md](../ASSUMPTIONS.md); the method is in [../METHODOLOGY.md](../METHODOLOGY.md). The rules for all Pennsylvania utilities (ROE proxy, DSIC, Act 129, proposals not in BAU) are in [PECO.md](PECO.md#pennsylvania-context).

## Starting point

**Rate case R-2025-3057164.** Filed 30 September 2025; $356.3M requested at an 11.3% ROE. Settled at **$275M** a year, approved 4 June 2026, effective 1 July 2026. It is PPL Electric's first base-rate increase since January 2016.
- The settlement states no ROE. No new increase for two years.
- It creates a large-load class (LP-6), with $11M a year for low-income support.
- $77.1M of the $275M replaces revenue already collected through riders.
- **Two bill effects, two bases.** PPL gives +$6.48 a month, 3.23%, at 1,000 kWh. Press reports give 4.9%, which is the total bill at 911 kWh; on that usage distribution rises 13.9% and base distribution 26.5%.

| Field | Value | Notes |
|---|---|---|
| Rate base | $4,900M | `_VERIFY`; investor updates |
| ROE | 10.05% | `_VERIFY` proxy |
| Equity ratio | 56% | |
| Annual capex | $965M | Plan average |
| Total revenue | $3,608M | Derived: 2025 Form 1 revenue plus the net 2026 increase. Distribution share 0.355: base revenue $1,281.6M |
| Customers | 1,495,756 | |
| Peak | 7,557 MW | Core system. PPL's forecast adds the first large loads in 2026, so they are not in the 2025 peak |
| Energy | 37,032 GWh | |
| Property tax | 0.045% | Derived, Form 1 |

**Residential bill.** Rate RS with default service at 1,000 kWh/month. The starting total is **$221.03/month**, at the rates in force on 1 December 2026. No published December total was located. PPL's own +$6.48 and 3.23% imply about $207 in July 2026, before generation and transmission charges rose.

| Category | $/month | Main lines |
|---|---:|---|
| Distribution base | 62.82 | Customer charge $15.00; 4.782¢/kWh |
| Distribution riders | 1.90 | Storm rider. DSIC is zero: the tariff sets 0.00% for 1 October to 31 December 2026, because the July base rates took in the plant it recovered |
| Program surcharges | 12.03 | Core: Act 129 $1.79. Not core: universal service $10.24 |
| Supply, including capacity | 101.33 | The model splits capacity out |
| Transmission | 42.95 | 4.295¢/kWh (`_VERIFY` for the forward path; see below) |

**The transmission charge rose 29% on 1 December 2026**, from 3.326¢ to 4.295¢ (+$9.69 a month). The rate itself is read from the tariff (Supplement No. 6, page 23B).
- PPL resets the charge each December with a reconciliation of the past year. The residential amount in the filing of 2 November 2026 was not located, so the model keeps the whole charge (`_VERIFY`) and does not assume that the rise is a one-year true-up.
- **Low case:** the charge returns to 3.326¢ in December 2027 (`projection.transmission_true_up_share` at 1).
- For scale, the November 2023 filing had a residential reconciliation of $0.2M on $106M ([filing](https://www.puc.pa.gov/pcdocs/1803814.pdf)).

## Results (nominal $)

| | Cautious | Central | Ambitious |
|---|---:|---:|---:|
| Monthly saving 2035 / 2050 | 2.25 / 6.66 | 4.60 / 15.01 | 8.19 / 27.05 |
| Customer savings 2026–50, $B undiscounted (NPV 3%) | 2.26 (1.41) | 5.31 (3.26) | 10.42 (6.39) |
| Shared savings earnings, $B undiscounted | 0.97 | 2.27 | 4.47 |

At the state-policy pace Central is $4.58 / $16.67 a month and $5.97B. The growth link is off, so that pace adds no growth capex and its savings may be understated.

**Where the savings come from** (Central, $B undiscounted nominal, 2026–50):

| Source | Gross value | Earnings | To customers |
|---|---:|---:|---:|
| Delivery (deferred and right-sized capex) | 2.76 | 0.83 | 1.93 |
| Capacity | 1.91 | 0.57 | 1.33 |
| Distribution losses | 0.49 | 0.15 | 0.35 |
| Wholesale energy | 0.08 | 0.03 | 0.06 |
| Efficiency energy | 5.03 | 1.51 | 3.52 |
| Program costs | −2.69 | −0.81 | −1.88 |
| **Total** | **7.58** | **2.27** | **5.31** |

- **Efficiency energy is the largest source**, 49% of the gross value. It is in the pool since 30 December 2026, with the program costs that buy it (METHODOLOGY 3.9b). Before, PPL Electric's earnings were $0.77B.
- **Upgrade Delay avoided is 21 MW-years in every scenario** because that is all there is to avoid. Core network demand grows about 4 MW a year, so only about 0.2 MW a year waits in BAU. Even Cautious flexibility removes the wait from 2028. It is a ceiling, not an error.

**Sensitivities, Central** (apart from the scenarios and the tornado):

| Case | Saving 2035 | Saving 2050 | Customer savings, $B undiscounted (NPV 3%) | Earnings, $B |
|---|---:|---:|---:|---:|
| Central | 4.60 | 15.01 | 5.31 (3.26) | 2.27 |
| ROE 7.0% (HB 2224) in both cases | 4.24 | 13.57 | 5.08 (3.13) | 2.18 |
| Capacity price +5% a year | 4.64 | 15.28 | 5.41 (3.32) | 2.32 |
| Settings before 30 December 2026 (METHODOLOGY 3.8b, 3.9b) | 7.47 | 21.77 | 6.81 (4.20) | 0.77 |

- **ROE:** the 2026 revenue requirement is held at the rate-case level, as for PECO.
- **Transmission charge and large loads.** Returning the charge to 3.326¢ from December 2027, or changing the large-load path, moves the bill in both cases by the same amount. The saving does not move.
- **Capacity price:** held flat in real terms at Central. That is a judgement: the PPL zone has the strongest load growth in Pennsylvania.

## Large loads

- **Path** (MW added since 2026, on top of 300 MW energised): Low 0. Central follows the growth in PPL's filed peak: 1,425 (2027), 3,786, 5,846, 6,981 (2030), 8,200 (2032). High follows signed agreements: 10,000 (2030), 11,100 (2031).
- **Contracted MW is not peak load.** Customers commit to about 80% of the contracted amount.
- **Low is not a world without data centres.** It keeps the published transmission plan and adds no load: the plan is built and the load does not come.

**Scenarios** (Central shared savings; nominal $/month, 1,000 kWh). Customer savings, earnings and the monthly saving are the same in all of them. **The 25, 50 and 75% shares are illustrative**:

| Scenario | Transmission line 2030 / 2035 |
|---|---|
| Today's tariff (Central) | 32.21 / 37.42 |
| Large loads pay their way, 25% of growth (illustrative) | 29.84 / 33.90 |
| Large loads pay their way, 50% (illustrative) | 27.47 / 30.38 |
| Large loads pay their way, 75% (illustrative) | 25.09 / 26.86 |
| Built, but the load doesn't come: 0% arrives | 60.78 / 76.29 |
| Built, but the load doesn't come: 50% arrives | 42.11 / 50.21 |
| No data centres (illustrative) | 51.82 / 61.94 |

- **Large loads pay their way** stands for the transmission rider PPL proposed on 14 September 2026 (Docket P-2026-3065185): large loads pay for what they cause and keep being allocated a share of the overall system (paragraph 73). PPL asked for a decision by June 2027. It is pending, not policy. The share they cause is an assumption (`_VERIFY`).
- **Built, but the load doesn't come** is an upper bound. The large-load class has collateral, minimum payments and exit fees that would offset part of it, and the model leaves them out.
- **Data-centre effect on the transmission line (illustrative, 50% share).** Building what they cause adds $8.96 a month in 2030; their share of the whole system takes off $28.57; the net is −$19.61. It happens in BAU and shared savings alike, so it is not a shared saving.
- **Check against PPL's figure.** PPL says the transmission part of a residential bill falls about $25 a month ($300 a year) at the full 11.4 GW ramp. On today's rate alone, 11.4 GW would cut the line by about 60%, or $26. The model gives $34 in 2030 with the High path (10.3 GW) and $45 in 2035 at 11.4 GW, because it is measured against a transmission rate base that rises 53% from 2025 to 2030.
- **Context, not used:** 35.3 GW of advanced-stage requests. PPL submitted 12,764 MW by 2030 to PJM; that figure is the subject of a Consumer Advocate complaint of 2 October 2026.

## Published-plan BAU

- **Distribution capex:** $1,100M / $1,025M / $900M / $875M / $925M for 2026–2030.
- **Load:** 0.05% a year without large loads. That is below the 0.25% rule, so growth capex is not linked to load (`link_growth_to_load` false; METHODOLOGY 3.3a). At the utility-forecast pace the ratio would be 1.0. At the state-policy pace it would be about 14, so the plan is kept as published and state-policy savings may be understated.
- **Transmission:** published rate base, $6.7B / $7.4B / $8.0B / $8.8B / $9.5B (2026–2030, from $6.2B in 2025). The model uses these figures. None is counted as avoidable by flexibility: core peak is about flat, so the growth comes from large loads, and residential flexibility does not avoid transmission built for them.
- **Distribution rate base follows the published path** (year end, $B):

  | | 2026 | 2027 | 2028 | 2029 | 2030 | 2050 |
  |---|---:|---:|---:|---:|---:|---:|
  | Published | 5.7 | 6.4 | 6.8 | 7.2 | 7.7 | – |
  | Model | 5.7 | 6.4 | 6.8 | 7.2 | 7.7 | 18.1 |
  | Without the adjustment | 5.83 | 6.65 | 7.32 | 7.94 | 8.58 | 20.2 |

  The gap is a non-cash adjustment, with depreciation expense unchanged. After 2030 it stays 10% of plant, which assumes that its causes persist. PPL doesn't break the gap down; deferred taxes are a likely part. Customer savings and earnings do not change. The BAU bill in 2050 is $7 a month lower. The monthly saving in 2050 rises by about $0.12, because the fixed customer charge is re-spread too.
- **Act 129 Phase V daily load shifting** is BAU: 9.0 / 13.1 / 19.0 / 14.9 / 9.0 MW for 2026–2030. PPL's 180.6 MW plan also counts 167.6 MW from efficiency, which is BAU too. Shared savings counts only what is above both.
- **Zone:** PPL Electric is 0.942 of the PPL zone (`_VERIFY`). The lower share of zonal transmission cost is $0.61B at Central (undiscounted), reported separately as a cost shift.

## Utility-specific vs borrowed

**Utility-specific:** bill, rate case, capital plan, transmission path, load, large loads, efficiency (state potential study), demand response path, capacity zone and price, losses.

**Borrowed (proxies):** as for [PECO](PECO.md#utility-specific-vs-borrowed).

## Main `_VERIFY` gaps, by effect on the 2050 saving

| Input | Range tested | Change in 2050 saving, $/month |
|---|---|---:|
| Supply price growth | low / high | −1.44 / +2.86 |
| Capex category split | no growth category / Con Edison's split | +0.33 / −1.82 |
| Distribution revenue (total revenue × share) | ±10% | +1.41 / −1.15 |
| Program surcharge growth | low / high | −0.55 / +0.97 |
| Constrained sub-band loading | ±10% | −0.12 / −0.74 |
| Maximum build rate | low / high | +0.61 / −0.73 |
| Storage cost | low / high | −0.67 / +0.34 |
| Network loading bands (mean) | 70% / 90% | −0.67 / +0.10 |
| Planning headroom | low / high | +0.59 / +0.34 |
| Peak demand | ±10% | +0.54 / −0.51 |
| Reinforcement lead time | low / high | +0.18 / −0.51 |

Every other `_VERIFY` input moves it by $0.47 or less, including the ROE at ±60 basis points (±$0.28).

## Look-back 2021–2026

- **Bill (EIA-861 at 1,000 kWh, $/month):** $135.90 (2021) → $185.99 (2025). Supply is $41.77 of the $50.09 rise.
- **Tariff bill, April 2021 → December 2026:** $130.84 → $221.03. Supply +$54.07, transmission +$17.04, distribution base +$13.39, program surcharges +$4.20.
- **Ten years without a base case.** Delivery rose only $8.32 to 2025. Meanwhile the transmission revenue requirement went from $659M (January 2022) to $890M (June 2026), and the DSIC from 0.20% to 7.50%.
- **Distribution revenue requirement ($M):** 1,023 (2021) → 1,168 (2025) → 1,443 (2026). Capital +82, operating +41, cost of capital +22, the 2026 case +275 (+198 new revenue, +77 moved from riders).
- **Asked against granted:** $275M of $356M (77%). Residential customers take 70.3% of the increase on 39.9% of sales.
