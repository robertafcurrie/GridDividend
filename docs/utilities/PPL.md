# PPL Electric: data notes

*Key `PPL`; notebook `GridDividend_Pennsylvania.ipynb`; data `utilities/PPL.json` and `utilities/PPL_lookback.json`. As of 27 December 2026.*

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

**Residential bill.** Rate RS with default service at 1,000 kWh/month. The starting total is **$211.34/month**. No published December 2026 total was located. PPL's own +$6.48 and 3.23% imply about $207 in July 2026, at that period's supply price.

| Category | $/month | Main lines |
|---|---:|---|
| Distribution base | 62.82 | Customer charge $15.00; 4.782¢/kWh |
| Distribution riders | 1.90 | Storm rider; DSIC at zero since July 2026 |
| Program surcharges | 12.03 | Core: Act 129 $1.79. Not core: universal service $10.24 |
| Supply, including capacity | 101.33 | The model splits capacity out |
| Transmission | 33.26 | 3.326¢/kWh (`_VERIFY`; see below) |

**The transmission charge rose 29% on 1 December 2026**, from 3.326¢ to 4.295¢ (+$9.69 a month), which takes the tariff total to $221.03. PJM's revenue requirement did not change in between and the small-business charge fell, so part of the change is likely a true-up. That split was not located. The model starts from 3.326¢ and shows 4.295¢ as a sensitivity.

## Results (nominal $)

| | Cautious | Central | Ambitious |
|---|---:|---:|---:|
| Monthly saving 2035 / 2050 | 3.54 / 9.67 | 7.09 / 20.83 | 11.87 / 35.68 |
| Customer savings 2026–50, $B undiscounted (NPV 3%) | 3.04 (1.89) | 6.81 (4.20) | 12.66 (7.79) |
| Shared savings earnings, $B undiscounted | 0.19 | 0.77 | 2.23 |

At the state-policy pace Central is $7.01 / $22.40 a month and $7.59B. Most of the Central saving is efficiency.

**Sensitivities, Central** (apart from the scenarios and the tornado):

| Case | Saving 2035 | Saving 2050 | Customer savings, $B undiscounted (NPV 3%) | Earnings, $B |
|---|---:|---:|---:|---:|
| Central | 7.09 | 20.83 | 6.81 (4.20) | 0.77 |
| No large loads added | 8.33 | 23.74 | 6.81 (4.20) | 0.77 |
| High large loads | 6.90 | 20.40 | 6.81 (4.20) | 0.77 |
| Large loads pay directly | 7.87 | 22.66 | 6.81 (4.20) | 0.77 |
| Transmission charge 4.295¢ | 7.43 | 21.65 | 6.81 (4.20) | 0.77 |
| ROE 7.0% (HB 2224) in both cases | 6.74 | 19.42 | 6.59 (4.07) | 0.67 |
| Capacity price +5% a year | 7.12 | 21.10 | 6.92 (4.27) | 0.81 |

- **ROE:** the 2026 revenue requirement is held at the rate-case level, as for PECO.
- **Capacity price:** held flat in real terms at Central. That is a judgement: the PPL zone has the strongest load growth in Pennsylvania.

## Large loads

- **Path** (MW added since 2026, on top of 300 MW energised): Low 0. Central follows the growth in PPL's filed peak: 1,425 (2027), 3,786, 5,846, 6,981 (2030), 8,200 (2032). High follows signed agreements: 10,000 (2030), 11,100 (2031).
- **Contracted MW is not peak load.** Customers commit to about 80% of the contracted amount.
- **Effect.** The core transmission line in 2030 is $47.07 a month with no large loads, $24.95 at Central and $20.73 at High.
- **System-wide savings and earnings do not move.** The household saving does: efficiency lowers kWh, and each kWh saved is worth less when large loads carry more of the transmission cost.
- **`direct`** stands for PPL's proposed large-load transmission rider (petition of 14 September 2026, Docket P-2026-3065185). It is pending: a decision is expected by June 2027 and an effect in early 2028.
- **Check against PPL's figure.** PPL says the transmission part of a residential bill falls about $25 a month ($300 a year) at the full 11.4 GW ramp. The model gives $26.34 in 2030 with the High path (10.3 GW) and $34.53 in 2035 at 11.4 GW. The model's figure keeps growing because it is measured against a transmission rate base that rises 53% from 2025 to 2030. On today's rates alone, 11.4 GW would cut the line by about 60%: $20 at 3.326¢, or $26 at 4.295¢.
- **Context, not used:** 35.3 GW of advanced-stage requests. PPL submitted 12,764 MW by 2030 to PJM; that figure is the subject of a Consumer Advocate complaint of 2 October 2026.

## Published-plan BAU

- **Distribution capex:** $1,100M / $1,025M / $900M / $875M / $925M for 2026–2030.
- **Load:** 0.05% a year without large loads. Growth capex is not linked to load (`link_growth_to_load` false), because a ratio to near-zero growth is not meaningful.
- **Transmission:** published rate base, $6.2B (2025) to $9.5B (2030). None is counted as avoidable by flexibility, because its load growth comes from large loads.
- **Rate-base check.** The model's 3.5% depreciation does not reproduce PPL's published distribution rate base:

  | $B, year end | 2026 | 2027 | 2028 | 2029 | 2030 |
  |---|---:|---:|---:|---:|---:|
  | Model | 5.83 | 6.65 | 7.32 | 7.94 | 8.58 |
  | Published | 5.7 | 6.4 | 6.8 | 7.2 | 7.7 |
  | Gap | +2% | +4% | +8% | +10% | +11% |

  BAU distribution bills are therefore somewhat high by 2030. The model has no deferred-tax offset to rate base; whether that is the cause was not tested.
- **Zone:** PPL Electric is 0.942 of the PPL zone (`_VERIFY`). The lower share of zonal transmission cost is $0.61B at Central (undiscounted), reported separately as a cost shift.

## Utility-specific vs borrowed

**Utility-specific:** bill, rate case, capital plan, transmission path, load, large loads, efficiency (state potential study), demand response path, capacity zone and price, losses.

**Borrowed (proxies):** as for [PECO](PECO.md#utility-specific-vs-borrowed).

## Main `_VERIFY` gaps, by effect on the 2050 saving

| Input | Range tested | Change in 2050 saving, $/month |
|---|---|---:|
| Supply price growth | low / high | −2.09 / +4.17 |
| Large-load path | low / high | +2.91 / −0.43 |
| Transmission growth after the plan | low / high | −0.45 / +1.53 |
| Distribution revenue (total revenue × share) | ±10% | +1.40 / −1.14 |
| Program surcharge growth | low / high | −0.55 / +0.97 |
| Transmission charge | 4.295¢ | +0.82 |
| Constrained sub-band loading | ±10% | −0.12 / −0.74 |
| Maximum build rate | low / high | +0.61 / −0.73 |
| Storage cost | low / high | −0.67 / +0.34 |
| Planning headroom | low / high | +0.59 / +0.34 |
| Reinforcement lead time | low / high | +0.18 / −0.51 |

Every other `_VERIFY` input moves it by $0.47 or less, including the ROE at ±60 basis points (±$0.28). Network bands and the category split were not varied here.

## Look-back 2021–2026

- **Bill (EIA-861 at 1,000 kWh, $/month):** $135.90 (2021) → $185.99 (2025). Supply is $41.77 of the $50.09 rise.
- **Tariff bill, April 2021 → December 2026:** $130.84 → $211.34. Supply +$54.07, distribution base +$13.39, transmission +$7.35 (+$17.04 with the December charge), program surcharges +$4.20.
- **Ten years without a base case.** Delivery rose only $8.32 to 2025. Meanwhile the transmission revenue requirement went from $659M (January 2022) to $890M (June 2026), and the DSIC from 0.20% to 7.50%.
- **Distribution revenue requirement ($M):** 1,023 (2021) → 1,168 (2025) → 1,443 (2026). Capital +82, operating +41, cost of capital +22, the 2026 case +275.
- **Asked against granted:** $275M of $356M (77%). Residential customers take 70.3% of the increase on 39.9% of sales.
