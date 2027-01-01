# Changelog

One entry per commit on `main`, newest first, from the commits pushed on 31 October 2026 onward (`629c355..`). Each entry says what changed and its effect on results.

"Earlier model" means v1.0 and the CORRECTED preset (`engine/model.py`, Sections 1–12, `GridDividend_v1.0.ipynb`). "Layered model" means `engine/layers.py` and Section 13. Unless stated, the three pinned v1.0 BASE results (Con Edison, Dominion, Pepco) are unchanged.

---

## 2027-01-01: Pennsylvania summary, and documentation for thirteen utilities (Part G)

**No results change.**

**Added:**
- `exports/Pennsylvania_summary.json` (`state_summary()` in `scripts/export_results.py`; METHODOLOGY 12.10): the seven Pennsylvania utilities added up in dollars, starting bills at each benchmark and at 1,000 kWh, and every base rate case since 2021. Transmission cost shifts are in no total.

| Seven utilities, utility-forecast pace, $B nominal | Cautious | Central | Ambitious |
|---|---:|---:|---:|
| Customer savings 2026–50, undiscounted (NPV 3%) | 8.42 (5.25) | 20.52 (12.60) | 42.05 (25.74) |
| Shared savings earnings, undiscounted | 3.61 | 8.79 | 18.02 |

- `shared/pennsylvania/context.json`: four small utilities and their rate cases, for context only.
- The Pennsylvania notebook runs all seven utilities. Chart 5 (earlier model) now states each utility's own benchmark usage; it gave PECO's 700 kWh for PPL Electric too.

**Documentation:** README, METHODOLOGY, CLAUDE.md and the explorer prompt cover thirteen utilities. The prompt describes the state summary and the districts' look-back.

**Tests:** the suite grows from 889 to 1,416.

## 2027-01-01: FirstEnergy Pennsylvania's four rate districts (Part F)

**Adds four utilities. No existing utility's results change.** Met-Ed (`MetEd`), Penelec (`Penelec`), Penn Power (`PennPower`) and West Penn Power (`WestPenn`); notes in `docs/utilities/FirstEnergy_PA.md`.

| Central, utility-forecast pace, nominal $ | Met-Ed | Penelec | Penn Power | West Penn Power |
|---|---:|---:|---:|---:|
| Starting bill, $/month at 1,000 kWh | 229.12 | 242.33 | 222.19 | 195.42 |
| Monthly saving 2035 / 2050 | 4.04 / 11.33 | 3.61 / 11.00 | 4.23 / 12.19 | 3.27 / 9.40 |
| Customer savings 2026–50, $B undiscounted (NPV 3%) | 2.27 (1.41) | 2.26 (1.40) | 0.63 (0.38) | 2.49 (1.55) |
| Shared savings earnings, $B undiscounted | 0.97 | 0.97 | 0.27 | 1.07 |

- **One company plan, four districts.** Rate base and capex are allocated by each district's filed rate base (`shared/firstenergy_pa/company.json`). `tests/test_firstenergy_pa.py` checks that the districts add back to the company.
- **Capex split:** FirstEnergy's own (renewal 50.7%, grid modernisation 49.3%, no growth line), with RG&E's as the high case. Both results are in the note.
- **Look-back:** district accounts stop in 2023, when the companies merged. `rr_bridge` takes an optional `mid_year`, `step_label` and `end_label`; `company_series_file` adds the merged company's own series. In those exports the bill-trend change is named `change_2021_2023_usd_month`.
- `PJM.json` gains the METED, PENELEC, ATSI and APS zones.
- The exports' "modified since commit" stamp now also covers `shared/`.

## 2027-01-01: Duquesne Light (Part E)

**Adds a utility. No existing utility's results change.** Key `DLC`; data `utilities/Duquesne_PA.json` and `utilities/Duquesne_PA_lookback.json`; notes in `docs/utilities/Duquesne_PA.md`.

| Duquesne Light, utility-forecast pace, nominal $ | Cautious | Central | Ambitious |
|---|---:|---:|---:|
| Monthly saving 2035 / 2050 (600 kWh) | 2.06 / 5.98 | 3.92 / 12.73 | 7.07 / 23.00 |
| Customer savings 2026–50, $B undiscounted (NPV 3%) | 0.94 (0.58) | 1.94 (1.19) | 3.85 (2.37) |
| Shared savings earnings, $B undiscounted | 0.40 | 0.83 | 1.65 |

- Starting bill $162.82 a month at 600 kWh (December 2026).
- Capex is derived from the company's securities filing and covers two years (`_VERIFY`). Its own category split is used, with RG&E's as the high case.
- Core peak falls 0.27% a year, so the growth link is off and no load waits for an upgrade in BAU.
- `shared/capacity_markets/PJM.json` gains the DLCO zone.

**Tests:** checks that assume waiting load now expect none where the core peak falls.

## 2026-12-30: Efficiency energy in the savings pool, and monthly savings that count only avoided transmission

**Two defaults change for every utility, so published results change.** v1.0 and CORRECTED do not. With both settings at their old values (and PECO's new input left out), all eight exports match 4669a54 in every number.

Central, utility-forecast pace, nominal $. Monthly saving is the average residential bill:

| Utility | Monthly saving 2035 / 2050: before | After change 1 | After both | Customer savings / earnings, $B undiscounted: before | After both |
|---|---:|---:|---:|---:|---:|
| Con Edison | 14.64 / 112.09 | 14.64 / 112.09 | 13.94 / 110.72 | 39.73 / 13.82 | 37.48 / 16.06 |
| RG&E | 11.65 / 48.96 | 11.65 / 48.96 | 10.72 / 47.04 | 4.78 / 1.65 | 4.50 / 1.93 |
| Dominion VA | 5.63 / 16.05 | 4.24 / 13.49 | 3.44 / 11.97 | 18.90 / 3.95 | 15.99 / 6.85 |
| Pepco MD | 9.96 / 23.58 | 7.42 / 18.57 | 4.45 / 12.70 | 4.19 / 0.36 | 3.18 / 1.36 |
| Eversource CT | 6.90 / 19.66 | 4.92 / 16.13 | 3.81 / 14.15 | 4.77 / 0.68 | 3.82 / 1.64 |
| United Illuminating | 4.10 / 7.80 | 2.24 / 5.12 | 1.25 / 3.41 | 0.67 / 0.00 | 0.47 / 0.20 |
| PECO | 5.40 / 20.48 | 4.78 / 18.66 | 4.34 / 17.72 | 6.38 / 1.65 | 5.62 / 2.41 |
| PPL Electric | 7.47 / 21.77 | 5.93 / 18.13 | 4.60 / 15.01 | 6.81 / 0.77 | 5.31 / 2.27 |

Change 1 does not move customer savings or earnings.

**Change 1: `transmission_usage_recovery` is `respread` by default** (METHODOLOGY 3.8b). Most transmission cost is fixed. When usage falls, it is now recovered over the smaller sales, so the monthly saving counts only transmission that is really avoided. New York does not move, because its transmission is inside delivery rates.

**Change 2: efficiency energy is in the savings pool** (`ee_energy_in_pool`, default true; METHODOLOGY 3.9b). The cost of efficiency above BAU was already in the pool and the energy it saves was not. Both are now, so the utility earns a share of the net saving. What the utility gains, customers give up: total value does not change. Efficiency quantities do not change either.
- United Illuminating now has an earnings opportunity at Central ($0.20B, from nil).
- At Cautious, UI's residential bill is about 1 cent a month above BAU in 2041–2043.
- The parked customer dividend advance no longer clears by 2050 at Cautious for Pepco ($156M left) and UI ($34M) at its default settings, because the cap on the residential bill binds.

**Added:**
- "Efficiency at scale" what-ifs (`efficiency_at_scale()`): 1, 1.5 and 2 times Central's efficiency above BAU, at today's cost and 1.5 times it, capped at the documented potential. The cap binds at 1× for Dominion, 1.44× for RG&E and 1.48× for PPL Electric. No maximum is documented for Pepco.
- `efficiency_income()`: the utility's return on capitalised efficiency and its share of the saving, separately, at `ee_capitalised` 0, 0.5 and 1.
- Exports: `efficiency_at_scale`, `efficiency_income` and the two settings in the metadata.

**PECO transmission:** capex after 2029 follows a range ($200M / $640M / $925M a year, 2029 $; `_VERIFY`) instead of a growth rate. The line in 2035 goes from $37.20 to $33.17 a month, and in 2050 from $54.09 to $65.72 (nominal). PECO's savings and earnings do not depend on it. The 2025–2029 series is confirmed as Exelon's labelled figures; no FERC or PJM filing confirms 2027–2029, so the line is marked as resting on an unconfirmed plan.

**Large loads:** the 25, 50 and 75% shares of transmission growth are labelled illustrative everywhere. No net effect on PECO's bill is stated. The monthly saving is now the same in every large-load scenario.

**Corrected:** Pepco's data note gave transmission-range figures from an earlier version.

**Tests:** the pinned and fixture tests select the old settings explicitly. The suite grows from 848 to 889.

## 2026-12-27: PECO and PPL Electric review fixes (31ae844; exports regenerated in the next commit)

**Effect on results:** none for the six existing utilities. PECO's headline results do not move. PPL Electric's monthly saving rises; its system-wide savings and earnings do not move.

| PPL Electric, Central, nominal $ | Before | After |
|---|---:|---:|
| Starting bill 2026, $/month | 211.34 | 221.03 |
| Monthly saving 2035 | 7.09 | 7.47 |
| Monthly saving 2050 | 20.83 | 21.77 |
| BAU bill 2050, $/month | 419 | 424 |
| Customer savings 2026–50, $B undiscounted (NPV 3%) | 6.81 (4.20) | 6.81 (4.20) |
| Shared savings earnings, $B undiscounted | 0.77 | 0.77 |

**PPL Electric:**
- Transmission starts at the charge in force since 1 December 2026 (4.295¢/kWh). The residential true-up in PPL's November filing was not located, so none of the rise is removed; 3.326¢ is the low case.
- Distribution rate base follows PPL's published path to 2030 ($7.7B; it was $8.58B).
- Look-back: the $275.0M step is shown as $197.9M new revenue and $77.1M moved from riders.

**Both:**
- Named large-load scenarios in the exports (`large_load_scenarios`) and the notebook. The low path is now described as a plan built for load that doesn't come.
- The tornado varies the network loading bands and the capex category split.
- Notes: savings by source, Act 129 load shifting in BAU, rate-base checks, and PECO with core load falling 0.5% a year.

**Sources:** PECO's requested 10.95% ROE now cites Note 2 of Exelon's Q1 2024 Form 10-Q. PECO's December 2021 Price to Compare comes from a secondary site and is now `_VERIFY`.

**Tests:** the suite grows from 811 to 848; all pass.

## 2026-12-27: Transmission usage recovery, published rate base and cost-causation options (0206f6e)

**Effect on results:** none. Every new option is off, or equal to today's behaviour, by default. The six existing exports, regenerated and compared field by field with e549e34, differ only in the metadata stamps.

**Added to the layered model:**
- `transmission_usage_recovery` (`none`, the default, or `respread`; METHODOLOGY 3.8b). Efficiency lowers the average household's transmission line although no transmission cost is avoided. `respread` recovers that cost over the reduced sales. At Central it lowers the 2050 monthly saving by $5.01 for Pepco, $3.53 for Eversource CT, $2.68 for United Illuminating and $2.56 for Dominion (nominal). System-wide savings and earnings do not move.
- `rate_base_reconciliation`: BAU distribution rate base can follow a published path through a non-cash adjustment (3.3a). Savings do not change.
- `projection.transmission_true_up_share`, for a transmission line with a `revert` rate.
- `savings_by_source()`: which savings are in the pool and what each earns. `usage_recovery_effect()`: the size of the leak above, and of the same leak in non-core surcharges.
- Look-back: an approved 2026 step can be split into parts.

**Changed: large loads.** `direct` is removed. It left large loads out of the shared peak, so it could charge households more than `shared`. `cost_causation` replaces it: large loads pay for the transmission they cause and still take their peak-load share of the rest. `shared` stays the default. New inputs `added_load_arrival_share` and `tx_growth_removed_share`, and `large_load_scenarios()`.

**Convention:** the growth link is off when a plan's core load growth is below 0.25% a year, or negative. No utility's setting changes.

## 2026-12-27: Pennsylvania added: PECO and PPL Electric (764c358)

**Effect on results:** none for the six existing utilities. Their exports, regenerated and compared field by field with e549e34, differ only in the metadata stamps. The suite grows from 622 to 811 tests; all pass.

**New results** (Central, Cautious–Ambitious in brackets; nominal $):

| | PECO (700 kWh/month) | PPL Electric (1,000 kWh/month) |
|---|---|---|
| Customer savings 2026–50, $B undiscounted | 6.4 (1.5–14.3) | 6.8 (3.0–12.7) |
| Customer savings, $B NPV 3% | 3.9 (0.9–8.7) | 4.2 (1.9–7.8) |
| Monthly saving 2035 | 5.47 (1.55–11.01) | 7.09 (3.54–11.87) |
| Monthly saving 2050 | 20.16 (5.47–40.61) | 20.83 (9.67–35.68) |
| Shared savings earnings, $B undiscounted | 1.65 (0.63–3.96) | 0.77 (0.19–2.23) |

**Added:**
- `utilities/PECO.json`, `PPL.json` and their look-back files; PECO and PPL zones in `shared/capacity_markets/PJM.json`.
- `notebooks/GridDividend_Pennsylvania.ipynb`. Its utility list is one dictionary in Section 0, so another Pennsylvania utility needs a JSON file and one line.
- Data notes `docs/utilities/PECO.md` and `PPL.md`, with sensitivities (7.0% ROE, PECO capex −20%, capacity +5% a year, PPL large-load cases and the December transmission charge) and the `_VERIFY` inputs ranked by effect.
- Both utilities use the `large_load` block. System-wide savings, the pool and earnings are the same at every large-load level (tested).

**Points to know:**
- The 10.05% ROE is a proxy. Neither settlement states a return.
- PECO's capital plan predates the withdrawal of its 2026 rate case, so its BAU may be too high.
- PPL's modelled rate base runs 11% above its published path by 2030.
- PPL's transmission line starts at 3.326¢/kWh; it has been 4.295¢ since 1 December 2026.

**Tests:** the transmission tests now count large loads that share the cost as other customers in the zone; look-back proceedings may be `withdrawn`, which keeps them out of the totals. No engine calculation changed.

## 2026-12-27: Large-load block in the layered model (a35252c)

**Effect on results:** none for the six utilities. The block is optional and none of them uses it. All six exports, regenerated and compared field by field with e549e34, differ only in the metadata stamps. The 603 existing tests pass, with 19 new ones (622).

**Why.** Data-centre load in the core path (`dc_growth`) acts as ordinary customers. At the scale now seen in Pennsylvania it produces artefacts. Pepco MD, Central, nominal $, with data centres equal to 100% of the 2026 peak added by 2030:

| Case | Distribution capex 2030, $M | Customer savings 2026–50, $B undiscounted (NPV 3%) |
|---|---:|---:|
| As published | 259 | 4.187 (2.598) |
| Before: core path, utility-forecast pace | 1,956 | 8.804 (5.482) |
| Before: same, `dc_distribution_share` = 0 | 1,906 | 6.622 (4.187) |
| Before: core path, state-policy pace | 5,457 | 22.854 (13.464) |
| After: block at 0% / 100% / 200% of peak, `direct`, capex share 0 | 259 | 4.180 (2.595) in all three |
| After: block at 100%, `shared` | 259 | 4.180 (2.595) |
| After: block at 100%, 25% distribution-connected | 261 | 3.995 (2.490) |

4.180 against 4.187: the block needs `dc_load_mw_start` 0, which takes out Pepco's 25 MW data-centre segment.

**Engine** (`engine/layers.py`, additive): `forward_assumptions['large_load']` with `mw_start`, `path_mw_added`, `load_factor`, `distribution_connected_share`, `transmission_cost_treatment` (`shared` / `direct`) and `tx_large_load_capex_share` (METHODOLOGY 3.2a). Core sales and peak exclude large load, and so does everything built on them. Channels closed beyond those first listed: the flexible-connection MW and energy created by data-centre growth, core sales lost to large load waiting for an upgrade, the capacity peak net of waiting load, and the flexible MW ramp measured against peak. New columns `large_load_mw`, `large_load_gwh`, `large_load_distribution_mw`, only where the block is set.

**Also:** register and export support for the block, METHODOLOGY 3.2a, glossary entries, `tests/test_large_load.py`.

## 2026-11-06: README brought up to date

**Effect on results:** none. No model code, JSON or export changed. Every figure changed or added in the README was read from a run of the current engine, or from the current exports where they carry it.

**Corrected in the README.** The table states utility-forecast load, but its Upgrade Delay row did not follow that basis: Dominion's and Pepco's old figures equal the current state-policy run, and Con Edison's and RG&E's match neither current pace.

| Figure, Central (Cautious–Ambitious) | Con Edison | Dominion | Pepco | RG&E |
|---|---|---|---|---|
| Upgrade Delay avoided, MW-years, was | 178 (31–215) | 482 (32–637) | 36 (11–49) | 24 (1–26) |
| Now | 119 (22–125) | 408 (36–496) | 29 (15–30) | 0.5 (0.3–0.5) |
| MW affected in BAU, was → now | 141 → 57 | 373 → 221 | 23 → 9 | 17 → 0.4 |

The row's label changes from "MW waiting" to "MW affected", which is what it reports. Average delay at Central, BAU → shared savings, in years: Con Edison 1.59 → 0.32 becomes 2.25 → 0.17; Dominion 1.75 → 0.45 becomes 2.28 → 0.43. The ROE lever on Con Edison's 2050 saving moves from ±$8.28 to ±$8.88/month (nominal). UI's Central pool is positive "from 2048" (was "by 2050").

**Added:**
- Connecticut in the model-vs-plan, state-policy, rate-case context, allocation and driver comparisons, plus its delivery-bill share and flexible MW rows and its caveats.
- ISO-NE alongside PJM where the cost shift is described.
- Layer numbers now match METHODOLOGY (objective 8a, mechanism 9, ROE 10).
- `jupyter` in the install line, and the notebook timeout in the headless command.

The stale "three mechanisms" and $12,907 wording had already left the README in cf28849 (31 October 2026).

## 2026-11-02: Regenerate exports: Connecticut review fixes (this commit)

**Effect on results:** as in the review-fixes entry. The Connecticut exports carry the new results and the `bill_bridge_line_items` look-back block. Con Edison, RG&E, Dominion and Pepco change only in `source_commit` (now f152f20), and are identical to 582d744 apart from the stamps. 603 tests pass.

## 2026-11-02: Connecticut review fixes

**Effect on results:** Connecticut only. The Con Edison, RG&E, Dominion and Pepco exports are identical to 582d744 apart from the metadata stamps (checked line by line). Every new engine input is off by default or absent for those utilities.

**Engine** (`engine/layers.py`, additive):
- **`bau_path_<type>`** (programs, optional): a BAU flexible-MW path `{year: MW}` for a programme already in BAU policy. Shared-savings MW never fall below it; only MW above it are costed; the ramp limit applies to growth above it.
- **`projection.public_benefits_revert_share`**: how far a `revert` line moves toward its reverted rate (default 1.0). It is a range, so it is in the tornado.
- **`transmission.allocation_peak_factor`**: scales the cost-shift line (a) only (default 1.0, so PJM is unchanged).

**Look-back** (`engine/lookback.py`, only where the data block exists):
- `programme_normalisation`: account 908 programme O&M (C&LM through the CAM, hardship through the SBC) is normalised out of operating. It gets its own grouped line, `programme_outside_base_rates`.
- `line_item_bridge()` and the export block `bill_bridge_line_items`: the January 2022 OCC line-item bill against 2026, by category.

**Data and results.** Central customer savings, undiscounted nominal $B (NPV 3% in brackets), measured step by step from aceb582:

| Step | CL&P | UI |
|---|---|---|
| Before (aceb582) | 4.65 (2.84) | 0.60 (0.37) |
| CL&P rate case figures `sourced` (Eversource Q2 2026 earnings report); the notice of intent's ~$503M kept as a separate, labelled pre-filing entry | no change | – |
| UI rate base $1,321.2M from the Docket 24-10-04 proposed final decision (was the Form 1 $1,430M); 50/50 capital structure from that decision | – | 0.60 (0.37), no change |
| Energy Storage Solutions moved into BAU (580 MW × customer share by 2030); shared-savings storage incremental to it, costed at $360 / $308 / $233 per kW-year from the ESS incentives (was $150) | 4.77 (2.94) | 0.67 (0.42); UI Central pool −$117.6M → −$42.4M cumulative |
| Public-benefits revert as a range: low 0 / central = bonded amount only (1.43¢/kWh: CL&P 0.262, UI 0.192 of the full move) / high 1 | no change in customer savings; bills lower (CL&P 2035 BAU $286.76 → $255.16) and the monthly saving smaller (less usage saving on the surcharges) | same |
| 12CP factor 0.25 / 0.5 / 1.0 on the RNS cost shift | reported line only: $2.42B → $0.75B | $0.91B → $0.29B |
| CL&P transmission path on the RNS forecast, as for UI | no change in customer savings; TAC line 2030 $40.58 → $42.33, 2050 $67.48 → $72.80/month | – |
| Efficiency cost Central $0.056 made `_VERIFY`, with the comparison and the EEB benefit-cost ratios | no change | no change |
| **After** | **4.77 (2.94)** | **0.67 (0.42)** |

Monthly saving, Central, 2035 / 2050: CL&P $7.96 / $22.92 → $6.90 / $19.66; UI $5.65 / $10.46 → $4.10 / $7.80. The fall comes mostly from the smaller public-benefits revert, which leaves less surcharge for efficiency to save on.

Shared savings earnings, Central: CL&P $0.63B → $0.68B; UI 0 → 0 (Ambitious $0.19B → $0.15B).

**Look-back:**
- January 2022 line items for both utilities (OCC). Bill bridge by category to 2026, at 700 kWh:
  - CL&P: transmission +$12.49, ESI +$10.14, CTA +$4.28, supply +$0.65, base distribution unchanged.
  - UI: distribution +$18.32, transmission +$11.18, supply +$8.94.
- C&LM / SBC programme O&M normalised out of operating:
  - CL&P: base-rate operating +$82M, programme +$91M (was operating +$173M);
  - UI: operating +$122M, programme +$3M.
- Docket 26-05-10 figures `sourced`; the notice of intent kept as a labelled pre-filing entry.

**MW connected sooner.** CL&P now orders Cautious 0.1, Central 1.6, Ambitious 2.1 MW. The earlier 4.1 > 2.1 was not a bug: the peak-year measure excludes load cleared by efficiency, and Ambitious clears more of it that way. Upgrade Delay MW-years avoided (7 / 46 / 61) is the ordered measure (data notes).

**Tests:** 603 (new: BAU storage path, 12CP factor; revert test extended to the share).
- The ramp check applies to growth above a BAU path.
- The transmission identity includes the 12CP factor.
- The grouped-bridge check accepts the programme group where present.

**Docs:**
- METHODOLOGY 3.1 (revert share), 3.4 (BAU path, ESS cost), 3.8a (12CP factor, RNS paths, Connecticut rows), 12.4–12.7 (line items, normalisation, rate case rows);
- data notes (the before/after pool table for UI);
- README Connecticut table;
- CLAUDE.md;
- explorer prompt (`bill_bridge_line_items`, `programme_outside_base_rates`).

## 2026-11-02: Regenerate exports: Connecticut added (this commit)

**Effect on results:** none for the existing exports. Con Edison, RG&E, Dominion and Pepco differ from the previous files only in `source_commit` (now aceb582). `exports/EversourceCT.json` and `exports/UI_CT.json` are new. 599 tests pass.

## 2026-11-02: Connecticut: Eversource (CL&P) and United Illuminating (this commit)

**Effect on results:** none for the four existing utilities. Their exports regenerate identical apart from the metadata stamps (`source_commit`, `source_modified_since_commit`), checked field by field against 582d744. Two new utilities are added. v1.0, CORRECTED, the three pins and every layer fixture are unchanged.

**Added.**
- **Forward models:** `utilities/Eversource_CT.json` (key `EversourceCT`) and `utilities/UI_CT.json` (`UI_CT`). Each has:
  - earlier-model fields;
  - `starting_bill` at 700 kWh (OCC benchmark; rates of 1 May and 1 July 2026);
  - `forward_assumptions` with every value's source, as-of date and status.
- **Rate bases:** derived from FERC Form 1 2025 via PUDL (distribution functional basis): CL&P $6,174M, UI $1,430M. The rate-case schedules were not reached (`_VERIFY`).
- **Look-backs:** `utilities/Eversource_CT_lookback.json` and `UI_CT_lookback.json`:
  - EIA-861 2021-2025 bill trend;
  - Form 1 2021 → 2025 revenue-requirement bridge, with the 2026 step (CL&P 0, no base-rate change; UI +$68.0M, Docket 24-10-04 after reconsideration);
  - ISO-NE capacity prices, Standard Service and public-benefits series;
  - asked against granted:
    - CL&P: Docket 17-10-46 first rate year $255.8M → $97.1M, 38%. The 2021 settlement, storm costs (25-12-13) and pending 26-05-10 are listed, not totalled.
    - UI: 22-08-08 and 24-10-04, $196.5M → $90.9M, 46%.
  - class allocation.
- **Notebook:** `notebooks/GridDividend_Connecticut.ipynb`, a copy of the Maryland notebook with Section 12 dropped, the Connecticut setup and prose, and Section 9 comparing the two utilities. Executed headlessly; HTML reports written to `reports/`.
- **Data notes:** `docs/utilities/Eversource_CT.md` and `UI_CT.md`.
- **Registered in:**
  - `scripts/check_starting_bill.py`, `build_assumptions_register.py` and `export_results.py`;
  - `engine/lookback.py` (`LOOKBACK_FILES`);
  - the test utility lists;
  - README, CLAUDE.md and `docs/EXPLORER_PROMPT.md` (ISO-NE capacity prices, the Connecticut supply-side series).
- **Export note:** `metadata.transmission_note` gains an ISO-NE sentence in the Connecticut exports only (`TX_NOTE_MARKET`).

**Tests** (597 → 599 with the revert test; the earlier count of 421 grows with the six-utility parametrisation):
- The fixture tests pin outputs at earlier commits, so they run for the four utilities that existed then (`PINNED_UTILS`).
- Three checks that need a positive pool also accept a pool that is never positive, where there is nothing to attribute or recover: deferral earns a positive share; the advance pays a credit when sized on the pool. That is UI in Cautious and Central. They stay strict for the four pinned utilities.
- The ISO-NE utilities join the Cautious transmission-realisation check (0, as for PJM).

**Results** (layered model, utility-forecast pace; Cautious–Ambitious in brackets; $ nominal, average residential bill):

| | Eversource CT | United Illuminating |
|---|---|---|
| Starting bill, $/month (700 kWh) | 174.44 | 183.88 |
| Customer savings 2026–2050, $B undiscounted | 4.65 (1.86–10.38) | 0.60 (0.14–1.87) |
| Customer savings, $B NPV 3% (2026 $) | 2.84 (1.16–6.37) | 0.37 (0.10–1.16) |
| Monthly saving 2035 / 2050 | 7.96 / 22.92 | 5.65 / 10.46 |
| Shared savings earnings, $B undiscounted (NPV 3%) | 0.63 (0.35) | 0.00 (0.00); Ambitious 0.19 (0.11) |
| MW connected sooner (peak year) | 4.1 | 1.1 |
| (a) lower share of regional transmission costs, $B, reported separately | 2.42 | 0.91 |

At the state-policy pace, Central customer savings are $4.93B (CL&P) and $0.71B (UI).

**Choices to review:**
- **Efficiency cost.** EIA-861 reports Connecticut's cost per lifetime electric kWh at $0.109 (CL&P) and $0.128 (UI). That portfolio includes heat-pump and weatherization measures with other-fuel benefits, so it is used as the Cautious level. Central is $0.056 (twice the LBNL national figure).
- **UI's transmission path.** It is scaled to the ISO-NE RNS forecast, because UI customers pay the pooled rate. With UI's own additions the line would grow about 13% a year.
- **Placeholders.** Central demand-response and storage paths are the C&LM Plan and Energy Storage Solutions targets × customer share. Network, upgrade-delay, accreditation, coincidence and wholesale inputs are proxies (`_VERIFY`).

**Docs.**
- **METHODOLOGY:**
  - 3.1: Connecticut carve-out and the `revert` lines;
  - 3.6a: ISO-NE obligation factor, accreditation, prices and lag; the FCM double-count guard;
  - 3.8a: RNS as the zone; CL&P and UI investment bases; load-driven share; Connecticut rows in the results tables;
  - 10.1: winter peaking as a limitation and candidate;
  - 12: Connecticut bridge, supply side, asked against granted and class allocation rows;
  - 8: the validation notes above.
- **README:** a Connecticut results table and note. The `_VERIFY` shares now match `docs/ASSUMPTIONS.md` (Dominion 45%, Pepco 51%; the README had 46% / 52%).

## 2026-11-02: Engine: temporary starting-bill rates; ISO-NE market file (this commit)

**Effect on results:** none. No existing utility uses the new field. Their outputs and exports are unchanged, and every test passes.

- **`revert` on a starting-bill line** (`engine/layers.py`: `starting_lines()`, `_reverted()`): an optional `{from_year, rate, first_year_share, source, status}`.
  - From `from_year` a program surcharge line returns to `rate` (2026 $, same unit), with `first_year_share` of that year at the new rate, then grows at `program_surcharge_growth`.
  - It is for temporary rates such as Connecticut's public-benefits credit (May 2026 to at least April 2027), which would otherwise be projected for 25 years.
  - Lines without it are handled exactly as before.
- **`shared/capacity_markets/ISONE.json`** (zone CT):
  - FCA 12-18 Rest-of-Pool prices (FCA 12 and 13 `_VERIFY`);
  - 2026 anchor FCA 17, $2.59/kW-month = $0.03108M/MW-yr;
  - growth at inflation;
  - FCA 18 ICR values (ICR 31,591 MW, HQICC 1,041 MW, reference peak 27,440 MW, Net CONE $9.078/kW-month);
  - Capacity Auction Reforms notes.
- **METHODOLOGY 3.1:** the `revert` field.

## 2026-11-02: Housekeeping: stale references fixed (this commit)

**Effect on results:** none. Docs only; the exports are regenerated so they record this commit.

**Checked.**
- **Repository:** the working tree was clean, and `main` was level with `origin/main`.
- **README:** the results tables match a fresh run under the current defaults (split transmission, avoided-obligation capacity, by-sales allocation). All 12 result rows were regenerated and compared.
- **METHODOLOGY tables:** 3.6a, 3.8a and 3.10b were regenerated earlier today.
- **Notebooks:** all three state notebooks were last run on the current code.

**Fixed (stale against the current defaults).**
- **METHODOLOGY 3.3a:** Pepco's transmission-plan range now gives the current 2050 BAU bills and savings: $443 / $432 / $412, with savings of $24.55 / $23.58 / $21.74. The old values ($419, $23.05, etc.) were from an earlier version of the model.
- **METHODOLOGY 3.6a:**
  - The capacity deltas are restated for the current default (Con Edison Central $37.2B → $39.7B).
  - The price-suppression total is now $42.42B (was $43.08B).
- **METHODOLOGY 3.10:** the earnings-attributable example uses the current run (Con Edison Central total $13.82B; the old $2.26B was from the model-derived BAU).
- **METHODOLOGY header:** lists split transmission and by-sales allocation among the current defaults.
- **METHODOLOGY section 8 test list:**
  - The transmission split tests and the New York reallocation export test are added.
  - The value-layer test row notes that Pepco's transmission contribution can be 0.
  - The 1b09e20 and 212efce rows note that they run the single transmission formulation.
- **CLAUDE.md:** the transmission bullet no longer opens with the single formula as if it were the layer.
- **Utility data notes** (`docs/utilities/*.md`): avoided transmission is described by the split formulation (load-driven share, realisation, zonal share), with the single formulation's rate as the option.

**The parked dividend advance outside its own section** (METHODOLOGY 3.10a, which now opens with a status line). It is labelled a parked option, off by default and not in the headline results, in:
- the README layer list;
- METHODOLOGY 3.10b (the allocation formula and the bill-cap note);
- METHODOLOGY's short glossary;
- `docs/GLOSSARY.md`;
- CLAUDE.md.

The exports keep its blocks for reference, and the explorer guide says to ignore them. The validation test list still names its tests, which run.

## 2026-11-02: Explorer guide (this commit)

**Effect on results:** none. Docs only.

- **`docs/EXPLORER_PROMPT.md` (new):** a prompt for an AI coding assistant to build an interactive explorer from `exports/<utility>.json`, with the views, plain names and rules for honesty. It is linked from the README's Documentation list.
- **Checked against the current exports:** every field name and option.
- **Corrections to the draft:**
  - **Metadata notes:** `objective_sweep_run_note`, `fast_start_note`, `transmission_note` and `lookback_note` are added to the notes list.
  - **Exact field names:** the metadata, yearly, headline, sweep, tornado and look-back fields are given as exported, including the separately reported `lower_share_of_zonal_transmission_costs_*` and `cost_shifted_to_other_zone_customers_*`.
  - **Combinations:** the objective sweep exists only at planned timing and by sales, and the households' share only at planned timing and with no objective. The draft allowed objective and households' share together, which is not exported.
  - **Advance blocks:** named (`advance`, `advance_fast_start`, `advance_stress`, `advance_fast_start_stress`, `advance_note`).
  - **Riders:** in Dominion's file only.
  - **Plain names:** a plain name added for `system_needs`, which appears in the waterfall.

## 2026-11-02: Customer allocation counts New York deferred transmission as network saving (this commit)

**Changed.** In `customer_allocation`, the network saving that a non-default option reallocates now includes New York's transmission upgrades deferred (Con Edison, RG&E). That transmission is in the utility's rate base and recovered in its delivery rates, alongside distribution. PJM's transmission upgrades deferred (Dominion, Pepco) are recovered through the separate transmission lines, so they stay with the load-following savings, split by sales.
- **Engine:** the reallocated pool (`allocation_pool_m`) and the residential allocation adjustment line add New York's `transmission_build_avoided_m`.
- **Exports:** `value_flows` splits the transmission source into `transmission_network` (reallocated with the network saving: New York) and `transmission_load_following` (by sales: PJM). `LOAD_FOLLOWING` uses the latter, so the class value flows in `allocation_sweep` still sum to each class's total.
- **Docs:** METHODOLOGY 3.10b (the rule, the formula, the regenerated Central table, the figures), the glossary's customer allocation entry (the households' share), the README and CLAUDE.md.

**Effect on results.**
- **Unchanged:** the default (`by_sales`), every headline, totals under every option, the pool and earnings, and Dominion and Pepco under every option.
- **New York per-customer and custom options:** more is reallocated, so residential savings and residential bill savings rise and non-residential savings fall by the same amount.

*Per-customer residential savings, New York; before → after:*

| Utility | Pace | Scenario | Per-customer residential $B undiscounted (NPV 3%): before → after | Residential 2050 bill saving $/month: before → after | By-sales residential $B (unchanged) |
|---|---|---|---|---|---|
| Con Edison | utility forecast | Cautious | 6.96 (4.12) → 7.53 (4.44) | 39.48 → 42.03 | 2.86 |
| Con Edison | utility forecast | Central | 20.84 (12.20) → 27.00 (15.67) | 152.70 → 180.43 | 10.34 |
| Con Edison | utility forecast | Ambitious | 28.74 (16.93) → 39.17 (22.83) | 207.66 → 252.50 | 16.37 |
| Con Edison | state policy | Cautious | 8.87 (5.21) → 9.33 (5.47) | 46.24 → 48.09 | 3.44 |
| Con Edison | state policy | Central | 29.39 (17.13) → 34.42 (19.95) | 181.72 → 202.08 | 12.72 |
| Con Edison | state policy | Ambitious | 48.72 (28.36) → 57.87 (33.52) | 302.20 → 337.75 | 22.35 |
| RG&E | utility forecast | Cautious | 1.23 (0.75) → 1.26 (0.77) | 28.36 → 30.41 | 0.66 |
| RG&E | utility forecast | Central | 3.15 (1.92) → 3.45 (2.08) | 75.13 → 84.59 | 1.98 |
| RG&E | utility forecast | Ambitious | 4.68 (2.86) → 5.07 (3.08) | 105.39 → 117.50 | 3.05 |
| RG&E | state policy | Cautious | 1.65 (0.99) → 1.65 (0.99) | 31.38 → 31.42 | 0.86 |
| RG&E | state policy | Central | 4.94 (2.92) → 5.12 (3.01) | 108.90 → 113.66 | 2.79 |
| RG&E | state policy | Ambitious | 7.26 (4.32) → 7.52 (4.46) | 151.59 → 158.38 | 4.27 |

Custom 0.5, Central: Con Edison $14.68B → $17.23B, RG&E $2.19B → $2.24B.

**Tests** (4 new, 421 in total). New York's transmission upgrades deferred are in the reallocated pool and PJM's are not. The engine's pool equals the export's network saving under every option, and the class split still sums. The existing tests are kept: by_sales unchanged, totals equal under every option, per_customer residential at least by_sales.

**Notebooks.** The New York notebook was re-run without errors (Section 13, 3d).

## 2026-11-02: Split transmission is the default; realisation by planner; allocation effect outside the pool and headline (this commit)

**Changed.**
- **Default:** `transmission.formulation` is now `'split'` in every utility and scenario, with the avoided build on (METHODOLOGY 3.8a). `'single'`, the earlier default, remains an option.
- **Realisation by planner** (`avoided_build_share`):
  - New York local transmission (Con Edison, RG&E), which the utility plans in its own local transmission plan and rate case: the same realisation as the distribution growth-capex addressable share, Cautious 0.5 / Central 0.8 / Ambitious 1.0 (`setting`).
  - PJM regional transmission (Dominion, Pepco): unchanged at 0 / 0.5 / 1.0 (`_VERIFY`).
  - The planning lag stays a setting: 7 years, range 5–10.
- **Allocation effect outside the pool and the headline:**
  - (a), "lower share of zonal transmission costs", is a cost shift to other customers in the PJM zone. It is never in the shared-savings pool, so the utility earns nothing on it, and it is not in the bills or headline customer savings.
  - It is reported as its own line, with the cost shifted to other zone customers alongside:
    - `system_summary()`: "Lower share of zonal transmission costs" and "Cost shifted to other zone customers";
    - exports: yearly `lower_share_of_zonal_transmission_costs_m` and `cost_shifted_to_other_zone_customers_m`, and the `_b` totals in each headline, plus a metadata `transmission_note`;
    - `transmission_formulation_table()`.
  - New setting `transmission.allocation_in_headline` (off by default) adds (a) to the bills and headline customer savings, for comparison only. It never enters the pool.
- **New York overlap:** still removed. The test that no plan dollar is deferred by both the deferral layer and (b) is kept.
- **Glossary:** new and updated entries for "transmission upgrades deferred", "lower share of zonal transmission costs" and "cost shifted to others in the zone". The allocation entry notes that (a) is reported separately and is not counted in headline savings or the utility's earnings. The "realisation" entry gives the values by planner. The single / split entries reflect the new default, and the introduction's ordering note is corrected.

**BAU unchanged.** BAU bills, capex and the BAU transmission line are identical in every run; only the shared-savings case changes.

**Fixtures.**
- `tests/fixtures/layers_fe90816_transmission.json` (new) pins two sets of runs:
  - the single formulation at fe90816, the last commit with the single default, generated from that commit; `'single'` reproduces them exactly;
  - the new split default, which the default reproduces exactly.
- The 1b09e20, 23fec60 and 212efce fixture tests run `'single'` (`SINGLE_TX` in `tests/test_layers.py`), as they already run the earlier capacity formulation. They still reproduce exactly. The ebb0c04 fixture carries its own JSON and is unaffected.
- v1.0, CORRECTED and the three pinned tests are unchanged.

**Tests** (8 new, 417 in total):
- The default is split, with realisation by planner.
- `'single'` reproduces fe90816 exactly, and the default reproduces the new fixture.
- By default only (b) counts in customer savings.
- (a) never enters the pool or earnings. The switch adds exactly (a) to headline customer savings and the bills, and nothing else.
- In PJM, Cautious realisation is 0.
- The comparison table's identities hold.
- The value-layer test allows a transmission contribution of 0 where nothing is load-driven and (a) is outside the headline (Pepco).

**Docs.**
- METHODOLOGY 3.8 and 3.8a cover the default, realisation by planner, the planning lag, (a) outside the pool and headline, the switch, and the revised results.
- METHODOLOGY 3.6a capacity table and 3.10b customer allocation table regenerated under the new default.
- README results tables, "in context" multiples and per-customer figures regenerated.
- CLAUDE.md, the register and the glossary updated.
- All three state notebooks re-run without errors.

**Revised Central** (utility-forecast pace; $B undiscounted nominal, NPV 3% in brackets; 2050 average residential bill saving, $/month nominal). The allocation effect is reported separately, not in customer savings:

| Utility | Customer savings $B (NPV 3%) | of which (b) transmission upgrades deferred $B | Transmission capex avoided $B | (a) lower share of zonal transmission costs $B, reported separately | Cost shifted to other zone customers $B | (b) benefit to others in the zone $B | 2050 monthly saving $ |
|---|---|---|---|---|---|---|---|
| Con Edison | 39.73 (23.38) | 10.62 | 14.32 | 0.00 | 0.00 | 0.00 | 112.09 |
| RG&E | 4.78 (2.90) | 0.61 | 0.73 | 0.00 | 0.00 | 0.00 | 48.96 |
| Dominion VA | 18.90 (11.31) | 1.68 | 2.51 | 1.29 | 1.29 | 0.39 | 16.05 |
| Pepco MD | 4.19 (2.60) | 0.00 | 0.00 | 0.36 | 0.36 | 0.00 | 23.58 |

**Effect on results: every shared-savings headline changed, except RG&E Cautious (utility-forecast pace) customer savings, NPV and earnings, which round to the same two decimals.** Old = single, new = split default. $B are undiscounted nominal unless marked NPV 3% (2026 $); monthly savings are the average residential bill, $/month nominal. The BAU bill in 2050 is unchanged.

*Headlines, utility-forecast pace (central); old → new:*

| Utility | Scenario | Customer savings $B undiscounted | Customer savings $B NPV 3% | Shared savings earnings $B | Monthly saving 2035 $ | Monthly saving 2050 $ | Lower share of zonal transmission costs $B (new, separate) | Cost shifted to other zone customers $B (new) |
|---|---|---|---|---|---|---|---|---|
| Con Edison | Cautious | 12.45 → 10.98 | 7.46 → 6.59 | 3.73 → 3.10 | 5.05 → 4.33 | 29.02 → 25.07 | 0.00 | 0.00 |
| Con Edison | Central | 40.39 → 39.73 | 23.90 → 23.38 | 14.10 → 13.82 | 17.28 → 14.64 | 111.10 → 112.09 | 0.00 | 0.00 |
| Con Edison | Ambitious | 60.16 → 62.89 | 35.93 → 37.30 | 19.36 → 20.54 | 26.09 → 22.63 | 146.21 → 158.67 | 0.00 | 0.00 |
| RG&E | Cautious | 1.59 → 1.59 | 0.98 → 0.98 | 0.48 → 0.48 | 4.58 → 4.47 | 14.60 → 15.75 | 0.00 | 0.00 |
| RG&E | Central | 4.56 → 4.78 | 2.78 → 2.90 | 1.56 → 1.65 | 12.17 → 11.65 | 43.88 → 48.96 | 0.00 | 0.00 |
| RG&E | Ambitious | 7.04 → 7.38 | 4.32 → 4.51 | 2.22 → 2.37 | 18.05 → 17.55 | 62.22 → 69.51 | 0.00 | 0.00 |
| Dominion | Cautious | 6.32 → 5.87 | 3.88 → 3.60 | 0.50 → 0.31 | 2.75 → 2.60 | 5.78 → 5.46 | 0.25 | 0.25 |
| Dominion | Central | 19.97 → 18.90 | 12.06 → 11.31 | 4.41 → 3.95 | 6.44 → 5.63 | 16.32 → 16.05 | 1.29 | 1.29 |
| Dominion | Ambitious | 48.34 → 49.43 | 29.18 → 29.40 | 11.89 → 12.36 | 14.82 → 12.62 | 37.94 → 41.33 | 4.29 | 4.29 |
| Pepco MD | Cautious | 2.48 → 2.31 | 1.56 → 1.46 | 0.09 → 0.02 | 6.63 → 6.18 | 12.45 → 11.56 | 0.19 | 0.19 |
| Pepco MD | Central | 4.49 → 4.19 | 2.79 → 2.60 | 0.49 → 0.36 | 10.80 → 9.96 | 25.10 → 23.58 | 0.36 | 0.36 |
| Pepco MD | Ambitious | 6.24 → 5.72 | 3.87 → 3.54 | 0.97 → 0.75 | 14.09 → 12.63 | 34.26 → 31.78 | 0.64 | 0.64 |

*Headlines, state-policy pace; old → new:*

| Utility | Scenario | Customer savings $B undiscounted | Customer savings $B NPV 3% | Shared savings earnings $B | Monthly saving 2035 $ | Monthly saving 2050 $ | Lower share of zonal transmission costs $B (new, separate) | Cost shifted to other zone customers $B (new) |
|---|---|---|---|---|---|---|---|---|
| Con Edison | Cautious | 14.95 → 13.23 | 8.90 → 7.89 | 4.70 → 3.97 | 5.47 → 4.68 | 32.81 → 28.33 | 0.00 | 0.00 |
| Con Edison | Central | 52.04 → 48.88 | 30.62 → 28.67 | 18.89 → 17.54 | 18.86 → 16.00 | 130.00 → 123.77 | 0.00 | 0.00 |
| Con Edison | Ambitious | 89.58 → 85.84 | 52.77 → 50.42 | 31.57 → 29.97 | 31.39 → 26.69 | 215.22 → 207.28 | 0.00 | 0.00 |
| RG&E | Cautious | 2.14 → 2.07 | 1.29 → 1.25 | 0.68 → 0.65 | 4.17 → 4.10 | 17.37 → 16.48 | 0.00 | 0.00 |
| RG&E | Central | 6.89 → 6.74 | 4.09 → 4.00 | 2.48 → 2.42 | 11.27 → 10.86 | 65.67 → 64.11 | 0.00 | 0.00 |
| RG&E | Ambitious | 10.48 → 10.33 | 6.27 → 6.17 | 3.55 → 3.48 | 18.30 → 17.64 | 92.22 → 90.88 | 0.00 | 0.00 |
| Dominion | Cautious | 6.62 → 6.16 | 4.06 → 3.77 | 0.53 → 0.33 | 2.70 → 2.55 | 5.63 → 5.34 | 0.25 | 0.25 |
| Dominion | Central | 20.93 → 19.64 | 12.60 → 11.74 | 4.62 → 4.07 | 6.30 → 5.54 | 16.03 → 15.57 | 1.26 | 1.26 |
| Dominion | Ambitious | 54.04 → 53.56 | 32.46 → 31.79 | 13.92 → 13.71 | 14.76 → 12.68 | 39.53 → 41.18 | 4.15 | 4.15 |
| Pepco MD | Cautious | 2.80 → 2.63 | 1.74 → 1.64 | 0.17 → 0.10 | 6.52 → 6.09 | 13.39 → 12.59 | 0.19 | 0.19 |
| Pepco MD | Central | 5.18 → 4.88 | 3.19 → 3.00 | 0.70 → 0.57 | 10.89 → 10.10 | 27.99 → 26.62 | 0.36 | 0.36 |
| Pepco MD | Ambitious | 7.33 → 6.81 | 4.49 → 4.16 | 1.33 → 1.11 | 14.27 → 12.90 | 40.81 → 38.61 | 0.63 | 0.63 |

How the changes arise:
- **Dominion and Pepco:** savings and earnings fall in Cautious and Central because the single formulation's avoidable share counted part of the zonal cost shift as a saving. That shift is now reported separately: Dominion $1.29B Central, Pepco $0.36B, all paid by other customers in the zone.
- **Dominion Ambitious, utility-forecast pace:** customer savings rise, because (b) defers $16.5B of load-driven transmission capex. At the state-policy pace they fall slightly ($54.04B → $53.56B).
- **Con Edison and RG&E:** the overlap fix moves load-driven transmission out of the deferral layer, and (b) values it at a realisation of 0.5 / 0.8 / 1.0. Cautious falls, Central is close to before (Con Edison $40.39B → $39.73B; RG&E $4.56B → $4.78B), and Ambitious rises.
- **2035 savings fall everywhere:** (b) waits for the 7-year planning lag, while the single formulation credited transmission from the first year.
- **Per-customer residential savings, Central:** Con Edison $26.2B → $20.8B, Dominion $10.3B → $10.2B, RG&E $3.2B → $3.2B, Pepco $2.2B → $2.1B. Transmission upgrades deferred are a load-following saving split by sales, so the New York overlap fix moves value out of the reallocated network saving.

## 2026-11-02: Plain-language glossary and plain names (this commit)

**Effect on results:** none. No engine, data or test code changed, and the exports are unchanged. The three state notebooks were re-run; only their figure labels differ.

- **`docs/GLOSSARY.md` (new):** plain-language definitions of every bill component, ratemaking term and model term used in the README, METHODOLOGY and notebooks. It uses the explorer's three groups: parts of a bill, how rates are set, terms in the model. Internal names are shown in `code` beside each term.
- **Links:** the glossary is linked from the top of the README (and its Documentation list) and from the top of METHODOLOGY. METHODOLOGY section 11 points to it.
- **METHODOLOGY:** a plain name sits beside each internal name or acronym on first use. Examples:
  - "Deferral (grid upgrades deferred)", "Mechanism (the utility's share of the savings)";
  - "rate-case step (the increase approved for that year)";
  - rate base, capex, ROE, revenue requirement, derate, locational match;
  - ATRR, NITS, NSPL, ELCC, Net CONE, UCAP, ICAP, NPV;
  - Form 1, PUDL, ADIT, A&G, temporary rates, joint proposals, LTP, RTEP, CLCPA, VCEA.
- **Notebook figure labels (all three state notebooks):**
  - **Section 13:**
    - Layer and bill-category labels carry plain names.
    - The waterfall numbers its steps (BAU, 1–10, SS) and adds a key below the panels, so the long names stay readable.
    - Tornado bars show the plain name of each input and its layer above the internal `layer: input` name.
  - **Sections 1–12:** NWS, UTILITY_SAVINGS_SHARE, FREEZE_PLUS, EASE Case, CORRECTED, WACC-based return, rate base and crossover year carry plain names in titles, axes and legends.

## 2026-11-02: Avoided transmission, split formulation (option; default unchanged; this commit)

**Effect on results:** none by default. `transmission.formulation` stays `'single'`, so v1.0, CORRECTED, the three pins, the layer fixtures and every export figure are unchanged. The new formulation is an option until the author decides.

**Added: `formulation = 'split'`** (METHODOLOGY 3.8a).
- **(a) Allocation effect**, reported separately as a customer bill saving:
  - **PJM:** the zone's ATRR is a fixed formula-rate amount shared by network service peak load. A lower peak lowers the utility's share, and the rest of the zone pays the difference, reported as `transmission_cost_shifted_m`.
  - Zone NSPL comes from PJM's June 2026 ATRR / NITS sheet: DOM 24,678 MW (Dominion share 0.810), PEPCO 6,016 MW (Pepco MD share 0.606). Both are derived.
  - **New York:** 0. The utility's transmission revenue requirement is recovered from its own delivery customers.
- **(b) Avoided build:**
  - **Investment base:** the published transmission investment. For PJM, from the transmission rate base paths; for New York, the transmission share of T&D net plant growth (Form 1, 2021–2025: Con Edison 0.304, RG&E 0.205) × the capital plan.
  - **Load-driven share:** applied to that base (low / central / high).
    - Dominion 0.300 / 0.667 / 0.746, derived from the PJM 2024 RTEP report's baseline and supplemental drivers.
    - Pepco 0 / 0 / 0.300, derived: the PEPCO zone's 2024 projects are all equipment condition.
    - Con Edison 0.25 / 0.5 / 0.75, derived by counting drivers and projects in the 2025 LTP.
    - RG&E 0 / 0.25 / 0.5, `_VERIFY`: no Rochester project is attributed to load.
  - **Deferral:** in proportion to the planning-peak reduction from firm flexibility and flexible connections, lagged by `planning_lag_years` (7; 5–10), against peak growth since 2026. `avoided_build_share` is Cautious 0, Central 0.5, Ambitious 1.0 (`_VERIFY`).
  - **Valuation:** the avoided rate base is carried at the model's carrying cost. PJM customers get their zone share; the rest goes to other zone customers.
  - **Context, not calibration:** PJM 2024 RTEP Window 1 and Duke's *Rethinking Load Growth* (2025).
- **New York overlap fixed:** with (b) on, the load-driven transmission spend (b) counts is removed from the deferral layer's addressable growth capex.
- **RG&E `cost_kw_yr`:** checked and documented, not changed. $3.25/kW-yr is the NYSEG/RG&E BCA Handbook v5.0 Table 9-3 value (2015 MCOS, still prescribed). It is lower than Con Edison's $40.67 because RG&E's marginal cost study found little load-related transmission expansion, and it is not escalated.
- **Jurisdiction note (METHODOLOGY 3.8a):** transmission rates and returns are FERC-jurisdictional. The state mechanism counts avoided transmission charges as customer savings but cannot set the transmission return.
- **Code:**
  - `TRANSMISSION_FORMULATIONS`, `TRANSMISSION_SPLIT_PARAMS` (kept out of the tornado while 'single'; `avoidable_share` out while 'split');
  - `transmission_plan_capex()`, `transmission_formulation_table()`;
  - new output columns `transmission_allocation_m`, `transmission_cost_shifted_m`, `transmission_build_avoided_m`, `transmission_build_other_zone_m`, `transmission_avoided_capex_m`, `transmission_deferral_fraction`, `transmission_load_driven_capex_m`, all zero under 'single'.
- **Data:** the new transmission inputs are in all four utility JSON files, each with a source, an as-of date and a status. Scenario levels set `transmission.avoided_build_share`.

**Side-by-side** (utility-forecast pace; $B undiscounted nominal; 2050 monthly saving, $ nominal):

| Utility | Scenario | Avoided transmission: single / split (a) / split (a)+(b) | of which (b) | Cost shifted in zone by (a) | Transmission capex avoided | Customer savings: single / split, (b) off / split, (b) on | 2050 monthly saving: single / (b) off / (b) on |
|---|---|---|---|---|---|---|---|
| Con Edison | Cautious | 0.47 / 0.00 / 0.00 | 0.00 | 0.00 | 0.00 | 12.45 / 12.12 / 10.29 | 29.02 / 28.31 / 22.52 |
| Con Edison | Central | 2.31 / 0.00 / 6.64 | 6.64 | 0.00 | 8.95 | 40.39 / 38.78 / 36.94 | 111.10 / 107.33 / 101.63 |
| Con Edison | Ambitious | 3.32 / 0.00 / 18.00 | 18.00 | 0.00 | 23.35 | 60.16 / 57.84 / 62.89 | 146.21 / 141.26 / 158.67 |
| RG&E | Cautious | 0.00 / 0.00 / 0.00 | 0.00 | 0.00 | 0.00 | 1.59 / 1.59 / 1.55 | 14.60 / 14.58 / 14.04 |
| RG&E | Central | 0.03 / 0.00 / 0.38 | 0.38 | 0.00 | 0.46 | 4.56 / 4.54 / 4.62 | 43.88 / 43.63 / 45.96 |
| RG&E | Ambitious | 0.03 / 0.00 / 0.80 | 0.80 | 0.00 | 0.94 | 7.04 / 7.02 / 7.38 | 62.22 / 61.92 / 69.51 |
| Dominion VA | Cautious | 0.65 / 0.25 / 0.25 | 0.00 | 0.25 | 0.00 | 6.32 / 6.04 / 6.04 | 5.78 / 5.58 / 5.58 |
| Dominion VA | Central | 3.21 / 1.29 / 2.96 | 1.68 | 1.29 | 2.51 | 19.97 / 18.62 / 19.80 | 16.32 / 15.43 / 16.65 |
| Dominion VA | Ambitious | 9.52 / 4.29 / 15.37 | 11.08 | 4.29 | 16.46 | 48.34 / 44.68 / 52.43 | 37.94 / 35.74 / 43.17 |
| Pepco MD | Cautious | 0.24 / 0.19 / 0.19 | 0.00 | 0.19 | 0.00 | 2.48 / 2.45 / 2.45 | 12.45 / 12.29 / 12.29 |
| Pepco MD | Central | 0.44 / 0.36 / 0.36 | 0.00 | 0.36 | 0.00 | 4.49 / 4.44 / 4.44 | 25.10 / 24.85 / 24.85 |
| Pepco MD | Ambitious | 0.74 / 0.64 / 0.64 | 0.00 | 0.64 | 0.00 | 6.24 / 6.17 / 6.17 | 34.26 / 33.93 / 33.93 |

How to read it:
- **Con Edison:** with (b) on, savings are lower in Cautious and Central and higher in Ambitious. The overlap fix moves load-driven transmission out of the deferral layer, which deferred it at up to 80%, into (b), which realises 0 / 50 / 100%.
- **Dominion:** (a) is only 19% of the gross charge reduction (the rest is recovered from Dominion's own customers through the higher zonal rate), and all of it is a shift to other DOM zone customers.
- **Pepco:** (b) is 0 at a load-driven share of 0.

**Tests** (19 new; 409 in total):
- The default stays 'single', with the new columns zero.
- Split-only inputs carry statuses and stay out of the tornado while 'single'.
- Avoided transmission = (a) + (b), and the cost shifted equals (a) for PJM.
- (a) matches an independent share calculation.
- (a) is 0 in New York.
- Avoided capex ≤ avoided_build_share × load-driven capex; no avoided build before the transition year plus the lag; a longer lag never brings it forward.
- Cautious and (b)-off give no avoided build.
- New York: no plan dollar is deferred by both layers.
- The table's identities hold.
- RG&E's input is documented.

**Docs:** METHODOLOGY 3.8 (RG&E check) and 3.8a; register (new inputs; status shares Dominion 45%, Pepco 51% of measured inputs); CLAUDE.md.

## 2026-11-02: Look-back revised: grouped bridge, normalised O&M, Dominion riders, like-for-like bill trend (this commit)

The forward model is unchanged: v1.0, CORRECTED, the three pins and every forward export figure are as before. Only the `lookback` block of the exports changes.

**Grouped bridge.**
- **New view:** `rr_bridge_grouped()` sits alongside the detailed rows. It has four groups plus one reconciling line:
  - capital-driven: return on rate-base growth, depreciation, plant-related property tax, income tax on the return;
  - cost of capital: ROE, equity ratio, cost of debt;
  - operating: normalised O&M, non-plant taxes;
  - rate-case step;
  - a reconciling line for the change in non-service pension and retiree-benefit costs.
- **Property tax attributed to plant** (derived): the property tax / net plant ratio × the scope's functional plant.
  - Numerator: Form 1 page 262, property and real estate taxes (new: PUDL raw XBRL table).
  - Denominator: Form 1 page 200, net utility plant, all departments.
  - Ratios 2021 → 2025: Con Edison 5.45% → 5.84%, RG&E 3.22% → 2.95%, Dominion 0.75% → 0.59%, Pepco 1.07% → 1.04%.
- **Con Edison O&M:**
  - **Cause:** the A&G fall ($557M → $115M) is driven by pension and retiree-benefit credits. Form 1 account 926 swings from +$191M to −$387M. CECONY's non-service components (10-K, Notes E and F) go from a $128M cost to a $733M credit.
  - **Normalised O&M:** excludes them (electric share of CECONY O&M, derived). The scope's O&M rises $1,724M → $2,175M (+$452M), against reported O&M of $1,797M → $1,791M.
  - **Other utilities:** RG&E, Dominion and Pepco were checked. Account 926 stays positive and does not drive their A&G, so no normalisation is applied.
- **Grouped results, $M nominal (capital / cost of capital / operating / pension non-service / 2026 step):**
  - Con Edison: +1,276 / +56 / +654 / −457 / +234.
  - RG&E: +102 / +5 / +102 / 0 / +26.
  - Dominion: +445 / +26 / +73 / 0 / +341.
  - Pepco: +129 / −5 / +32 / 0 / +51.
  - The detailed rows and the 2021, 2025 and 2026 totals are unchanged.

**Dominion riders.** `riders` covers every Virginia rider in effect 2021–2026 (generation, clean energy, environmental, transmission, distribution, energy efficiency, fuel, other):
- **Residential $/month at 1,000 kWh:** SCC Status Reports RD390, RD418, RD572, RD717 and RD716, as of 1 July 2021–2025; their components sum to the SCC totals. For 2026, the tariff starting bill.
- **Annual revenue requirement by rate year:** Dominion 10-K riders tables 2021–2025. Rider T1 is split into its base-rate and rider parts, plus the fuel factor filings.
- **Distribution-related riders** are marked: U, GT, DIST and RBB.
- **Bill bridge (`dominion_bill_bridge()`):** 2021 → 2025 (SCC basis) goes $121.28 → $149.92/month, +$28.64. Of that:
  - clean energy riders +$16.80;
  - fuel +$12.68;
  - distribution riders +$4.63;
  - generation riders −$4.40;
  - base rates −$1.11.
- **2026 tariff:** $180.31 plus $2.49 taxes, shown separately.
- **Gaps:** Riders CERC, SMR, PIPP and VCR revenue requirements are `_VERIFY`.

**Bill trend.**
- **Headline:** the like-for-like EIA-861 series 2021–2025 at the benchmark usage (`bill_trend()`), with delivery and supply where EIA reports delivery-only customers (New York, Maryland).
- **2026:** the tariff bill is shown separately (`bill_2026_tariff()`).
- **Export:** `bill_comparison` is replaced by `bill_trend`, `bill_2026_tariff` and `bill_levels_by_basis`. The mixed-basis 2021 → 2026 category comparison is no longer presented as a change.
- **Change 2021 → 2025, $/month:**
  - Con Edison +56.46 (delivery +41.66);
  - RG&E +50.82 (+29.23);
  - Dominion +30.67;
  - Pepco MD +69.82 (+18.50).
- **Fix:** the EIA series carried North Carolina figures for Dominion and DC figures for Pepco (the second state overwrote the first). It now uses Virginia and Maryland, with the other jurisdiction kept separately. The 2021 bill totals were already on the right state and are unchanged.

**Asked against granted.**
- **Comparison pairs:** each proceeding has a `comparison` pair, usually the first rate year.
- **Totals (`asked_granted_totals()`), approved / requested:**
  - Con Edison $691.5M / $2,811.0M (24.6%);
  - RG&E $50.9M / $93.8M (54.3%), or 24.5% including temporary rates;
  - Dominion $594.4M / $900.7M (66.0%; base rate reviews alone 62.7%);
  - Pepco $116.2M / $274.5M (42.3%).
- **RG&E's $25.9M** is labelled temporary rates and excluded from the decided totals.
- **Dominion PUR-2023-00101** is resolved (2024 10-K): the February 2024 settlement order left base rates unchanged.

**Class allocation.**
- **Con Edison:** from the joint proposals' revenue allocation appendices, SC 1's share of the RY1 T&D increase is 46.5% (25-E-0072) and 40.8% (22-E-0064). Its share of delivery revenue is about 40%. Customer charges $17 → $18 (2023) and $20 → $21 (2026).
- **Pepco Case 9702:** Schedule R 59.67% (68.70% with RTM; Order No. 91181, Table 8).
- **Pepco Case 9655:** customer charge $8.01 → $8.22 (Order No. 89868).
- **Still `_VERIFY`:** RG&E, Dominion and Pepco 9655 and 9820 residential shares.

**Tests** (17 new; 390 in total):
- The grouped bridge sums and matches the detailed one.
- The property tax and O&M splits sit inside the totals.
- The normalisation check (Con Edison's account 926 swing exceeds its A&G fall; the others are not credit-driven).
- The bill trend adds up and uses the right state.
- Dominion's riders reproduce the SCC bills and the 2026 tariff, and T1 parts sum.
- Asked-against-granted totals, with temporary rates excluded.
- The export carries the new blocks and no longer carries `bill_comparison`.

**Docs.** METHODOLOGY 12.3–12.9 (new 12.6, Dominion riders); register (figures in the new blocks; rider entries labelled by rate year); README; CLAUDE.md.

## 2026-11-02: Look-back module, the starting point 2021-2026 (this commit)

**Added.**
- **Data:** `utilities/<utility>_lookback.json` for Con Edison, RG&E, Dominion VA and Pepco MD. Every figure has a source, an as-of date and a status; figures not located are `null` and `_VERIFY`.
- **Code:** `engine/lookback.py`.
- **Export:** a `lookback` block in `exports/<utility>.json`.
- **Docs:** METHODOLOGY section 12, "Starting point: 2021–2026" (the narrative introduction heading is a placeholder). Register entries are under section `lookback` in `docs/assumptions_register.csv` and a new section of `docs/ASSUMPTIONS.md`; they are not counted in the forward model's status shares.

**What each part covers.**
- **Residential bill, 2021 against 2026, by category:**
  - 2026 is the forward model's starting bill.
  - 2021 is EIA-861 average revenue per kWh × the benchmark kWh (derived), split into delivery and supply where delivery-only customers exist.
  - No 2021 line-item tariff archive was located, so the 2021 category lines are `_VERIFY`.
  - Also included: an EIA-861 2021–2025 series on one basis.
- **Distribution revenue-requirement bridge, 2021 → 2026:**
  - FERC Form 1 (via PUDL), 2021 and 2025, on a functional basis: distribution, plus transmission in New York. Jurisdictional share for Dominion VA and Pepco MD.
  - Allowed returns from the orders and 10-Ks, through the forward model's revenue-requirement structure (`revenue_requirement()`).
  - Then the approved 2026 rate-case step.
  - Items: rate base growth by capital category, return (ROE, equity ratio, cost of debt), depreciation, O&M, taxes.
- **Supply side (influenced, not controlled):**
  - PJM BRA prices by delivery year, DOM and PEPCO zones, 2021/22–2027/28.
  - NYISO average spot prices, NYC and NYCA, 2021/22–2025/26 (market monitor's State of the Market reports).
  - Implied energy supply rate (EIA-861).
  - Transmission.
- **Asked against granted:** every base rate case filed 2021–2026, plus Pepco Case 9655 (filed 2020, rates from 2021) and Dominion Rider OSW. Each has the docket, dates, revenue and ROE requested and granted, capital disallowed, deferred or reduced, and the Commission's reasons quoted. RG&E Case 25-E-0379 is marked pending.
- **Class allocation:** residential share of sales, and the residential customer charge before and after. Residential shares of the increases are `_VERIFY`.

**Tests** (16 new; 373 in total):
- The bridge sums to the change in the revenue requirement, with rate base growth = Δ rate base × the 2021 WACC.
- Bill categories (plus the 2021 unitemised remainder) sum to the total.
- Every figure has a source, an as-of date and a status label.
- The export carries the block.

**Effect on results:** none. The forward model, its inputs and every existing export field are unchanged.

**Bridge** ($M nominal):

| Utility | RR 2021 | Rate base growth | Return (ROE, equity, debt) | Depreciation | O&M | Taxes | RR 2025 | 2026 rate-case step | RR 2026 |
|---|---|---|---|---|---|---|---|---|---|
| Con Edison | 6,593 | +285 | +56 | +320 | -5 | +873 | 8,121 | +234 | 8,355 |
| RG&E | 545 | +43 | +5 | +28 | +96 | +37 | 755 | +26 | 781 |
| Dominion VA | 1,648 | +268 | +26 | +106 | +60 | +84 | 2,192 | +341 | 2,533 |
| Pepco MD | 608 | +59 | -5 | +32 | +19 | +51 | 764 | +51 | 815 |

---

## 2026-11-02: Customer allocation revised; drives the engine (this commit)

**Changed.**
- **The rule:** costs follow the benefits they buy; only savings are reallocated.
  - **Reallocated:** the network (distribution) revenue-requirement reduction net of shared savings earnings, in years it is positive.
  - **Stay by sales under every option:** program costs (flexible and efficiency spend, including the amortisation of and return on capitalised amounts), matching the efficiency energy savings they buy; the load-following savings; and any year's negative network remainder.
  - Previously, program costs were reallocated with the pool. That made per-customer allocation lower residential savings for Dominion and Pepco.
- **The setting drives the engine.** A non-default option adds an allocation adjustment line (delivery rider category, per kWh) to the residential bill. The line feeds the headline monthly savings, the value flows' residential / business split, and the dividend advance's residential bill cap. New columns: `allocation_pool_m`, `allocation_residential_share`, `allocation_adjustment_usd_month`.
- **Engine functions:** `customer_allocation()` reports a run under its own setting. `customer_allocation_table()` runs each option. `allocation_overrides()` is new.
- **Defaults:** `'by_sales'` adds no line, so every default output, fixture, pin and existing export field is unchanged. `allocation_sweep` is regenerated: each option is now a full engine run, with value flows grouped as `load_following` (by sales, now including program costs and any negative network remainder) and `pool_customer_share` (`network_net_of_earnings`, reallocated).
- **Notebooks:** Section 13 adds the customer allocation table (3d). All three notebooks were re-run.
- **Tests** (12 new; 357 in total):
  - Where residential customers' share of customers exceeds their share of sales, per_customer residential savings (cumulative, NPV, yearly, and the monthly bill saving) are at least by_sales, for every utility, scenario and pace.
  - The allocation moves only the residential bill; with the advance on, its cap holds on the allocated bill.
  - The existing allocation tests are kept.

**Effect on results:** none by default.

**Residential and non-residential savings by option, revised** (utility-forecast pace; $B undiscounted nominal, NPV 3% in 2026 $ in brackets; $/month nominal):

| Utility | Scenario | Option | Residential share of reallocated savings | Residential $B (NPV 3%) | Non-residential $B (NPV 3%) | Residential bill saving 2035 / 2050 ($/month) | Non-residential saving per customer 2035 / 2050 ($/month) |
|---|---|---|---|---|---|---|---|
| Con Edison | Cautious | by sales (default) | 0.260 | 3.24 (1.94) | 9.21 (5.52) | 5.05 / 29.02 | 26.93 / 128.52 |
| Con Edison | Cautious | per customer | 0.840 | 8.50 (5.00) | 3.95 (2.46) | 7.49 / 48.04 | 17.29 / 45.55 |
| Con Edison | Cautious | custom 0.5 | 0.500 | 5.41 (3.21) | 7.04 (4.25) | 6.06 / 36.88 | 22.94 / 94.22 |
| Con Edison | Central | by sales (default) | 0.260 | 10.51 (6.22) | 29.88 (17.68) | 17.28 / 111.10 | 78.12 / 465.77 |
| Con Edison | Central | per customer | 0.840 | 26.21 (15.27) | 14.18 (8.63) | 23.97 / 175.00 | 51.63 / 186.94 |
| Con Edison | Central | custom 0.5 | 0.500 | 17.00 (9.96) | 23.39 (13.94) | 20.05 / 137.51 | 67.17 / 350.52 |
| Con Edison | Ambitious | by sales (default) | 0.260 | 15.66 (9.35) | 44.50 (26.58) | 26.09 / 146.21 | 133.20 / 665.16 |
| Con Edison | Ambitious | per customer | 0.840 | 34.95 (20.47) | 25.21 (15.46) | 34.75 / 226.62 | 98.90 / 314.29 |
| Con Edison | Ambitious | custom 0.5 | 0.500 | 23.63 (13.95) | 36.53 (21.98) | 29.67 / 179.45 | 119.02 / 520.13 |
| RG&E | Cautious | by sales (default) | 0.414 | 0.66 (0.41) | 0.93 (0.58) | 4.58 / 14.60 | 56.76 / 154.67 |
| RG&E | Cautious | per customer | 0.896 | 1.26 (0.77) | 0.34 (0.21) | 8.14 / 28.27 | 25.18 / 45.92 |
| RG&E | Cautious | custom 0.5 | 0.500 | 0.77 (0.47) | 0.83 (0.51) | 5.22 / 17.05 | 51.10 / 135.19 |
| RG&E | Central | by sales (default) | 0.414 | 1.88 (1.15) | 2.67 (1.63) | 12.17 / 43.88 | 149.54 / 464.19 |
| RG&E | Central | per customer | 0.896 | 3.24 (1.97) | 1.32 (0.81) | 20.12 / 75.01 | 78.89 / 216.59 |
| RG&E | Central | custom 0.5 | 0.500 | 2.13 (1.30) | 2.43 (1.49) | 13.59 / 49.45 | 136.89 / 419.83 |
| RG&E | Ambitious | by sales (default) | 0.414 | 2.91 (1.79) | 4.13 (2.53) | 18.05 / 62.22 | 236.64 / 700.85 |
| RG&E | Ambitious | per customer | 0.896 | 4.75 (2.90) | 2.30 (1.42) | 29.16 / 103.98 | 138.03 / 368.63 |
| RG&E | Ambitious | custom 0.5 | 0.500 | 3.24 (1.99) | 3.80 (2.33) | 20.04 / 69.70 | 218.97 / 641.33 |
| Dominion | Cautious | by sales (default) | 0.307 | 1.94 (1.19) | 4.38 (2.69) | 2.75 / 5.78 | 34.49 / 111.75 |
| Dominion | Cautious | per customer | 0.895 | 3.84 (2.30) | 2.49 (1.59) | 3.56 / 10.22 | 26.91 / 50.43 |
| Dominion | Cautious | custom 0.5 | 0.500 | 2.56 (1.56) | 3.76 (2.33) | 3.02 / 7.24 | 32.01 / 91.66 |
| Dominion | Central | by sales (default) | 0.307 | 6.14 (3.70) | 13.83 (8.35) | 6.44 / 16.32 | 91.38 / 378.88 |
| Dominion | Central | per customer | 0.895 | 10.26 (6.10) | 9.71 (5.96) | 7.94 / 26.56 | 77.24 / 237.55 |
| Dominion | Central | custom 0.5 | 0.500 | 7.49 (4.49) | 12.48 (7.57) | 6.93 / 19.68 | 86.74 / 332.58 |
| Dominion | Ambitious | by sales (default) | 0.307 | 14.85 (8.97) | 33.48 (20.22) | 14.82 / 37.94 | 226.63 / 923.54 |
| Dominion | Ambitious | per customer | 0.895 | 20.03 (11.88) | 28.31 (17.31) | 15.64 / 53.90 | 218.95 / 703.02 |
| Dominion | Ambitious | custom 0.5 | 0.500 | 16.55 (9.92) | 31.79 (19.26) | 15.09 / 43.17 | 224.11 / 851.29 |
| Pepco MD | Cautious | by sales (default) | 0.410 | 1.02 (0.64) | 1.46 (0.92) | 6.63 / 12.45 | 83.33 / 179.31 |
| Pepco MD | Cautious | per customer | 0.917 | 1.29 (0.80) | 1.19 (0.76) | 7.33 / 17.03 | 76.15 / 129.42 |
| Pepco MD | Cautious | custom 0.5 | 0.500 | 1.07 (0.67) | 1.41 (0.89) | 6.76 / 13.26 | 82.06 / 170.48 |
| Pepco MD | Central | by sales (default) | 0.410 | 1.84 (1.14) | 2.65 (1.65) | 10.80 / 25.10 | 136.02 / 346.25 |
| Pepco MD | Central | per customer | 0.917 | 2.17 (1.34) | 2.32 (1.45) | 11.78 / 30.92 | 125.92 / 282.82 |
| Pepco MD | Central | custom 0.5 | 0.500 | 1.90 (1.18) | 2.59 (1.61) | 10.97 / 26.13 | 134.23 / 335.02 |
| Pepco MD | Ambitious | by sales (default) | 0.410 | 2.56 (1.59) | 3.68 (2.28) | 14.09 / 34.26 | 185.21 / 484.76 |
| Pepco MD | Ambitious | per customer | 0.917 | 2.86 (1.76) | 3.38 (2.10) | 14.93 / 40.03 | 176.64 / 421.82 |
| Pepco MD | Ambitious | custom 0.5 | 0.500 | 2.61 (1.62) | 3.63 (2.25) | 14.24 / 35.28 | 183.69 / 473.62 |

- **Central, per customer, residential savings rise everywhere:** Con Edison $10.5B → $26.2B ($111 → $175/month in 2050), Dominion $6.1B → $10.3B, RG&E $1.9B → $3.2B, Pepco $1.8B → $2.2B.
- **What moves, Central, 2026–2050:** the network saving net of earnings, $27.1B / $2.8B / $7.0B / $0.65B (Con Edison / RG&E / Dominion / Pepco). Program costs of $8.6B / $1.1B / $8.6B / $1.5B stay by sales.

---

## 2026-11-02: Customer allocation of the pool, residential vs non-residential (this commit)

**Added.**
- **`mechanism.customer_allocation` (setting):** how the customer share of the shared savings pool is split between residential and non-residential customers (METHODOLOGY 3.10b). The pool's customer share is the wires and program revenue-requirement reduction net of shared savings earnings.
  - `'by_sales'`: default, the earlier method.
  - `'per_customer'`: equal per customer, by EIA-861 2024 class customer counts.
  - `'custom'`: a residential share between 0 and 1; `custom_residential_share` is 0.5.
- **What moves:** only the pool's customer share is reallocated. Capacity, transmission, losses, wholesale energy and efficiency energy savings follow load through existing rates and stay allocated by sales.
- **New inputs:** `residential_customers` (sourced) and `nonresidential_customers` (derived), from EIA-861 2024, in each utility file (Con Edison 3,064,038 / 582,749; RG&E 351,481 / 40,861; Dominion 2,492,204 / 291,053; Pepco 553,607 / 49,822). The assumptions register is regenerated; the `_VERIFY` shares of measured inputs are now Con Edison 47%, Dominion 46%, Pepco 52%, RG&E 63%.
- **Engine:** `customer_allocation()`, `customer_allocation_table()` and `allocation_split()` in `engine/layers.py`. The allocation is reporting only; the engine's bills and totals follow the sales-based split.
- **Export:** `allocation_sweep` for each utility, pace and scenario, with by_sales, per_customer and custom (0.5). Each entry has:
  - yearly average residential bills;
  - residential savings ($/month) and non-residential savings per customer ($/month);
  - class savings ($M);
  - value flows split into residential and non-residential (load-following and pool parts, undiscounted and NPV 3%);
  - headline savings by class.

  It builds on the current defaults, including the avoided-obligation capacity formulation. Every existing export field is unchanged (recursive comparison); only `allocation_sweep` and `metadata.allocation_sweep_note` are new.
- **Tests** (12; 345 in total):
  - by_sales reproduces the existing export fields exactly (bills, residential / business flows);
  - residential + non-residential equal customer savings under every option, with the load-following parts unchanged;
  - the per_customer residential share equals the residential share of EIA-861 customer counts;
  - invalid options raise an error.

**Effect on results:** none by default. v1.0, CORRECTED, the pins, the fixtures and every existing headline are unchanged.

**Residential and non-residential savings by option** (utility-forecast pace; $B undiscounted nominal, NPV 3% in 2026 $ in brackets; $/month nominal):

| Utility | Scenario | Option | Residential share of pool | Residential $B (NPV 3%) | Non-residential $B (NPV 3%) | Residential bill saving 2035 / 2050 ($/month) | Non-residential saving per customer 2035 / 2050 ($/month) |
|---|---|---|---|---|---|---|---|
| Con Edison | Cautious | by sales (default) | 0.260 | 3.24 (1.94) | 9.21 (5.52) | 5.05 / 29.02 | 26.93 / 128.52 |
| Con Edison | Cautious | per customer | 0.840 | 6.54 (3.83) | 5.91 (3.63) | 5.79 / 39.94 | 23.05 / 71.13 |
| Con Edison | Cautious | custom 0.5 | 0.500 | 4.60 (2.72) | 7.85 (4.74) | 5.36 / 33.53 | 25.33 / 104.80 |
| Con Edison | Central | by sales (default) | 0.260 | 10.51 (6.22) | 29.88 (17.68) | 17.28 / 111.10 | 78.12 / 465.77 |
| Con Edison | Central | per customer | 0.840 | 21.22 (12.22) | 19.18 (11.68) | 18.85 / 151.90 | 69.89 / 251.24 |
| Con Edison | Central | custom 0.5 | 0.500 | 14.94 (8.70) | 25.45 (15.20) | 17.93 / 127.96 | 74.72 / 377.09 |
| Con Edison | Ambitious | by sales (default) | 0.260 | 15.66 (9.35) | 44.50 (26.58) | 26.09 / 146.21 | 133.20 / 665.16 |
| Con Edison | Ambitious | per customer | 0.840 | 30.11 (17.45) | 30.04 (18.48) | 28.40 / 202.72 | 121.03 / 368.04 |
| Con Edison | Ambitious | custom 0.5 | 0.500 | 21.63 (12.70) | 38.52 (23.23) | 27.04 / 169.57 | 128.17 / 542.35 |
| RG&E | Cautious | by sales (default) | 0.414 | 0.66 (0.41) | 0.93 (0.58) | 4.58 / 14.60 | 56.76 / 154.67 |
| RG&E | Cautious | per customer | 0.896 | 1.13 (0.69) | 0.46 (0.29) | 7.63 / 24.62 | 30.54 / 68.48 |
| RG&E | Cautious | custom 0.5 | 0.500 | 0.74 (0.46) | 0.85 (0.53) | 5.13 / 16.39 | 52.06 / 139.23 |
| RG&E | Central | by sales (default) | 0.414 | 1.88 (1.15) | 2.67 (1.63) | 12.17 / 43.88 | 149.54 / 464.19 |
| RG&E | Central | per customer | 0.896 | 2.69 (1.64) | 1.86 (1.15) | 17.02 / 61.03 | 107.80 / 316.61 |
| RG&E | Central | custom 0.5 | 0.500 | 2.03 (1.24) | 2.53 (1.55) | 13.04 / 46.95 | 142.06 / 437.75 |
| RG&E | Ambitious | by sales (default) | 0.414 | 2.91 (1.79) | 4.13 (2.53) | 18.05 / 62.22 | 236.64 / 700.85 |
| RG&E | Ambitious | per customer | 0.896 | 4.30 (2.62) | 2.75 (1.70) | 26.26 / 92.15 | 166.04 / 443.40 |
| RG&E | Ambitious | custom 0.5 | 0.500 | 3.16 (1.94) | 3.88 (2.38) | 19.52 / 67.58 | 223.99 / 654.72 |
| Dominion | Cautious | by sales (default) | 0.307 | 1.94 (1.19) | 4.38 (2.69) | 2.75 / 5.78 | 34.49 / 111.75 |
| Dominion | Cautious | per customer | 0.895 | 1.12 (0.69) | 5.20 (3.20) | 2.00 / 3.97 | 40.95 / 127.26 |
| Dominion | Cautious | custom 0.5 | 0.500 | 1.67 (1.03) | 4.65 (2.86) | 2.51 / 5.19 | 36.61 / 116.83 |
| Dominion | Central | by sales (default) | 0.307 | 6.14 (3.70) | 13.83 (8.35) | 6.44 / 16.32 | 91.38 / 378.88 |
| Dominion | Central | per customer | 0.895 | 5.21 (3.00) | 14.76 (9.06) | 3.50 / 18.25 | 116.58 / 362.37 |
| Dominion | Central | custom 0.5 | 0.500 | 5.83 (3.47) | 14.14 (8.58) | 5.48 / 16.96 | 99.63 / 373.47 |
| Dominion | Ambitious | by sales (default) | 0.307 | 14.85 (8.97) | 33.48 (20.22) | 14.82 / 37.94 | 226.63 / 923.54 |
| Dominion | Ambitious | per customer | 0.895 | 11.27 (6.42) | 37.07 (22.76) | 6.52 / 40.07 | 297.71 / 905.30 |
| Dominion | Ambitious | custom 0.5 | 0.500 | 13.68 (8.13) | 34.66 (21.05) | 12.10 / 38.64 | 249.92 / 917.56 |
| Pepco MD | Cautious | by sales (default) | 0.410 | 1.02 (0.64) | 1.46 (0.92) | 6.63 / 12.45 | 83.33 / 179.31 |
| Pepco MD | Cautious | per customer | 0.917 | 0.50 (0.33) | 1.98 (1.23) | 4.73 / 6.50 | 104.44 / 245.49 |
| Pepco MD | Cautious | custom 0.5 | 0.500 | 0.93 (0.58) | 1.55 (0.98) | 6.30 / 11.40 | 87.06 / 191.03 |
| Pepco MD | Central | by sales (default) | 0.410 | 1.84 (1.14) | 2.65 (1.65) | 10.80 / 25.10 | 136.02 / 346.25 |
| Pepco MD | Central | per customer | 0.917 | 1.40 (0.86) | 3.09 (1.93) | 8.27 / 21.72 | 164.13 / 383.78 |
| Pepco MD | Central | custom 0.5 | 0.500 | 1.76 (1.09) | 2.73 (1.70) | 10.35 / 24.50 | 140.99 / 352.89 |
| Pepco MD | Ambitious | by sales (default) | 0.410 | 2.56 (1.59) | 3.68 (2.28) | 14.09 / 34.26 | 185.21 / 484.76 |
| Pepco MD | Ambitious | per customer | 0.917 | 1.99 (1.21) | 4.25 (2.65) | 10.33 / 30.47 | 227.04 / 526.84 |
| Pepco MD | Ambitious | custom 0.5 | 0.500 | 2.46 (1.52) | 3.78 (2.35) | 13.43 / 33.58 | 192.62 / 492.21 |

- **Per-customer allocation helps residential customers where the pool's customer share is positive:** Con Edison $10.5B → $21.2B, RG&E $1.9B → $2.7B (Central).
- **It lowers their savings where that share is negative over the period:** Dominion (−$1.6B Central) and Pepco (−$0.9B). There, efficiency program costs and earnings exceed the wires savings.
- **Dominion's 2050 residential saving still rises,** from $16.32 to $18.25/month, as deferral overtakes program costs.

---

## 2026-11-02: Avoided-obligation capacity is the default (this commit)

**Changed.**
- `capacity.formulation` is now `'avoided_obligation'` in every utility and scenario (METHODOLOGY 3.6a). `'embedded'`, the earlier formulation, remains an option.
- The BAU is unchanged: BAU bills, capex and the BAU capacity line are identical. Only the capacity value credited in shared savings changes, along with the pool, earnings and bills that follow from it.

**Tornado.** `capacity.local_coincidence` is an external driver from 0.5 (low) to 1.0 (high). Its 2050 swing is $2.57/month for Con Edison, $1.88 for RG&E, $0.37 for Pepco and $0.32 for Dominion. The other capacity inputs with a range also enter as external drivers, each with a smaller swing:
- New York: the CHPE-out / CHPE-in obligation and accreditation levels.
- PJM: the auction lag.

The top drivers are unchanged.

**Fixtures.**
- `tests/fixtures/layers_212efce_capacity.json` (new) pins both formulations at 212efce. The default reproduces its avoided-obligation runs exactly, and `'embedded'` reproduces that commit's default runs exactly.
- The 1b09e20 and 23fec60 fixture tests run the earlier formulation (`EMBEDDED` in `tests/test_layers.py`), the way they already turn off other later changes. They still reproduce exactly. The ebb0c04 fixture carries its own JSON and is unaffected.
- v1.0, CORRECTED and the three pinned tests are unchanged.

**New test.** `test_program_costs_enter_once`, run for every utility, pace and scenario. It sets every flexible cost per kW-year and the efficiency levelised cost to zero. Customer savings plus shared savings earnings then rise by exactly the original run's `program_costs` flow, and every value source is identical. 333 tests in total.

**Notebooks.** Section 13 adds the capacity formulation table (3c). All three state notebooks were re-run without errors.

**Docs.**
- METHODOLOGY now states that GridDividend measures bill impacts, not total resource cost. Customer-side DER and efficiency costs beyond the utility incentives recovered through rates are outside the model.
- The README results tables are regenerated.

**Effect on results: every headline changed.** Old = embedded, new = avoided obligation. $B are undiscounted nominal unless marked NPV 3% (2026 $); monthly savings are the average residential bill, $/month nominal. The BAU bill in 2050 is unchanged.

*Headlines, utility-forecast pace (central); old → new:*

| Utility | Scenario | Customer savings $B undiscounted | Customer savings $B NPV 3% | Shared savings earnings $B | Monthly saving 2035 $ | Monthly saving 2050 $ |
|---|---|---|---|---|---|---|
| Con Edison | Cautious | 11.81 → 12.45 | 7.08 → 7.46 | 3.46 → 3.73 | 4.75 → 5.05 | 27.74 → 29.02 |
| Con Edison | Central | 37.85 → 40.39 | 22.40 → 23.90 | 13.01 → 14.10 | 16.13 → 17.28 | 105.69 → 111.10 |
| Con Edison | Ambitious | 56.78 → 60.16 | 33.94 → 35.93 | 17.92 → 19.36 | 24.52 → 26.09 | 139.53 → 146.21 |
| RG&E | Cautious | 1.53 → 1.59 | 0.95 → 0.98 | 0.46 → 0.48 | 4.46 → 4.58 | 14.17 → 14.60 |
| RG&E | Central | 3.80 → 4.56 | 2.33 → 2.78 | 1.23 → 1.56 | 10.88 → 12.17 | 37.56 → 43.88 |
| RG&E | Ambitious | 6.17 → 7.04 | 3.80 → 4.32 | 1.85 → 2.22 | 16.54 → 18.05 | 55.13 → 62.22 |
| Dominion | Cautious | 6.04 → 6.32 | 3.74 → 3.88 | 0.38 → 0.50 | 2.77 → 2.75 | 5.60 → 5.78 |
| Dominion | Central | 19.31 → 19.97 | 11.76 → 12.06 | 4.12 → 4.41 | 6.64 → 6.44 | 15.79 → 16.32 |
| Dominion | Ambitious | 47.07 → 48.34 | 28.74 → 29.18 | 11.35 → 11.89 | 15.54 → 14.82 | 36.69 → 37.94 |
| Pepco MD | Cautious | 2.29 → 2.48 | 1.46 → 1.56 | 0.03 → 0.09 | 6.65 → 6.63 | 11.75 → 12.45 |
| Pepco MD | Central | 4.35 → 4.49 | 2.73 → 2.79 | 0.43 → 0.49 | 11.01 → 10.80 | 24.31 → 25.10 |
| Pepco MD | Ambitious | 6.07 → 6.24 | 3.80 → 3.87 | 0.90 → 0.97 | 14.55 → 14.09 | 33.15 → 34.26 |

*Headlines, state-policy pace; old → new:*

| Utility | Scenario | Customer savings $B undiscounted | Customer savings $B NPV 3% | Shared savings earnings $B | Monthly saving 2035 $ | Monthly saving 2050 $ |
|---|---|---|---|---|---|---|
| Con Edison | Cautious | 14.30 → 14.95 | 8.51 → 8.90 | 4.42 → 4.70 | 5.17 → 5.47 | 31.63 → 32.81 |
| Con Edison | Central | 49.46 → 52.04 | 29.10 → 30.62 | 17.79 → 18.89 | 17.75 → 18.86 | 125.09 → 130.00 |
| Con Edison | Ambitious | 86.12 → 89.58 | 50.73 → 52.77 | 30.09 → 31.57 | 29.88 → 31.39 | 209.07 → 215.22 |
| RG&E | Cautious | 2.07 → 2.14 | 1.25 → 1.29 | 0.65 → 0.68 | 4.06 → 4.17 | 17.00 → 17.37 |
| RG&E | Central | 6.12 → 6.89 | 3.63 → 4.09 | 2.15 → 2.48 | 10.14 → 11.27 | 61.09 → 65.67 |
| RG&E | Ambitious | 9.57 → 10.48 | 5.72 → 6.27 | 3.15 → 3.55 | 16.95 → 18.30 | 86.92 → 92.22 |
| Dominion | Cautious | 6.34 → 6.62 | 3.91 → 4.06 | 0.41 → 0.53 | 2.71 → 2.70 | 5.46 → 5.63 |
| Dominion | Central | 20.26 → 20.93 | 12.31 → 12.60 | 4.33 → 4.62 | 6.49 → 6.30 | 15.53 → 16.03 |
| Dominion | Ambitious | 52.76 → 54.04 | 32.01 → 32.46 | 13.37 → 13.92 | 15.46 → 14.76 | 38.35 → 39.53 |
| Pepco MD | Cautious | 2.62 → 2.80 | 1.65 → 1.74 | 0.09 → 0.17 | 6.54 → 6.52 | 12.67 → 13.39 |
| Pepco MD | Central | 5.04 → 5.18 | 3.13 → 3.19 | 0.64 → 0.70 | 11.09 → 10.89 | 27.26 → 27.99 |
| Pepco MD | Ambitious | 7.16 → 7.33 | 4.42 → 4.49 | 1.26 → 1.33 | 14.71 → 14.27 | 39.80 → 40.81 |


- **Customer savings rise in every case**, by $0.06–3.46B. Shared savings earnings rise in every case.
- **Dominion and Pepco 2035 savings dip slightly**, by $0.01–0.72/month, because of the PJM 3-year auction lag and the 0.926 FPR. Their 2050 savings rise.
- **Model-derived BAU, Central** ($B; 2050 $/month): Con Edison 11.41 → 13.95 ($17.48 → $22.89); Dominion 12.33 → 12.95 ($9.64 → $10.15); Pepco 3.63 → 3.76 ($15.65 → $16.42); RG&E 0.70 → 1.52 (−$0.21 → $6.93).
- **2050 saving as a share of the BAU delivery bill, Central:** Con Edison 21% → 23%, Dominion 13% → 13%, Pepco 15% → 16%, RG&E 8% → 10%.
- **Unchanged:** the ROE lever (±$8.28/month for Con Edison in 2050) and the BAU.

---

## 2026-11-01: Alternative capacity formulation, avoided obligation (off by default; this commit)

**Added.**
- `capacity.formulation`: `'embedded'` (default, the current formulation, unchanged) or `'avoided_obligation'` (METHODOLOGY 3.6a). The alternative values the capacity layer as follows:
  - **(a) Contribution to peak:** the avoided obligation from the contribution to the RTO / NYCA peak. PJM FPR 0.926; NYC LCR 86.4% plus the rest of the NYCA requirement at the Rest of State price; NYCA 124.5%.
  - **(b) Accreditation by type:** PJM 2028/29 ELCC ratings; NYISO 2026-27 capacity accreditation factors; storage by duration; efficiency at 1.0 through the load forecast.
  - **(c) Coincidence:** the zone's coincident / non-coincident peak, plus `local_coincidence` for locally dispatched flexible MW.
  - **(d) Auction lag:** PJM 3 years, NYISO 1.
  - **(e) Long-run price:** the avoided price trends to the long-run net CONE by 2040.
  - **(f) Price suppression:** an off-by-default sensitivity (`suppression_enabled`), never in any scenario.
- **New inputs:** 15 capacity inputs per utility (17 for Con Edison, which adds the Rest of State tranche), each with a source, as-of date and status. They are in the assumptions register and kept out of the tornado while the formulation is `'embedded'`.
- **New output columns:** `capacity_avoided_m`, `capacity_suppression_m`, `capacity_obligation_mw`, `capacity_avoided_price_m_per_mw_yr`.
- **New table:** `engine.layers.capacity_formulation_table()`.
- **New tests** (20; 325 in total). Defaults are embedded with suppression off. With neutral settings, the new formulation reproduces the embedded results. BAU is unchanged. Also tested: the lag and obligation identities, the suppression window, and the table.

**Effect on results:** none by default. v1.0, CORRECTED, the three pins, the layer fixtures and the exports are unchanged (regenerated exports differ only in their commit metadata, so they are not recommitted).

**If switched on** (utility-forecast pace; $B undiscounted nominal, NPV 3% in 2026 $ in brackets; monthly savings $/month nominal):

| Utility | Scenario | Formulation | Capacity layer $B (NPV 3%) | Customer savings $B (NPV 3%) | Monthly saving 2035 ($) | Monthly saving 2050 ($) |
|---|---|---|---|---|---|---|
| Con Edison | Cautious | current | 1.38 (0.86) | 11.81 (7.08) | 4.75 | 27.74 |
| Con Edison | Cautious | avoided obligation | 2.29 (1.40) | 12.45 (7.46) | 5.05 | 29.02 |
| Con Edison | Central | current | 6.82 (4.23) | 37.85 (22.40) | 16.13 | 105.69 |
| Con Edison | Central | avoided obligation | 10.45 (6.37) | 40.39 (23.90) | 17.28 | 111.10 |
| Con Edison | Ambitious | current | 9.79 (6.16) | 56.78 (33.94) | 24.52 | 139.53 |
| Con Edison | Ambitious | avoided obligation | 14.61 (9.01) | 60.16 (35.93) | 26.09 | 146.21 |
| RG&E | Cautious | current | 0.04 (0.03) | 1.53 (0.95) | 4.46 | 14.17 |
| RG&E | Cautious | avoided obligation | 0.13 (0.08) | 1.59 (0.98) | 4.58 | 14.60 |
| RG&E | Central | current | 0.60 (0.37) | 3.80 (2.33) | 10.88 | 37.56 |
| RG&E | Central | avoided obligation | 1.68 (1.02) | 4.56 (2.78) | 12.17 | 43.88 |
| RG&E | Ambitious | current | 0.73 (0.46) | 6.17 (3.80) | 16.54 | 55.13 |
| RG&E | Ambitious | avoided obligation | 1.98 (1.20) | 7.04 (4.32) | 18.05 | 62.22 |
| Dominion | Cautious | current | 1.27 (0.79) | 6.04 (3.74) | 2.77 | 5.60 |
| Dominion | Cautious | avoided obligation | 1.67 (1.00) | 6.32 (3.88) | 2.75 | 5.78 |
| Dominion | Central | current | 6.30 (3.95) | 19.31 (11.76) | 6.64 | 15.79 |
| Dominion | Central | avoided obligation | 7.25 (4.37) | 19.97 (12.06) | 6.44 | 16.32 |
| Dominion | Ambitious | current | 18.66 (11.74) | 47.07 (28.74) | 15.54 | 36.69 |
| Dominion | Ambitious | avoided obligation | 20.47 (12.36) | 48.34 (29.18) | 14.82 | 37.94 |
| Pepco MD | Cautious | current | 0.59 (0.37) | 2.29 (1.46) | 6.65 | 11.75 |
| Pepco MD | Cautious | avoided obligation | 0.85 (0.51) | 2.48 (1.56) | 6.63 | 12.45 |
| Pepco MD | Central | current | 1.09 (0.69) | 4.35 (2.73) | 11.01 | 24.31 |
| Pepco MD | Central | avoided obligation | 1.29 (0.78) | 4.49 (2.79) | 10.80 | 25.10 |
| Pepco MD | Ambitious | current | 1.86 (1.18) | 6.07 (3.80) | 14.55 | 33.15 |
| Pepco MD | Ambitious | avoided obligation | 2.10 (1.28) | 6.24 (3.87) | 14.09 | 34.26 |

- **Customer savings rise everywhere:** Central +$2.5B Con Edison, +$0.8B RG&E, +$0.7B Dominion, +$0.1B Pepco.
- **Shared savings earnings rise too** (Central, $B undiscounted): Con Edison 13.01 → 14.10, RG&E 1.23 → 1.56, Dominion 4.12 → 4.41, Pepco 0.43 → 0.49.
- **PJM 2035 savings dip slightly:** the 3-year lag and the 0.926 FPR lower Dominion's and Pepco's 2035 monthly savings by $0.02–0.72; their 2050 savings are higher.
- **Price suppression (Central sensitivity):** adds $2.69B to Con Edison's customer savings and $0.95B to Dominion's.

**Calibration.**
- **Brattle New York (2040, 2024 $):** generation capacity is $2,029M a year for 8.5 GW of NYISO-coincident potential, $239/kW-yr. The new formulation gives $213 (Con Edison) and $243 (RG&E) per obligation kW, against $114 and $69 under the current formulation. The remaining gap to a pro-rata share of Brattle's total ($892M against $400M Central) is the MW of flexibility (12.4% and 20.5% of peak, against Brattle's 21% and 24%), not the price.
- **Brattle Pepco DC:** the study is distribution-only and assesses no bulk-system value, so it gives no capacity calibration point. It supports the coincidence adjustment: a winter-peaking system, with EV charging relieving summer-peaking locations.

**Docs.** METHODOLOGY 3.6a; assumptions register regenerated. The `_VERIFY` shares of measured inputs are now Con Edison 48%, Dominion 47%, Pepco 52%, RG&E 64%, updated in CLAUDE.md, README and the RG&E note.

---

## 2026-11-01: Export fast-start runs (`8756a89` script; exports and tests in this commit)

- **Added, per utility, pace and scenario:** `fast_start`, with `yearly`, `waterfall_usd_month`, `value_flows_m` and `headline`, run at the fast-start defaults (first savings year 2027; near-term ramps as in the JSON).
- **Added, per utility, pace and scenario:** `advance_fast_start`, the customer dividend advance at its enabled defaults with fast start on.
- **Added at top level, per pace:** `advance_fast_start_stress`, sized on Central and realised on Cautious, with fast start on.
- **Unchanged:** every existing field, which was checked against the previous exports with a recursive comparison, and every default.
- **New tests** (`tests/test_export.py`, 305 tests in total): each new block equals a direct `project_layers` run with those settings; the flows balance; the waterfall matches the monthly saving; and credits + financing − recoveries = the 2050 balance.

**Utility-forecast pace.** All dollar figures are undiscounted nominal unless stated.

| Utility | Central customer savings $B, off → fast start (NPV 3%, 2026 $) | Advance + fast start, Cautious: credits $M / 2050 balance $M | Stress case: credits $M / 2050 balance $M |
|---|---|---|---|
| Con Edison | 37.85 → 39.67 (23.68) | 3,601 / 0 | 2,258 / 0 |
| RG&E | 3.80 → 4.10 (2.54) | 504 / 0 | 245 / 0 |
| Dominion | 19.31 → 19.98 (12.27) | 1,902 / 0 | 1,183 / 0 |
| Pepco MD | 4.35 → 4.57 (2.90) | 751 / 0 | 1,411 / 285 |

**Effect on results:** none on defaults, v1.0, CORRECTED or the pins. Fast start brings forward savings that customers keep and that the utility shares as shared savings earnings. In the stress case, Pepco's advance still has $285M unrecovered in 2050.

---

## 2026-11-01: Fast-start results; dividend advance revised (`e7feb73`, `ea8ef0f` engine, inputs, script, docs; exports in this commit)

**Fast-start results** (utility-forecast pace).
- **"Fast start (all)":** 2027 is the first savings year.
- **"Only X":** fast start, with that component brought forward to 2027 and the other two held at their normal 2028 timing. Capacity and programs MW are held at 0 in 2027; the addressable shares follow the 2028-start ramp.
- **Common to every fast-start variant:** the core-business transfer and efficiency start in 2027.

| Utility | Scenario | Variant | Monthly residential saving 2027 / 2028 / 2029 / 2030 / 2031 ($) | Customer savings $B undiscounted (NPV 3%) |
|---|---|---|---|---|
| Con Edison | Central | off | 0.00 / 1.12 / 2.06 / 3.21 / 4.86 | 37.85 (22.40) |
| Con Edison | Central | fast start (all) | 0.73 / 1.62 / 2.74 / 4.34 / 6.51 | 39.67 (23.68) |
| Con Edison | Central | fast start: capacity only | 0.25 / 1.38 / 2.35 / 3.63 / 5.59 | 38.97 (23.19) |
| Con Edison | Central | fast start: programs MW only | 0.28 / 1.38 / 2.34 / 3.77 / 5.91 | 39.32 (23.43) |
| Con Edison | Central | fast start: addressable only | 0.28 / 1.63 / 2.75 / 4.21 / 6.20 | 39.30 (23.42) |
| Con Edison | Cautious | off | 0.00 / 0.27 / 0.57 / 0.94 / 1.45 | 11.81 (7.08) |
| Con Edison | Cautious | fast start (all) | 0.22 / 0.50 / 0.86 / 1.36 / 2.01 | 12.43 (7.52) |
| Con Edison | Cautious | fast start: capacity only | 0.13 / 0.40 / 0.70 / 1.12 / 1.75 | 12.30 (7.42) |
| Con Edison | Cautious | fast start: programs MW only | 0.11 / 0.40 / 0.70 / 1.13 / 1.77 | 12.30 (7.42) |
| Con Edison | Cautious | fast start: addressable only | 0.14 / 0.49 / 0.86 / 1.35 / 1.99 | 12.42 (7.51) |
| Dominion | Central | off | 0.00 / 0.75 / 1.45 / 2.19 / 3.00 | 19.31 (11.76) |
| Dominion | Central | fast start (all) | 0.63 / 1.30 / 2.03 / 2.82 / 3.66 | 19.98 (12.27) |
| Dominion | Central | fast start: capacity only | 0.51 / 1.27 / 1.97 / 2.73 / 3.56 | 19.82 (12.16) |
| Dominion | Central | fast start: programs MW only | 0.48 / 1.27 / 1.96 / 2.73 / 3.57 | 19.82 (12.16) |
| Dominion | Central | fast start: addressable only | 0.50 / 1.31 / 2.04 / 2.82 / 3.66 | 19.96 (12.25) |
| Dominion | Cautious | off | 0.00 / 0.32 / 0.64 / 0.98 / 1.32 | 6.04 (3.74) |
| Dominion | Cautious | fast start (all) | 0.30 / 0.61 / 0.94 / 1.28 / 1.63 | 6.29 (3.92) |
| Dominion | Cautious | fast start: capacity only | 0.29 / 0.60 / 0.91 / 1.24 / 1.59 | 6.23 (3.88) |
| Dominion | Cautious | fast start: programs MW only | 0.27 / 0.60 / 0.91 / 1.24 / 1.59 | 6.23 (3.88) |
| Dominion | Cautious | fast start: addressable only | 0.28 / 0.62 / 0.94 / 1.28 / 1.63 | 6.28 (3.92) |
| Pepco | Central | off | 0.00 / 1.12 / 2.29 / 3.56 / 4.94 | 4.35 (2.73) |
| Pepco | Central | fast start (all) | 1.02 / 2.16 / 3.40 / 4.76 / 6.23 | 4.57 (2.90) |
| Pepco | Central | fast start: capacity only | 0.95 / 2.08 / 3.27 / 4.58 / 6.03 | 4.52 (2.86) |
| Pepco | Central | fast start: programs MW only | 0.84 / 2.10 / 3.26 / 4.58 / 6.04 | 4.54 (2.87) |
| Pepco | Central | fast start: addressable only | 0.93 / 2.17 / 3.41 / 4.76 / 6.22 | 4.56 (2.89) |
| Pepco | Cautious | off | 0.00 / 0.76 / 1.56 / 2.38 / 3.23 | 2.29 (1.46) |
| Pepco | Cautious | fast start (all) | 0.73 / 1.49 / 2.29 / 3.12 / 3.98 | 2.38 (1.53) |
| Pepco | Cautious | fast start: capacity only | 0.69 / 1.44 / 2.21 / 3.02 / 3.88 | 2.36 (1.52) |
| Pepco | Cautious | fast start: programs MW only | 0.65 / 1.45 / 2.22 / 3.03 / 3.89 | 2.36 (1.52) |
| Pepco | Cautious | fast start: addressable only | 0.68 / 1.48 / 2.28 / 3.11 / 3.97 | 2.38 (1.53) |
| RG&E | Central | off | 0.00 / 0.45 / 1.11 / 1.98 / 3.27 | 3.80 (2.33) |
| RG&E | Central | fast start (all) | 0.32 / 0.98 / 1.89 / 3.05 / 4.67 | 4.10 (2.54) |
| RG&E | Central | fast start: capacity only | 0.19 / 0.62 / 1.26 / 2.19 / 3.75 | 3.97 (2.44) |
| RG&E | Central | fast start: programs MW only | 0.07 / 0.66 / 1.28 / 2.22 / 3.79 | 3.99 (2.46) |
| RG&E | Central | fast start: addressable only | 0.28 / 0.97 / 1.87 / 3.02 / 4.63 | 4.08 (2.53) |
| RG&E | Cautious | off | 0.00 / 0.22 / 0.54 / 0.94 / 1.48 | 1.53 (0.95) |
| RG&E | Cautious | fast start (all) | 0.16 / 0.47 / 0.91 / 1.44 / 2.12 | 1.67 (1.04) |
| RG&E | Cautious | fast start: capacity only | 0.11 / 0.31 / 0.61 / 1.05 / 1.70 | 1.62 (1.00) |
| RG&E | Cautious | fast start: programs MW only | 0.10 / 0.31 / 0.61 / 1.05 / 1.70 | 1.62 (1.00) |
| RG&E | Cautious | fast start: addressable only | 0.15 / 0.47 / 0.91 / 1.44 / 2.12 | 1.67 (1.04) |

- **Gains:** fast start adds $0.1–1.8B of customer savings (Con Edison Central +$1.82B, Cautious +$0.62B; Dominion +$0.67B / +$0.25B; RG&E +$0.30B / +$0.14B; Pepco +$0.22B / +$0.09B). It also creates a 2027 saving of $0.16–1.02/month where there was none.
- **Which component matters most:** bringing the addressable-share ramp forward on its own captures nearly all of the gain everywhere except Con Edison Central, where bringing programs MW forward is worth about the same ($39.32B vs $39.30B). Capacity alone captures the least.

**Dividend advance, revised** (still off by default; every current output unchanged; every non-advance export field identical):
- **`advance_recovery_source`:** `bill_savings` (default when enabled) recovers through a rider that withholds part of each year's total customer saving vs BAU; shared savings earnings are unaffected. `pool` keeps the earlier behaviour.
- **`advance_sizing_basis`:** `recoverable` (default) sizes the advance at the fraction (default 0.5) × the PV, at the financing rate, of the sizing scenario's recoverable savings. `customer_savings` keeps the earlier sizing.
- **Financing:** securitised at 4% by default; the regulatory asset (WACC, return reported separately) remains an option.
- **Bug fixed: the recovery schedule did not track paused credits.** Con Edison's pool-based run recovered nothing in 2029–2037 while the pool was positive.
  - A $7M shortfall in 2028 (the pool was $8M) paused the 2029 credit.
  - The scheduled balance still assumed that credit, so the actual balance sat below schedule and the "return to schedule" target was zero, until interest closed the gap in 2038.
  - It was neither the cap nor carry-forward. The schedule now tracks credits actually paid (k0 × the recoverable base).
- **Cap tightened:** the cap now also binds on the average residential bill, so no year's residential bill exceeds BAU. Before, with bill-savings recovery, the all-customer cap could hold while the residential bill rose above BAU in the stress case.
- **New output columns:** the monthly residential value of the credit and of the recovery.
- **Tests:** 297 in total (+24). Cautious sized and realised leaves no 2050 balance, for both sources and both financing options. The NPV identity, cap and true-up tests are kept, with residential-bill and schedule checks.
- **Updated:** METHODOLOGY 3.10a, the register (two new settings, and the fraction and financing defaults), README and CLAUDE.md.

**Advance results** (utility-forecast pace; enabled defaults):

| Utility | Case | Advance $M (PV 4%) | Credits paid $M (nominal) | Recovered $M | Unrecovered 2050 $M | Customer savings $B: with advance, net of balance / without | Monthly credit 2027–2031 ($) |
|---|---|---:|---:|---:|---:|---|---|
| Con Edison | Cautious sized and realized | 3,010 | 3,381 | 5,907 | 0 | 9.29 / 11.81 | 6.40 / 6.36 / 6.32 / 6.27 / 6.23 |
| Con Edison | Stress: Central sized, Cautious realized | 9,483 | 4,260 | 7,020 | 0 | 9.05 / 11.81 | 20.16 / 20.03 / 0.00 / 0.00 / 0.00 |
| Dominion | Cautious sized and realized | 1,607 | 1,805 | 3,022 | 0 | 4.83 / 6.04 | 4.06 / 3.97 / 3.88 / 3.79 / 3.71 |
| Dominion | Stress: Central sized, Cautious realized | 5,030 | 2,260 | 3,499 | 0 | 4.81 / 6.04 | 12.70 / 12.42 / 0.00 / 0.00 / 0.00 |
| Pepco | Cautious sized and realized | 631 | 709 | 1,144 | 0 | 1.85 / 2.29 | 12.88 / 12.83 / 12.79 / 12.74 / 12.70 |
| Pepco | Stress: Central sized, Cautious realized | 1,178 | 1,323 | 1,967 | 249 | 1.40 / 2.29 | 24.02 / 23.93 / 23.85 / 23.76 / 23.68 |
| RG&E | Cautious sized and realized | 406 | 456 | 766 | 0 | 1.22 / 1.53 | 10.06 / 9.20 / 8.57 / 8.07 / 8.14 |
| RG&E | Stress: Central sized, Cautious realized | 1,001 | 450 | 663 | 0 | 1.32 / 1.53 | 24.79 / 22.67 / 0.00 / 0.00 / 0.00 |

- **Sized on Cautious and realised Cautious, the advance clears by 2050** at every utility. Central realised gives the same credits and recoveries, because recovery follows the Cautious schedule.
- **Credits and recovery:** credits are $4–13/month a year for 2027–2031. Recovery withholds half of Cautious's recoverable savings.
- **Cost to customers:** receiving savings earlier costs customers the 4% financing. Undiscounted customer savings fall, for example Con Edison $11.81B → $9.29B; at NPV 3% the fall is smaller ($7.08B → $6.64B).
- **Stress case:**
  - The true-up pauses the credits after two years for Con Edison, Dominion and RG&E, and their balances clear.
  - Pepco's credits all pay out, and $249M is left in 2050 because the residential cap holds its bill at BAU in later years.
  - No residential bill exceeds BAU in any case.

---

## 2026-11-01: Mechanism options: fast start and customer dividend advance (`a66c089` engine, inputs, script, docs; exports in `7a2ade7`)

**What changed** (both off by default; every output unchanged with the defaults, tested; v1.0, CORRECTED and the three pins unchanged):
- **Fast start** (`mechanism.fast_start`): the first savings year becomes 2027 instead of the transition year (2028). Separate near-term ramps (2026–2030) can be set independently: `near_term_ramp_capacity`, `near_term_ramp_programs_mw` and `near_term_ramp_addressable`.
- **Customer dividend advance** (`mechanism.advance_*`):
  - a level annual bill credit from 2027, sized at a fraction (default 1.0) of the NPV of customer savings in Cautious (or Central);
  - paid over `advance_credit_years` (5, the model's choice);
  - financed at the after-tax WACC as a utility regulatory asset (return reported separately as `advance_return_m`), or securitised at 4%;
  - recovered from the positive pool before sharing, on a schedule that follows the sizing scenario's pool;
  - an annual true-up pauses the next credit when the balance is behind schedule;
  - a cap keeps customers' net saving non-negative in any year.
- **Export:**
  - `advance` per scenario and pace: yearly bills, earnings (including the advance return) and pool, with credit, recovery, financing and balance, plus a summary with the worst year against BAU, the smallest saving, and customer savings less the unrecovered balance;
  - `advance_stress` per pace: sized on Central, realised Cautious.
- **Register:** 12 new settings, and a new column giving the `_VERIFY` share of measured inputs, excluding settings: Con Edison 50%, Dominion 47%, Pepco 54%, RG&E 69%. The all-input share is now diluted to 36 / 34 / 38 / 48% by the settings each feature adds.
- **Docs:** METHODOLOGY 3.10a, README and CLAUDE.md.
- **Tests:** 273 in total (+25).
  - Defaults are identical to a JSON without the new inputs.
  - Fast start makes 2027 the first savings year, and each ramp acts on its own.
  - Credits + financing − recoveries = the 2050 balance, and at the financing rate the PV of credits equals the PV of recoveries plus that balance.
  - Size and PV of the credits; the cap; the true-up.
  - Export identities and the stress case.
- **Exports regenerated:** every existing field is identical.

**What the advance shows** (Cautious sized and realised; stress sized on Central, realised Cautious):

| Utility (utility-forecast pace) | Advance size $M (PV 3%) | Credits paid $M | Recovered $M | Balance 2050 $M | Customer savings $B / less balance | Stress: size $M | Stress: balance 2050 $M | Stress: smallest monthly saving $ (year) |
|---|---:|---:|---:|---:|---|---:|---:|---|
| Con Edison | 7,081 | 6,184 | 10,312 | 11,865 | 10.78 / -1.09 | 22,404 | 68,421 | 0.57 (2029) |
| Dominion | 3,738 | 3,265 | 1,184 | 12,535 | 8.48 / -4.05 | 11,762 | 43,727 | 0.64 (2029) |
| Pepco | 1,455 | 1,271 | 90 | 5,258 | 3.50 / -1.76 | 2,728 | 10,243 | 1.56 (2029) |
| RG&E | 945 | 826 | 1,378 | 1,542 | 1.39 / -0.15 | 2,335 | 7,011 | 0.54 (2029) |

- **At the requested default sizing, the advance cannot be repaid from the pool alone,** even when the sizing scenario comes true. The schedule needs 1.7 to 21 times the expected positive pool. Two reasons:
  - Customer savings include efficiency energy savings that customers keep outside the pool.
  - The balance accrues at the WACC (about 7%) against a 3% sizing NPV.
- **Result:** a balance remains in 2050. Net of that balance, customer savings are negative at every utility, and the stress case is several times worse.
- **The cap holds:** no year's residential bill exceeds BAU. The smallest saving comes in 2029, when the true-up pauses the credit.
- **Securitisation at 4%** roughly halves the unrecovered balance. A viable advance needs a smaller sizing fraction, sizing on the pool, cheaper financing or longer recovery.

---

## 2026-11-01: Full run block for each savings-objective level (`6a5dbd7` script; exports in `250325f`)

**What changed** (no model changes; default objective 0%; every existing export field unchanged, checked field by field):
- **New `run` key** in each `objective_sweep` entry (0 / 2.5 / 5 / 10%), with `yearly`, `waterfall_usd_month` and `value_flows_m` for that level.
  - It is built by the same `run_block()` as the top-level run, so the explorer can redraw every chart at each level.
  - The waterfall uses a copy of the utility inputs with the objective set, so its objective step reflects the level.
  - The existing `yearly` summary in each sweep entry is kept as it was.
- **Metadata:** new `objective_sweep_run_note`. Exports are about 690 KB per utility.
- **`tests/test_export.py`** (+4 tests, 248 in total):
  - the 0% block equals the top-level block exactly;
  - flows balance at every level, and the `additional_objective` source is positive exactly when the level is;
  - customer savings, earnings and the 2035 / 2050 waterfalls match each level's figures.

**Effect on results:** none.

---

## 2026-11-01: Additional savings objective layer (`7014403` engine, inputs, script, docs; exports in `29bafaf`)

**What changed** (default 0%, so all results are unchanged; v1.0, CORRECTED and the three pins unchanged):
- **New layer `objective`:** savings the utility commits to find by means the model does not specify, measured against this run's BAU (published plan by default).
  - The base is the BAU distribution revenue requirement (default), other O&M, or plan capex. The capex base flows through rate base, depreciation, property tax and return, as deferral does.
  - It ramps from 2027 over 3 years, and is persistent or fades over a set number of years.
  - It is net of a 20% cost to achieve (expensed for the capex base).
  - Net savings enter the pool, and earnings are attributed in proportion to pool contribution.
  - All inputs are settings (`forward_assumptions.layers.objective`), with scenario overrides through `levels`.
- **Outputs:**
  - a waterfall step;
  - columns `objective_level`, `objective_gross_m`, `objective_cost_to_achieve_m`, `objective_saving_m`;
  - export value-flow source `additional_objective` (carved out of deferral);
  - a policy tornado driver (low 0%, high 10%).
- **Export:**
  - `objective_sweep` (0 / 2.5 / 5 / 10%) for each utility, pace and scenario, with the same fields as `share_sweep`;
  - yearly `earnings_total_m` (equity return + shared savings earnings) and `earnings_per_rate_base`, BAU and shared savings.
- **Docs:** METHODOLOGY 3.9a (additional by assumption, no overlap test, why cost to achieve is netted off), the assumptions register (six settings; `_VERIFY` shares fall by dilution to Con Edison 39%, Dominion 37%, Pepco 41%, RG&E 52%), README and CLAUDE.md.
- **Tests:** 244 in total (+23).
  - At 0% every output is identical to the layer switched off.
  - Savings rise steadily with the objective under each base.
  - The capex base flows through rate base.
  - The fade works.
  - The export's 0% entry matches the headline exactly.
  - Flows balance with the new source.
- **Exports regenerated:** every pre-existing value is identical (checked field by field, including the tornado rows); the new fields are additions.

**Objective sweep** (customer savings $B undiscounted / shared savings earnings $B / 2050 monthly saving $/month; base = distribution revenue requirement, net of 20% cost to achieve):

| Central, utility forecast | 0% (default) | 2.5% | 5% | 10% |
|---|---|---|---|---|
| Con Edison | 37.85 / 13.01 / 105.69 | 42.28 / 14.91 / 114.48 | 46.72 / 16.81 / 123.27 | 55.59 / 20.62 / 140.85 |
| Dominion | 19.31 / 4.12 / 15.79 | 21.88 / 5.22 / 16.95 | 24.45 / 6.33 / 18.10 | 29.60 / 8.53 / 20.41 |
| Pepco | 4.35 / 0.43 / 24.31 | 4.70 / 0.58 / 26.17 | 5.05 / 0.73 / 28.03 | 5.75 / 1.03 / 31.75 |
| RG&E | 3.80 / 1.23 / 37.56 | 4.49 / 1.53 / 44.59 | 5.17 / 1.82 / 51.62 | 6.54 / 2.40 / 65.69 |

In the tornado, a 10% objective ranks first for RG&E, second for Dominion and third for Con Edison and Pepco.

---

## 2026-11-01: Utility-share sweep in the export (`5e1a2fb` script and METHODOLOGY; exports in `0b071fc`)

**What changed** (no model changes; default utility share stays 0.30; every other export output unchanged, apart from the source commit in the metadata):
- **`share_sweep` in `exports/<utility>.json`.** For each scenario and pace, the run is repeated at `utility_share` 0.20, 0.30 and 0.40 with every other input fixed. Each entry gives:
  - customer savings, undiscounted and NPV 3%;
  - shared savings earnings, undiscounted and NPV 3%;
  - the 2035 and 2050 monthly residential saving;
  - yearly customer savings, earnings and pool.
- **METHODOLOGY 3.10:** the model holds value creation constant across shares; the share only divides the pool. This is a simplification: a larger share should strengthen the incentive and raise the value created, which the model does not represent.
- **`tests/test_export.py`** (+4 tests, 221 in total):
  - the 0.30 entry matches the headline;
  - customer savings plus earnings is the same at every share in years where the pool is positive;
  - earnings rise and customer savings fall with the share.

Customer savings / shared savings earnings ($B undiscounted) / 2050 monthly saving ($/month):

| Central, utility forecast | 20% | 30% (default) | 40% |
|---|---|---|---|
| Con Edison | 42.19 / 8.67 / 110.10 | 37.85 / 13.01 / 105.69 | 33.51 / 17.35 / 101.28 |
| Dominion | 20.68 / 2.75 / 16.71 | 19.31 / 4.12 / 15.79 | 17.93 / 5.50 / 14.88 |
| Pepco | 4.50 / 0.29 / 25.44 | 4.35 / 0.43 / 24.31 | 4.21 / 0.57 / 23.19 |
| RG&E | 4.22 / 0.82 / 41.44 | 3.80 / 1.23 / 37.56 | 3.39 / 1.64 / 33.68 |

At each utility, customer savings plus earnings is the same at all three shares; the share moves value between customers and the utility.

---

## 2026-11-01: Results export for the web explorer (`dc2480a` script; exports in `edb74a8`)

**What changed** (no model changes; all existing tests unchanged):
- **`scripts/export_results.py`** writes `exports/<utility>.json` for Con Edison, RG&E, Dominion and Pepco. Each file covers every scenario (Cautious / Central / Ambitious) × electrification pace (utility forecast / state policy):
  - **Yearly, 2026–2050:** BAU and shared-savings average residential bill by category ($/month nominal); customer savings ($M); rate base, BAU and shared savings; equity return; shared savings earnings.
  - **Waterfall by layer,** 2035 and 2050 ($/month).
  - **Sankey value flows,** cumulative 2026–2050, $M undiscounted and NPV 3% (2026 $):
    - gross value by source: deferral, capacity, transmission, losses, wholesale, efficiency energy;
    - program costs as a deduction;
    - the split to residential customers, business customers (by the residential share of sales, EIA-861) and shared savings earnings.
  - **Tornado rows per pace** at Central: driver, policy or external type, low and high change in the 2035 and 2050 saving.
  - **Metadata:** source commit (`dc2480a`), date, dollar basis, pool setting, BAU basis.
- **`tests/test_export.py`** (8 tests, 217 in total) checks that the flows balance and that customer savings, NPV, earnings and the 2035 / 2050 savings match `system_summary()` and the bill differences.
- **Docs:** README, METHODOLOGY 4.6 and CLAUDE.md describe the export. Regenerate it after any model or JSON change.

**Effect on results:** none.

---

## 2026-11-01: `993f9ba` Central BAU load follows each utility's forecast; electrification pace

**What changed** (layered model only; v1.0, CORRECTED and the three pins unchanged):

1. **Central BAU load is calibrated to the forecast behind each plan.** New setting `bau_plan.electrification_pace`:
   - **`utility_forecast` (central):** electrification growth is scaled by a multiplier of 0 or more (and, if needed, baseline growth is lowered) so that the model's system peak over the plan years equals the plan's forecast (`engine.layers.calibrate_load`).
     - Con Edison 0.7%/yr: electrification × 0.32.
     - Pepco 0.33%/yr: × 0.36.
     - Dominion 1.88%/yr: × 0.47.
     - RG&E 3.03%/yr: electrification 0, baseline −1.7%/yr.
   - **`state_policy`:** the model's earlier electrification assumptions.
2. **Dominion's forecast** is now its own 2025 Company Load Forecast for the DOM LSE (2025 IRP Update, Figure 2.1.9): 18,470 MW (2026) to 19,898 MW (2030), 1.88%/yr.
   - It excludes the co-operative Residual DOM Zone (7.4%/yr), which inflates PJM's 5.4% zone forecast.
   - **Flag:** no distribution-level forecast excluding transmission-connected large loads was found (the grid utilization filing reports current loading only). The LSE forecast includes Dominion-served data centres, so it is compared with the model's system peak, which also includes all data-centre load.
3. **Scale factors.** Before (state-policy load): Con Edison 1.82, RG&E 1.69, Dominion 0.44 (against 5.4%), Pepco 2.61 at plan end. Now:
   - Con Edison and Pepco: 1.00 throughout the plan years.
   - Dominion: 0.99–1.00.
   - RG&E: 0–1.36 within the plan and 1.00 at 2031. The Gold Book large loads arrive in steps, while the plan assumption is a constant rate.
4. **New: `electrification_pace_table()`** runs every scenario under both paces and reports the additional opportunity if electrification follows state policy.
5. **Tests:** two new tests (209 in total). The BAU-queue mechanism test runs at state-policy pace; the pinned-output tests use the state-policy pace.
6. **Updated:** METHODOLOGY (2.5, 3.3a, 8, 10, glossary), README (headline table and the electrification-pace table), the assumptions register, utility notes, CLAUDE.md, notebooks and reports.

**Effect on results** (central = utility-forecast pace, before = 17894ab):

| Utility | Scenario | BAU bill 2035 / 2050, $/month | Customer savings $B undiscounted | 2035 saving $/month | 2050 saving $/month | Shared savings earnings $B |
|---|---|---|---|---|---|---|
| Con Edison | Cautious | 406 / 783 → 358 / 653 | 14.30 → **11.81** | 5.17 → 4.75 | 31.63 → **27.74** | 4.42 → 3.46 |
| Con Edison | Central | 406 / 783 → 358 / 653 | 49.46 → **37.85** | 17.75 → 16.13 | 125.09 → **105.69** | 17.79 → 13.01 |
| Con Edison | Ambitious | 406 / 783 → 358 / 653 | 86.12 → **56.78** | 29.88 → 24.52 | 209.07 → **139.53** | 30.09 → 17.92 |
| Dominion | Cautious | 232 / 317 → 241 / 334 | 5.13 → **6.04** | 2.64 → 2.77 | 4.61 → **5.60** | 0.06 → 0.38 |
| Dominion | Central | 232 / 317 → 241 / 334 | 16.40 → **19.31** | 6.19 → 6.64 | 12.59 → **15.79** | 2.68 → 4.12 |
| Dominion | Ambitious | 232 / 317 → 241 / 334 | 42.81 → **47.07** | 14.70 → 15.54 | 30.45 → **36.69** | 9.10 → 11.35 |
| Pepco | Cautious | 308 / 443 → 303 / 432 | 2.62 → **2.29** | 6.54 → 6.65 | 12.67 → **11.75** | 0.09 → 0.03 |
| Pepco | Central | 308 / 443 → 303 / 432 | 5.04 → **4.35** | 11.09 → 11.01 | 27.26 → **24.31** | 0.64 → 0.43 |
| Pepco | Ambitious | 308 / 443 → 303 / 432 | 7.16 → **6.07** | 14.71 → 14.55 | 39.80 → **33.15** | 1.26 → 0.90 |
| RG&E | Cautious | 287 / 561 → 292 / 580 | 2.07 → **1.53** | 4.06 → 4.46 | 17.00 → **14.17** | 0.65 → 0.46 |
| RG&E | Central | 287 / 561 → 292 / 580 | 6.12 → **3.80** | 10.14 → 10.88 | 61.09 → **37.56** | 2.15 → 1.23 |
| RG&E | Ambitious | 287 / 561 → 292 / 580 | 9.57 → **6.17** | 16.95 → 16.54 | 86.92 → **55.13** | 3.15 → 1.85 |

- **The opportunity on utilities' own forecasts:** Central customer savings $37.8B (Con Edison), $19.3B (Dominion), $4.4B (Pepco), $3.8B (RG&E).
- **Dominion rises,** because its own LSE forecast (1.88%) replaced PJM's zone forecast (5.4%) as the plan's assumption, so its growth capex is no longer scaled down.
- **The others fall from the state-policy figures,** because their own forecasts grow load more slowly.

**Additional opportunity if electrification follows state policy:**

| Utility | Scenario | Customer savings $B: utility forecast / state policy (additional) | NPV 3% $B | 2035 saving $/month | 2050 saving $/month | Shared savings earnings $B |
|---|---|---|---|---|---|---|
| Con Edison | Cautious | 11.81 / 14.30 (**+2.48**) | 7.08 / 8.51 | 4.75 / 5.17 | 27.74 / 31.63 | 3.46 / 4.42 |
| Con Edison | Central | 37.85 / 49.46 (**+11.61**) | 22.40 / 29.10 | 16.13 / 17.75 | 105.69 / 125.09 | 13.01 / 17.79 |
| Con Edison | Ambitious | 56.78 / 86.12 (**+29.34**) | 33.94 / 50.73 | 24.52 / 29.88 | 139.53 / 209.07 | 17.92 / 30.09 |
| Dominion | Cautious | 6.04 / 6.34 (**+0.29**) | 3.74 / 3.91 | 2.77 / 2.71 | 5.60 / 5.46 | 0.38 / 0.41 |
| Dominion | Central | 19.31 / 20.26 (**+0.95**) | 11.76 / 12.31 | 6.64 / 6.49 | 15.79 / 15.53 | 4.12 / 4.33 |
| Dominion | Ambitious | 47.07 / 52.76 (**+5.69**) | 28.74 / 32.01 | 15.54 / 15.46 | 36.69 / 38.35 | 11.35 / 13.37 |
| Pepco | Cautious | 2.29 / 2.62 (**+0.33**) | 1.46 / 1.65 | 6.65 / 6.54 | 11.75 / 12.67 | 0.03 / 0.09 |
| Pepco | Central | 4.35 / 5.04 (**+0.69**) | 2.73 / 3.13 | 11.01 / 11.09 | 24.31 / 27.26 | 0.43 / 0.64 |
| Pepco | Ambitious | 6.07 / 7.16 (**+1.08**) | 3.80 / 4.42 | 14.55 / 14.71 | 33.15 / 39.80 | 0.90 / 1.26 |
| RG&E | Cautious | 1.53 / 2.07 (**+0.53**) | 0.95 / 1.25 | 4.46 / 4.06 | 14.17 / 17.00 | 0.46 / 0.65 |
| RG&E | Central | 3.80 / 6.12 (**+2.32**) | 2.33 / 3.63 | 10.88 / 10.14 | 37.56 / 61.09 | 1.23 / 2.15 |
| RG&E | Ambitious | 6.17 / 9.57 (**+3.40**) | 3.80 / 5.72 | 16.54 / 16.95 | 55.13 / 86.92 | 1.85 / 3.15 |

- **Con Edison has the most to gain:** +$11.6B at Central, +$29.3B at Ambitious.
- **Dominion's 2050 per-customer saving is slightly lower at state-policy pace** ($15.53 vs $15.79), even though total savings rise (+$1.0B): the extra load spreads costs over more kWh.

**Tornado note.** Under the calibrated pace, Con Edison's data-centre high case (6%/yr) tops the tornado (swing $50/month in 2050). In the plan years the calibration offsets it with zero electrification and lower baseline growth, but after 2030 the extra data-centre growth carries on on top of the reduced rates. Read it as "data centres grow while the utility forecast holds".

---

## 2026-11-01: `17894ab` RG&E data centres from the Gold Book; plan growth capex linked to load

**What changed** (layered model only; v1.0, CORRECTED and the three pins unchanged):

1. **RG&E data-centre growth.** Central is now the NYISO 2026 Gold Book view for Zone B (Table I-14 large loads: +150 / 280 / 400 MW by 2028 / 2029 / 2030, then flat), allocated by RG&E's share of the Zone B peak (1,050 / 1,828 MW = 57.4%). That is +86 / 161 / 230 MW on the 300 MW starting estimate.
   - The full-zone increment is an upper bound, because Zone B also covers National Grid's Genesee territory.
   - The unsourced 5% a year is kept as the high case; low is 0%.
   - `dc_growth` can now be a rate or a {year: MW added} path (`engine.layers.dc_path`).
2. **Plan growth capex linked to load.** New setting `bau_plan.link_growth_to_load`, central on.
   - Each plan's assumed load growth is recorded in `plan_load_growth`:
     - Con Edison 0.7% a year: its 10-K forecast, used for capital planning;
     - Pepco 0.33%: Maryland Ten-Year Plan;
     - Dominion 5.4%: PJM 2026 DOM zone forecast (proxy, `_VERIFY`);
     - RG&E 3.03%: Gold Book Zone B 2026–2031 (proxy, `_VERIFY`).
   - In the plan years, the growth-driven category is scaled by (model peak_t / peak_2026 − 1) / ((1 + plan_load_growth)^t − 1). After the plan, each category is carried forward at the path's growth rate. Replacement, grid modernisation and other stay on plan.
   - `false` keeps plan capex fixed regardless of load.
   - Scale factors in the last plan year: Con Edison 1.82, RG&E 1.69, Dominion 0.44, Pepco 2.61.
3. **Tests:** two new tests (204 in total). The pinned-output tests run RG&E at its earlier 5%.
4. **Updated:** METHODOLOGY (2.5, 3.2, 3.3a, 7, 8, glossary), README, the assumptions register (`_VERIFY` shares: Con Edison 41%, Dominion 38%, Pepco 43%, RG&E 54%), utility notes, CLAUDE.md, notebooks and reports.

**RG&E's BAU uses the company's filed proposal in Case 25-E-0379 pending the final order.** Staff recommended $226.3M and $246.1M of electric capital for 2026–27 against $308.4M and $420.6M proposed; the BAU and the savings should be revisited when the order issues.

**Effect on results.** The opportunity grows where the model's load outpaces the utility's own forecast, and shrinks for Dominion:
- **Con Edison:** the model grows peak 1.26% a year against Con Edison's 0.7%, mainly through electrification, so growth-driven plan capex scales up and BAU spends more. Central customer savings $34.9B → $49.5B; 2050 saving $82.01 → $125.09/month.
- **Dominion:** PJM's 5.4% zone forecast includes transmission-connected data centres the distribution model does not carry, so BAU growth capex scales down. $18.8B → $16.4B.
- **Pepco:** $4.6B → $5.0B.
- **RG&E:** the Gold Book data-centre path alone takes it to $4.99B; with the link, $6.12B.

Arrows run before → after; for RG&E, the middle value is the Gold Book data-centre change alone:

| Utility | Scenario | BAU bill 2035 / 2050, $/month | Customer savings $B undiscounted | 2035 saving $/month | 2050 saving $/month | Shared savings earnings $B | BAU capex 2026–2050 $B |
|---|---|---|---|---|---|---|---|
| Con Edison | Cautious | 348 / 620 → 406 / 783 | 10.59 → **14.30** | 4.36 → 5.17 | 21.52 → **31.63** | 2.83 → 4.42 | 230.7 → 323.5 |
| Con Edison | Central | 348 / 620 → 406 / 783 | 34.92 → **49.46** | 14.46 → 17.75 | 82.01 → **125.09** | 11.56 → 17.79 | 230.7 → 323.5 |
| Con Edison | Ambitious | 348 / 620 → 406 / 783 | 62.33 → **86.12** | 24.50 → 29.88 | 136.44 → **209.07** | 19.89 → 30.09 | 230.7 → 323.5 |
| Dominion | Cautious | 238 / 330 → 232 / 317 | 5.94 → **5.13** | 2.69 → 2.64 | 5.18 → **4.61** | 0.23 → 0.06 | 84.9 → 61.7 |
| Dominion | Central | 238 / 330 → 232 / 317 | 18.85 → **16.40** | 6.38 → 6.19 | 14.45 → **12.59** | 3.73 → 2.68 | 84.9 → 61.7 |
| Dominion | Ambitious | 238 / 330 → 232 / 317 | 49.13 → **42.81** | 15.18 → 14.70 | 35.46 → **30.45** | 11.81 → 9.10 | 84.9 → 61.7 |
| Pepco | Cautious | 298 / 419 → 308 / 443 | 2.35 → **2.62** | 6.40 → 6.54 | 10.43 → **12.67** | 0.03 → 0.09 | 8.0 → 11.2 |
| Pepco | Central | 298 / 419 → 308 / 443 | 4.58 → **5.04** | 10.76 → 11.09 | 23.05 → **27.26** | 0.44 → 0.64 | 8.0 → 11.2 |
| Pepco | Ambitious | 298 / 419 → 308 / 443 | 6.47 → **7.16** | 14.23 → 14.71 | 32.87 → **39.80** | 0.97 → 1.26 | 8.0 → 11.2 |
| RG&E | Cautious | 278 / 424 → 267 / 507 → 287 / 561 | 1.97 → 1.86 → **2.07** | 4.18 → 3.95 → 4.06 | 12.48 → 14.71 → **17.00** | 0.60 → 0.56 → 0.65 | 35.9 → 34.0 → 40.0 |
| RG&E | Central | 278 / 424 → 267 / 507 → 287 / 561 | 5.50 → 4.99 → **6.12** | 10.24 → 9.23 → 10.14 | 39.97 → 46.02 → **61.09** | 1.88 → 1.67 → 2.15 | 35.9 → 34.0 → 40.0 |
| RG&E | Ambitious | 278 / 424 → 267 / 507 → 287 / 561 | 8.90 → 8.11 → **9.57** | 16.12 → 15.46 → 16.95 | 62.06 → 68.09 → **86.92** | 2.84 → 2.53 → 3.15 | 35.9 → 34.0 → 40.0 |

**Tornado: data-centre and baseline growth rows** (2050 saving, $/month):

| Utility | Row | Before: low / high change in 2050 saving, $/month (swing) | After: low / high (swing), rank |
|---|---|---|---|
| Con Edison | Data-centre growth | +0.0 / -19.3 (19.3) | +0.0 / +16.7 (16.7), #8 |
| Con Edison | Baseline growth | +16.4 / -11.4 (27.8) | -13.4 / +7.3 (20.7), #7 |
| Dominion | Data-centre growth | +2.9 / -3.2 (6.1) | +1.3 / -2.1 (3.3), #2 |
| Dominion | Baseline growth | +0.7 / -0.6 (1.2) | +0.1 / -0.2 (0.3), #26 |
| Pepco | Data-centre growth | +0.2 / -0.7 (0.9) | +0.0 / -0.6 (0.6), #23 |
| Pepco | Baseline growth | +1.4 / -1.1 (2.5) | -2.4 / +0.8 (3.3), #8 |
| RG&E | Data-centre growth | +21.8 / +0.0 (21.8) | -21.7 / -24.7 (3.0), #15 |
| RG&E | Baseline growth | +2.9 / -2.5 (5.4) | -2.2 / -1.4 (0.8), #33 |

With plan capex fixed, more load lowered the per-customer saving: fixed costs were spread over more kWh. Linked, more load also means more growth spending to defer, so the two effects largely offset, and the rows shrink or change sign.

Top three drivers after: Con Edison: ee_incremental_savings_pct (51.5), locational_match (47.9), reinforcement_lead_years (32.9); Dominion: ee_incremental_savings_pct (14.6), dc_growth (3.3), supply_energy_growth (3.3); Pepco: ee_incremental_savings_pct (10.2), supply_energy_growth (9.1), ee_levelised_cost_kwh (5.4); RG&E: addressable_replacement (23.6), reinforcement_lead_years (20.4), utility_share (18.7). The reinforcement lead time now ranks high for Con Edison and RG&E, because it governs how much of the growth-driven spending the network model finds deferrable.

---

## 2026-10-31: `94992aa` Verification of published-plan BAU inputs

**What changed** (layered model only; v1.0, CORRECTED and the three pins unchanged):

1. **Con Edison data-centre growth corrected:** central 0% (low 0%, high 6%), was 6% a year (unsourced).
   - Con Edison forecasts CECONY peak growth of about 0.7% a year for 2026–2030 and cites data centres only for O&R (2025 Form 10-K).
   - The NYISO 2026 Gold Book update has Zone J essentially flat (10,847 MW vs 10,824 MW); large-load growth is upstate in Zone D (+276 MW).
   - The earlier model's 6% and the 1,500 MW starting estimate are unchanged (pins).
2. **RG&E plan replaced** with its Case 25-E-0379 proposal for 2026–2031:
   - $308.4M (2026) and $420.6M (2027), as cited by Staff;
   - $5.06B 2026–2031 total from the rebuttal testimony, with 2028–2031 as an equal split;
   - net of hydro, plus common capital: $351.0M, $458.3M, then $1,091.4M a year;
   - plan growth rate beyond 2031: 0%.

   This replaces the single 2026 year and the Con Edison 7.2% proxy. Staff recommended $226.3M and $246.1M for 2026–27; the final order is pending.
3. **Pepco transmission:** Exelon publishes transmission rate base only company-wide (+15.3% a year, 2025–2029) and PJM RTEP gives projects, not a rate base path. The derived path stays central, with the range documented (below).
4. **Proxy flag:** README and METHODOLOGY now state that Dominion's and Pepco's capex category splits are New York proxies.
5. **Long-run capacity source added:** Brattle for NY DPS and NYSERDA (Jan 2025, Case 24-E-0165), as reported by Utility Dive (5 Feb 2025): avoided generation capacity cost above $200/kW-year in 2040 from NREL data. It sits alongside the NYISO market monitor and Brattle PJM CONE sources; the value is unchanged.

**Tests:** two new tests (199 in total). The pinned-output tests run Con Edison at its earlier 6% (`DATA_SINCE_7C9B`), so they still reproduce exactly.

**Effect on results** (published-plan BAU):

| Utility | Scenario | Customer savings $B undiscounted | NPV 3% | 2035 bill lower $/mo | 2050 bill lower $/mo | % of BAU delivery bill 2050 | Shared savings earnings $B | BAU bill 2050 $/mo | BAU capex 2026–2050 $B |
|---|---|---|---|---|---|---|---|---|---|
| Con Edison | Cautious | 11.13 → **10.59** | 6.69 → 6.38 | 4.03 → 4.36 | 16.87 → **21.52** | 4.8% → 4.7% | 2.82 → 2.83 | 500 → 620 | 234.6 → 230.7 |
| Con Edison | Central | 36.24 → **34.92** | 21.52 → 20.77 | 13.36 → 14.46 | 62.72 → **82.01** | 18.0% → 17.8% | 11.63 → 11.56 | 500 → 620 | 234.6 → 230.7 |
| Con Edison | Ambitious | 65.94 → **62.33** | 39.21 → 37.14 | 22.99 → 24.50 | 106.23 → **136.44** | 30.5% → 29.7% | 20.46 → 19.89 | 500 → 620 | 234.6 → 230.7 |
| RG&E | Cautious | 1.20 → **1.97** | 0.73 → 1.19 | 2.53 → 4.18 | 7.13 → **12.48** | 4.0% → 4.3% | 0.27 → 0.60 | 308 → 424 | 18.6 → 35.9 |
| RG&E | Central | 3.28 → **5.50** | 1.96 → 3.27 | 6.04 → 10.24 | 22.17 → **39.97** | 12.3% → 13.7% | 0.92 → 1.88 | 308 → 424 | 18.6 → 35.9 |
| RG&E | Ambitious | 5.69 → **8.90** | 3.41 → 5.30 | 10.22 → 16.12 | 36.52 → **62.06** | 20.3% → 21.2% | 1.47 → 2.84 | 308 → 424 | 18.6 → 35.9 |

- **Con Edison's monthly saving rises, while its system-wide savings fall slightly.**
  - With no data-centre growth, there are fewer kWh to spread the plan's fixed capex over, so the BAU bill per residential customer is higher ($620 vs $500 in 2050) and so is the saving.
  - Total avoided dollars are a little lower, because there is less load growth to defer after the taper.
  - On the model basis, Con Edison Central customer savings move from $14.4B to $12.7B.
- **RG&E's opportunity grows with its much larger filed capital programme:** BAU capex 2026–2050 is $35.9B vs $18.6B.

**Con Edison 2050 saving decomposed (Central, $82.01/month):**
- **By layer:** deferral −$83.24, capacity −$9.28, transmission −$3.85, losses −$1.27, wholesale −$0.43; offset by programs +$5.44, the mechanism (shared savings earnings) +$10.09 and load enabled +$0.54.
- **By capex category (2050 avoided capex $3.57B):** growth $2.80B (78%), replacement $0.61B (17%), grid modernisation $0.17B (5%). Cumulative 2026–2050: $32.1B, $9.0B and $2.5B.
- **Why the 2035 → 2050 jump ($14.46 → $82.01):** three effects compound. The network model's deferrable share of growth capex rises from 18% to 39% as flexible MW build up; plan capex grows from $8.1B to $14.2B a year; and avoided capex stays out of rate base, so the rate-base gap grows from $4.1B to $34.3B and the wires revenue-requirement gap from $0.5B to $4.3B a year.
- **Why data centres were the top driver in New York City:** at 6% a year from 1,500 MW, data-centre load reached about 6 GW (30% of peak) and a third of sales by 2050. That spread fixed costs and savings over many more kWh, and it lowered the deferrable share. With the corrected 0%, data-centre growth falls to fifth; the top drivers are efficiency ambition, baseline growth, locational match and electrification.

**Pepco transmission range** (BAU bill / saving in 2050, $/month):

| Path | 2050 BAU bill | 2050 saving |
|---|---:|---:|
| Exelon-wide growth | 443 | 25.79 |
| Derived path (central) | 419 | 23.05 |
| No plan (2.5% growth) | 401 | 20.92 |

**Rate-case context, updated:** Con Edison's 2050 saving is 12.0x its $6.81 increase (2035: 2.1x). RG&E's is 6.3x its approximately $6.38 increase (2035: 1.6x).

**Still to check:** RG&E's layered data-centre growth (5% a year central, unsourced). The 2026 Gold Book has Zone B falling 47 MW, and data-centre growth is RG&E's top tornado driver.

---

## 2026-10-31: `7c9b6e6` Published-plan BAU

**What changed** (layered model only; v1.0, CORRECTED and the three pins unchanged):
- **New selectable BAU basis, `bau_plan.basis`.** The default, `'published_plan'`, takes BAU distribution capex from each utility's published plan:
  - **Con Edison:** 2025 Form 10-K, CECONY electric 2026–2030.
  - **RG&E:** Five-Year Plan 2026, NYSEG/RG&E Q1 2026 capital variance report.
  - **Dominion:** Q4 2025 slides, electric distribution plus grid transformation 2026–2030.
  - **Pepco:** Exelon Q4 2025 8-K, distribution 2026–2029 x the Maryland share.

  `'model'` keeps the network-model BAU, and reproduces 23fec60 exactly (new fixture `tests/fixtures/layers_23fec60_model_bau.json`).
- **Beyond the plan:** `beyond_path` is 'continue' (plan CAGR), 'taper' (central: to load growth by `taper_year`, 2032 / 2035 / 2040) or 'policy' (high electrification).
- **Plan capex is split into categories:** growth, replacement, grid modernisation / resilience, other.
  - Con Edison and RG&E are sourced from their capital reports.
  - Dominion and Pepco are proxies (`_VERIFY`).
- **Addressable shares by category:** growth 50 / 80 / 100%, capped by the network model's deferrable share; replacement 10 / 20 / 30%; grid modernisation 0 / 5 / 10%; other 0. They ramp in over 5 years from the transition year and follow the scenario (Cautious low, Ambitious high).
- **The network model no longer generates BAU capex in this basis.** It estimates how much of the plan's growth-driven spending is deferrable.
- **Transmission:** Dominion and Pepco's transmission bill lines follow their published (Dominion) or derived (Pepco) transmission rate base per MW of peak. New York transmission is in delivery and in the plan.
- **Capacity:** the PJM 2027/28 auction price at the $333.44/MW-day cap, from 2027. A long-run capacity price path (sensitivity) uses Brattle's 2025 PJM CONE ($528/MW-day UCAP Net CONE) and the NYISO monitor's $200/kW-year, reached by 2040.
- **Tests:** five new tests (197 in total). The current-JSON 1b09e20 comparison runs on the model basis.
- **Also updated:** notebooks, reports (the settings note states the BAU basis), the assumptions register (it now includes `bau_plan`), README, METHODOLOGY.md (2.5, 3.3a, 3.6, 4.6, 7, 8, 10, glossary), utility notes and CLAUDE.md.

**Effect on results.** The opportunity is larger on published-plan BAU, because the utilities' plans spend more on the distribution network than the network model generated. Central customer savings:
- Con Edison: $36.2B (was $14.4B on model BAU);
- Dominion: $18.8B ($13.4B);
- Pepco: $4.6B ($4.0B);
- RG&E: $3.3B ($1.1B).

All undiscounted nominal. Two other effects:
- BAU bills are higher, and the 2050 saving is 12–18% of the BAU delivery bill at Central.
- Shared savings earnings rise with the pool: Con Edison $11.6B, Dominion $3.7B.

| Utility | Scenario | BAU bill 2026 → 2035 → 2050, $/month (model / plan) | Customer savings $B undiscounted (model → plan) | NPV 3% (model → plan) | 2035 bill lower, $/month | 2050 bill lower, $/month | 2050 saving, % of BAU delivery bill | Shared savings earnings $B |
|---|---|---|---|---|---|---|---|---|
| Con Edison | Cautious | 215 → 289 → 385 / 215 → 326 → 500 | 4.33 → **11.13** | 2.73 → 6.69 | 1.73 → 4.03 | 3.65 → 16.87 | 1.5% → 4.8% | 0.05 → 2.82 |
| Con Edison | Central | 215 → 289 → 385 / 215 → 326 → 500 | 14.38 → **36.24** | 8.85 → 21.52 | 6.37 → 13.36 | 16.63 → 62.72 | 7.0% → 18.0% | 2.26 → 11.63 |
| Con Edison | Ambitious | 215 → 289 → 385 / 215 → 326 → 500 | 29.75 → **65.94** | 18.27 → 39.21 | 11.41 → 22.99 | 28.26 → 106.23 | 11.8% → 30.5% | 4.95 → 20.46 |
| Dominion | Cautious | 183 → 218 → 295 / 183 → 238 → 330 | 3.58 → **5.94** | 2.30 → 3.68 | 2.21 → 2.69 | 3.16 → 5.18 | 3.1% → 4.2% | 0.01 → 0.23 |
| Dominion | Central | 183 → 218 → 295 / 183 → 238 → 330 | 13.40 → **18.85** | 8.30 → 11.50 | 5.22 → 6.38 | 9.89 → 14.45 | 9.7% → 11.8% | 1.39 → 3.73 |
| Dominion | Ambitious | 183 → 218 → 295 / 183 → 238 → 330 | 37.79 → **49.13** | 23.31 → 29.94 | 12.78 → 15.18 | 25.61 → 35.46 | 25.1% → 29.0% | 6.95 → 11.81 |
| Pepco | Cautious | 232 → 287 → 403 / 232 → 298 → 419 | 1.93 → **2.35** | 1.25 → 1.49 | 5.22 → 6.40 | 5.40 → 10.43 | 3.6% → 7.0% | 0.01 → 0.03 |
| Pepco | Central | 232 → 287 → 403 / 232 → 298 → 419 | 3.98 → **4.58** | 2.51 → 2.86 | 8.67 → 10.76 | 15.88 → 23.05 | 10.6% → 15.6% | 0.18 → 0.44 |
| Pepco | Ambitious | 232 → 287 → 403 / 232 → 298 → 419 | 5.59 → **6.47** | 3.50 → 4.03 | 11.30 → 14.23 | 23.31 → 32.87 | 15.5% → 22.2% | 0.59 → 0.97 |
| RG&E | Cautious | 159 → 191 → 236 / 159 → 220 → 308 | 0.39 → **1.20** | 0.25 → 0.73 | 0.78 → 2.53 | 1.06 → 7.13 | 1.0% → 4.0% | 0.00 → 0.27 |
| RG&E | Central | 159 → 191 → 236 / 159 → 220 → 308 | 1.15 → **3.28** | 0.71 → 1.96 | 1.96 → 6.04 | 4.44 → 22.17 | 4.0% → 12.3% | 0.01 → 0.92 |
| RG&E | Ambitious | 159 → 191 → 236 / 159 → 220 → 308 | 2.63 → **5.69** | 1.61 → 3.41 | 4.29 → 10.22 | 10.84 → 36.52 | 9.8% → 20.3% | 0.16 → 1.47 |

Delivery bill = distribution base, distribution riders and program surcharges (average residential bill).

**Sensitivities** (customer savings $B undiscounted / 2050 saving $/month / shared savings earnings $B):

| Sensitivity (Central, published-plan BAU) | Con Edison | Dominion | Pepco | RG&E |
|---|---|---|---|---|
| Central (published plan) | 36.24 / 62.72 / 11.63 | 18.85 / 14.45 / 3.73 | 4.58 / 23.05 / 0.44 | 3.28 / 22.17 / 0.92 |
| Capacity at long-run cost of new entry | 39.91 / 67.58 / 13.20 | 21.87 / 15.66 / 5.02 | 5.13 / 24.59 / 0.67 | 4.16 / 26.04 / 1.30 |
| Asset-replacement addressable 10% | 33.19 / 57.32 / 10.32 | 17.75 / 13.76 / 3.26 | 4.32 / 21.01 / 0.33 | 2.66 / 17.36 / 0.66 |
| Asset-replacement addressable 20% (central) | 36.24 / 62.72 / 11.63 | 18.85 / 14.45 / 3.73 | 4.58 / 23.05 / 0.44 | 3.28 / 22.17 / 0.92 |
| Asset-replacement addressable 30% | 39.29 / 68.12 / 12.94 | 19.95 / 15.15 / 4.20 | 4.85 / 25.09 / 0.55 | 3.89 / 26.99 / 1.19 |
| Data-centre flexibility at Ambitious | 37.24 / 65.36 / 12.06 | 19.35 / 14.93 / 3.94 | 4.59 / 23.19 / 0.45 | 3.35 / 22.95 / 0.95 |
| Combined (long-run capacity + replacement 30% + data-centre flexibility) | 43.96 / 75.61 / 14.94 | 23.48 / 16.83 / 5.71 | 5.40 / 26.77 / 0.79 | 4.85 / 31.63 / 1.59 |
| Beyond-plan path: continue | 43.51 / 85.39 / 14.75 | 17.31 / 12.94 / 3.07 | 4.26 / 19.64 / 0.30 | 3.98 / 30.67 / 1.22 |
| Beyond-plan path: taper | 36.24 / 62.72 / 11.63 | 18.85 / 14.45 / 3.73 | 4.58 / 23.05 / 0.44 | 3.28 / 22.17 / 0.92 |
| Beyond-plan path: policy | 35.78 / 62.36 / 11.44 | 19.79 / 15.24 / 4.13 | 4.78 / 24.72 / 0.52 | 3.15 / 21.30 / 0.86 |

**In context:** the saving compared with each utility's latest residential rate-case increase. The saving is nominal in its year; each increase is nominal in its rate year.

| Utility | Latest residential rate-case increase | 2035 saving, $/month (multiple) | 2050 saving, $/month (multiple) |
|---|---|---|---|
| Con Edison | $6.81/month, rate year 1 (2026), 600 kWh, Case 25-E-0072 (NYPSC rate case summary, Jan 2026) | 13.36 (2.0x) | 62.72 (9.2x) |
| Dominion | $11.24/month in 2026 (+$2.36 in 2027), 1,000 kWh, SCC PUR-2025-00058 final order (25 Nov 2025; as reported) | 6.38 (0.6x) | 14.45 (1.3x) |
| Pepco | $3.94/month, Order No. 92607 (Case 9820) | 10.76 (2.7x) | 23.05 (5.9x) |
| RG&E | temporary rates +4.0% of electric revenue (Jun 2026, Case 25-E-0379); no residential $ figure published, so 4.0% x the modelled $159.45 starting bill = $6.38/month (approximation). The request was $33.01/month at 600 kWh | 6.04 (0.9x) | 22.17 (3.5x) |

**From v1.0's $12,907 to today (Con Edison):**

| Step | Con Edison cumulative saving per residential customer, 2026–2050, $ undiscounted nominal | Change | Label |
|---|---:|---:|---|
| v1.0 as published (before commit 78f1a4f) | 12,907 | | |
| Segmented load model: data centres grown from their own MW base instead of a blended rate (78f1a4f) | 12,423 | −484 | assumption choice |
| + depreciation in the delivery revenue requirement (avoided depreciation was not counted) | 13,617 | +1,194 | error corrected |
| + revenue-requirement savings pool (v1.0 credited avoided capex and also kept it out of rate base: double count) | 9,339 | −4,278 | error corrected |
| + negative pools carried forward instead of negative utility earnings | 9,398 | +60 | assumption choice |
| + bills indexed to BAU 2026 (each case indexed to its own 2026 RR hid first-year differences) | 9,199 | −199 | error corrected |
| + capacity savings allocated by class sales share (per-customer allocation overstated the residential share) | 8,026 | −1,173 | error corrected |
| + capacity price growth at inflation instead of 3% real | 7,983 | −43 | assumption choice |
| = CORRECTED preset (earlier model) | 7,983 | | |
| Layered model, model-derived BAU, before the code fixes (50a3f96): starts from the actual line-by-line bill; explicit network capacity instead of 80% avoidance of an eligible capex share; programs paid in rates at MW x cost; efficiency; value streams; earnings recovered in rates | 3,002 | −4,981 | assumption choice (model structure) |
| + code fixes from the independent check (efficiency peak counted once in capacity; flexible connections and efficiency not double counted) | 2,544 | −458 | error corrected |
| + published-plan BAU (Con Edison's 2026–2030 capital plan, taper to load growth by 2035; 20% of replacements right-sized) | 7,824 | +5,280 | assumption choice |

The earlier-model steps are BASE vs BAU on the earlier model's 600 kWh bill; the layered steps are the Central average residential bill. NWS cost treatment and the ROE rebase flag in CORRECTED leave the result unchanged.

**Caveats and `_VERIFY` items introduced**
- RG&E publishes one plan year, so it uses Con Edison's CAGR (7.2%) as a proxy (`plan_cagr_override`).
- Dominion's and Pepco's category splits are proxies.
- Pepco's transmission rate base path is derived at the model's 3.5% decay.
- Long-run capacity: RG&E uses the New York battery Net CONE as a proxy.
- Addressable shares, beyond-plan paths and the taper year are settings.
- Con Edison's plan assumes approval of its programs; its 10-K notes that New York's Chapter 58 of 2026 adds uncertainty.

---

## 2026-10-31: `23fec60` Code fixes from the independent check

**What changed** (layered model only; v1.0, CORRECTED and the three pins unchanged):
1. **Capacity counts each efficiency MW once.** Capacity MW are now peak − MW waiting − (firm flexible MW + EE MW) with the capacity layer on, and peak − MW waiting with it off. Before, EE MW were subtracted three times with the layer on and once with it off.
   - **Dominion's demand-response MW no longer embed efficiency.** The IRP's DSM MW combine EE and DR: 341 MW in 2025 and 1,076 MW by 2030. The EE part is removed at `ee_kw_per_mwh` x the IRP's DSM energy savings (1,462 and 3,011 GWh). DR is now 181.2 MW today and 746.9 MW in 2030–2035 (2050: 1,079.3 MW; Cautious 271.8 / 362.4 MW).
   - Neither Dominion's IRP nor the SCC DSM reports give a DR-only MW figure, so the split is derived and stays `_VERIFY`.
2. **Flexible connections count once.** They count as network headroom (deferral or load enabled), and are no longer also credited as connection cost avoided by new customers.
3. **Earnings attributable is proportional to the pool.** `layer_contributions()` splits total shared savings earnings across layers in proportion to each layer's contribution to the savings pool, which is now its own column.
   - Total earnings are unchanged.
   - Programs takes a negative share, because its costs come before the savings they enable.
   - Deferral now earns a positive share (Con Edison Central $0.90B, previously zero).
4. **Efficiency is not counted as MW connected sooner.** MW connected sooner are load served above what BAU serves, per band, so efficiency is neither counted nor charged connection cost. Electrification brought forward is now the energy of the MW connected sooner.
5. **The `'capex'` pool basis is removed from the layered model.** The `pool_basis` argument and the `customer_credit_m` column are gone, and any JSON value other than `'revenue_requirement'` raises an error. The earlier model's `SAVINGS_POOL_BASIS` is unchanged.
6. **Six inputs relabelled `setting`,** as their sources say: `transition_year`, `existing_capitalised`, `uplift_mode`, `customer_funded_share`, `pool_basis`, `enable_share`, in all four utilities. The `_VERIFY` shares are now Con Edison 46%, Dominion 43%, Pepco 49%, RG&E 58%.
7. **Pepco's capacity layer now starts from its carve-out price:** the 2026/27 BRA, $329.17/MW-day = $0.12015M per MW-year (was $0.1217M, 2027/28). `shared/capacity_markets/PJM.json` and the earlier model are unchanged.

**Tests.** Eight new tests, one per fix, plus one for the Dominion DR derivation (177 in total):
- The headroom test is tightened: MW connected sooner ≤ load-enabled headroom.
- The ebb0c04 and 1b09e20 fixture tests now compare BAU exactly, and every shared-savings column except those the fixes change on purpose: capacity, bills, RR, earnings, connection cost avoided, MW connected sooner.
- With the current JSON they also skip Dominion's shared-savings case and Pepco's capacity columns (this commit's data changes).
- The pinned fixture files are unchanged.

**Also updated:** notebooks and reports regenerated; the assumptions register; the README table; METHODOLOGY.md (3.4, 3.5, 3.6, 3.10, 4.5, 6, 8, 10.2, glossary); utility notes; CLAUDE.md.

**Effect on results.** The opportunity remains substantial: Central customer savings of $14.4B (Con Edison), $13.4B (Dominion), $4.0B (Pepco) and $1.1B (RG&E), undiscounted nominal, with Ambitious up to $29.8B, $37.8B, $5.6B and $2.6B. Most of the reduction is the capacity fix.
- **Dominion:** of its −$3.65B Central change, −$3.03B is the engine fixes and −$0.62B the DR data change.
- **Pepco:** the price alignment is −$0.01B; the rest is the engine fixes.
- **Shared savings earnings** fall more in proportion than customer savings: the removed capacity overcount had been inflating the pool, and carry-forward absorbs more of the smaller pool in early years.
- **Unchanged:** wires capex avoided, Upgrade Delay avoided and flexible MW, except at Dominion, where the smaller BAU demand-response base slightly lowers Central and raises Ambitious incremental MW.
- **Access:** connection cost avoided falls by over 90% (flexible connections and efficiency no longer counted there), and MW connected sooner roughly halve.

| Measure (Central; Cautious–Ambitious in brackets) | Con Edison | Dominion | Pepco | RG&E |
|---|---|---|---|---|
| Customer savings, $B undiscounted | 16.58 (5.41–34.49) → **14.38** (4.33–29.75) | 17.05 (5.65–44.24) → **13.40** (3.58–37.79) | 4.67 (2.46–6.46) → **3.98** (1.93–5.59) | 1.27 (0.47–2.89) → **1.15** (0.39–2.63) |
| Customer savings, $B NPV 3% (2026 $) | 10.22 (3.39–21.21) → **8.85** (2.73–18.27) | 10.55 (3.56–27.29) → **8.30** (2.30–23.31) | 2.93 (1.57–4.05) → **2.51** (1.25–3.50) | 0.78 (0.29–1.78) → **0.71** (0.25–1.61) |
| Bill $/month lower, 2035 | 7.71 (2.33–14.31) → **6.37** (1.73–11.41) | 5.96 (2.55–14.04) → **5.22** (2.21–12.78) | 9.52 (5.73–12.37) → **8.67** (5.22–11.30) | 2.22 (0.95–4.85) → **1.96** (0.78–4.29) |
| Bill $/month lower, 2050 | 19.18 (4.84–33.74) → **16.63** (3.65–28.26) | 11.36 (4.09–28.08) → **9.89** (3.16–25.61) | 17.55 (7.35–25.43) → **15.88** (5.40–23.31) | 4.92 (1.39–11.88) → **4.44** (1.06–10.84) |
| Cumulative saving per customer, $ undiscounted | 3,002 (796–5,404) → **2,544** (586–4,421) | 1,992 (784–4,837) → **1,738** (635–4,403) | 3,229 (1,629–4,402) → **2,935** (1,342–4,029) | 797 (268–1,849) → **711** (211–1,663) |
| Shared savings earnings, $B undiscounted | 3.21 (0.37–6.98) → **2.26** (0.05–4.95) | 2.96 (0.17–9.72) → **1.39** (0.01–6.95) | 0.48 (0.07–0.96) → **0.18** (0.01–0.59) | 0.06 (0.00–0.27) → **0.01** (0.00–0.16) |
| Capacity cost avoided, $B undiscounted | 10.22 (2.90–17.13) → **7.07** (1.50–10.36) | 11.46 (3.64–28.35) → **6.38** (1.33–18.98) | 2.10 (1.20–3.16) → **1.12** (0.61–1.91) | 0.80 (0.13–1.15) → **0.62** (0.05–0.76) |
| Wires capex avoided, $B undiscounted | 6.25 (1.59–10.68) → **6.25** (1.59–10.68) | 3.80 (0.97–9.70) → **3.57** (0.93–9.81) | 0.38 (0.17–0.73) → **0.38** (0.17–0.73) | 0.34 (0.05–0.52) → **0.34** (0.05–0.52) |
| New flexible MW, 2050 | 3,576 (466–3,729) → **3,576** (466–3,729) | 2,863 (341–6,854) → **2,547** (181–7,014) | 327 (169–660) → **327** (169–660) | 545 (7–545) → **545** (7–545) |
| Upgrade Delay avoided, MW-years | 178 (31–215) → **178** (31–215) | 501 (41–635) → **482** (32–637) | 36 (11–49) → **36** (11–49) | 24 (1–26) → **24** (1–26) |
| MW connected sooner, peak year | 15.6 (2.0–22.3) → **7.5** (0.2–14.7) | 29.5 (3.1–38.2) → **7.7** (0.1–28.7) | 3.4 (1.1–6.2) → **1.4** (0.1–3.4) | 1.8 (0.1–1.9) → **1.2** (0.0–1.3) |
| Connection cost avoided, $M undiscounted | 705 (9–1,687) → **32** (1–62) | 656 (6–1,562) → **15** (0–55) | 51 (3–121) → **3** (0–8) | 46 (0–110) → **2** (0–2) |

All $ nominal. Bills are the average residential bill, $/month; the Upgrade Delay figures are MW-years 2026–2050.

---

## 2026-10-31: `50a3f96` Documentation and methodology pass

**What changed**
- `docs/METHODOLOGY.md`: the full methodology of the layered model, for policy readers, with technical subsections:
  - purpose and framing;
  - structure and scenarios;
  - each layer (calculation, inputs, interactions, double counting, limitations);
  - outputs;
  - dollar bases;
  - data and status;
  - configuration;
  - validation;
  - the relationship to v1.0 and CORRECTED;
  - limitations and open questions;
  - a glossary.
- **Assumptions register:** `scripts/build_assumptions_register.py` generates `docs/assumptions_register.csv` (one row per input per utility) and `docs/ASSUMPTIONS.md` (status counts by utility and layer, then the inputs). The new `tests/test_assumptions_register.py` fails if either file is out of date with the JSON, or if a layered input lacks a valid status.
- **Per-utility data notes:** `docs/utilities/{ConEd,RGE,Dominion_VA,Pepco_MD}.md`.
- **HTML reports:** the layered section now opens with a methodology note. It links to `docs/METHODOLOGY.md` and `docs/ASSUMPTIONS.md` and states the scenario, dollar basis and savings-pool setting used, plus any notebook network override. A stale sentence saying the sub-band was off in Cautious and Ambitious is corrected. Reports regenerated.
- **Docstrings:** every public function in `engine/layers.py`, `engine/markets.py` and `engine/report.py` now states its inputs, outputs and units. The stale header comment in `engine/layers.py` (wholesale energy and ROE listed as disabled hooks) is updated.
- **Notebooks (text only):**
  - Section 13 text now matches METHODOLOGY.md.
  - The Section 10 caveats are scoped to the earlier model and point to METHODOLOGY.md for the layered model.
  - The time-value caveat now notes that NPVs are reported.
  - The stray "Section 11: Future Work" heading is renamed "Future Work".
  - The verification-count sentences in the Virginia and Maryland title cells no longer quote a stale number.
  - The New York Section 6 cumulative grid-spend figures are corrected to the computed values.
  - The Maryland Section 2 pointer is corrected to Section 12a.
- **README:** links to the new documents. Dominion's `_VERIFY` share is 44%. The register counts the capacity carve-out, which the earlier 43% left out.
- **CHANGELOG.md** (this file).
- **`.gitignore`:** `docs/` is narrowed to `docs/*.png`, so the new documents are tracked. The legacy chart images stay untracked.

**Effect on results:** none. No engine logic, default or input changed. Every test passes, including the three pins, and the regenerated notebooks give identical numeric outputs.

**Found, not changed in that commit** (each would change results): fixed in the next commit, "Code fixes from the independent check".

**Independent check.** A separate agent compared METHODOLOGY.md with the code. Its findings, and how each was resolved, are listed under [Independent documentation check](#independent-documentation-check-2026-10-31) at the end of this file.

---

## 2026-10-31: `cf28849` Consolidation: README and CLAUDE.md rewritten; label-only housekeeping

**What changed**
- **README** rewritten around the layered model, opportunity first. Stale $12,907 / $52B figures removed.
- **CLAUDE.md** brought up to date.
- **Virginia notebook:** the verification table and the Section 2, 6, 9 and 9c text now describe Dominion.
- **Chart labels:**
  - Chart 6 threshold computed;
  - Chart 11 per-utility starting bill;
  - Chart 12 shading from FREEZE_PLUS, with a per-utility file name.
- **Con Edison:** the MFC note rechecked.

**Effect on results:** none. Notebook numeric outputs were identical.

## 2026-10-31: `af4583b` Layer engine: sub-band in every scenario; wholesale, transmission, losses and ROE layers

**What changed**
- The constrained sub-band is on in Cautious and Ambitious as well as Central.
- New layers:
  - wholesale energy (load shifting; PJM 2025 spreads, NYISO event-hours);
  - avoided transmission (BCA handbook marginal costs; PJM network service rates);
  - avoided distribution losses (utility loss rates, RAP multipliers);
  - an ROE lever, outside the pool.
- New `system_summary()` lines and `layer_contributions()`.

**Effect on results:** layered-model results rose in every scenario, from the value-stream layers and the sub-band in Cautious and Ambitious. The earlier model and the pins were unchanged. With the sub-band and new layers off, the 1b09e20 fixture still reproduces.

## 2026-10-31: `7fa9e30` Layer engine: sub-band on in Central; Upgrade Delay for Interconnection

**What changed**
- The constrained sub-band is on in Central for all four utilities.
- In constrained areas, the Upgrade Delay for Interconnection replaces the BAU queue:
  - delays for ordinary and large loads (Con Edison E-Mobility Interconnection Guide; Dominion PUR-2026-00011);
  - backlog clearance;
  - build-rate priority.
- The delay is measured per request year. Columns renamed: `waiting_mw` → `upgrade_wait_mw`, `delay_mw_yr_avoided` → `upgrade_delay_mw_yr_avoided`.

**Effect on results:** layered Central results changed (waiting load and the delay now appear in BAU). Cautious and Ambitious were unchanged. The earlier model and the pins were unchanged.

## 2026-10-31: `52f948a` Layer engine: network block, constrained sub-band, headroom sweep

**What changed**
- `forward_assumptions['network']` holds every headroom input, with an override order.
- Constrained sub-band (off by default at this commit); flexibility targeting.
- `headroom_sweep()` and `system_summary()`.

**Effect on results:** none at defaults. The 1b09e20 outputs reproduce exactly (fixture test).

## 2026-10-31: `1b09e20` Layer engine: loading bands, access block, MW ramp limits, efficiency re-sourced

**What changed**
- Network loading bands from Dominion's grid utilization filing (a proxy elsewhere).
- Access block, kept separate from the bill.
- MW ramp limits from Pepco direct load control history.
- Pepco demand response start: 247 MW.
- `ee_kw_per_mwh` from the EmPOWER 2024 evaluation; savings rates re-sourced for Pepco and Dominion.

**Effect on results:** layered-model results changed (bands, ramp limits, efficiency inputs). One band reproduces ebb0c04 exactly. The earlier model and the pins were unchanged.

## 2026-10-31: `ebb0c04` Layer engine: explicit network capacity, load-enabled layer, utility-specific MW, report section

**What changed**
- Explicit firm network capacity with reinforcement lead time and build rate.
- The load-enabled layer replaces the utilisation layer (which double counted with deferral).
- One use per MW of headroom.
- Flexible connections; utility-specific flexible MW paths.
- A layered section in the HTML reports.

**Effect on results:** layered-model results changed. The earlier model and the pins were unchanged.

## 2026-10-31: `1666535` Layer engine: link program spend to MW delivered; add EE, scenarios, value stack

**What changed**
- Program spend is now incremental MW x cost per kW-year plus efficiency, replacing a spend multiple.
- Average residential bill measure; Cautious / Central / Ambitious scenarios.
- Value stack and the cost at which flexibility pays for itself.
- Electrification split 80% EVs / 20% buildings.
- RG&E capacity at NYISO Rest of State (layered model only).

**Effect on results:** layered-model results changed. The earlier model and the pins were unchanged.

## 2026-10-31: `eb2c94d` Add layer engine (engine/layers.py), forward assumptions and Section 13

**What changed**
- New additive layered model.
- `forward_assumptions` added to each utility JSON.
- Section 13 added to each state notebook.

**Effect on results:** new layered results. Existing outputs were unchanged.

## 2026-10-31: `19a6cf7` Add starting-point bill breakdown (data only) and validation script

**What changed**
- `starting_bill` added to each utility JSON.
- `scripts/check_starting_bill.py`.

**Effect on results:** none (data only at this commit).

## 2026-10-31: `2d70a86` Refresh notebook outputs (outputs only, no code changes)

**Effect on results:** none. Saved outputs now match the code at e247fb4.

## 2026-10-30: `e247fb4` Use JSON NWS shares; add class allocation and inflation-linked capacity to CORRECTED

**What changed**
- **Bug fix:** `project()` uses a utility JSON's NWS eligible-capex shares when present.
- `CAPACITY_SAVINGS_ALLOCATION` option.
- CORRECTED adds sales-share allocation and inflation-linked capacity growth.

**Effect on results:**
- Dominion's default BASE saving changed from $12,371 to $11,641 per customer (undiscounted nominal), and its pin was updated to $11,640.53.
- New York and Pepco defaults were unchanged.
- CORRECTED outputs changed.

## 2026-10-30: `8379716` Add Pepco Maryland (Case 9820) via modular engine; PJM capacity file

**What changed**
- Pepco Maryland added: JSON, notebook, calibration worksheet.
- `shared/capacity_markets/PJM.json`.
- Engine options (EV territory share, data-centre step, per-utility capacity growth, pass-through share), all defaulting to existing behaviour.

**Effect on results:**
- New Pepco results, pinned at $1,725.09 per customer.
- New York and Virginia outputs were identical.

## 2026-10-30: `d10f329` Add savings-pool basis, correction flags, CORRECTED preset and ROE sweep

**What changed**
- `SAVINGS_POOL_BASIS`.
- Correction flags and the CORRECTED preset (not the default).
- `ROE_OVERRIDE` and the ROE sweep; `equity_earnings_m`.
- Con Edison BASE pin.

**Effect on results:** none at defaults. Text outputs and reports were identical.

---

## Independent documentation check (2026-10-31)

A separate agent that had not seen this work read `docs/METHODOLOGY.md` alongside `engine/layers.py`, `engine/model.py`, `engine/report.py`, the utility JSON and `tests/test_layers.py`. It found 29 items. It confirmed that the bands, both planners, the served-load rule, the rider, the RR build-up, the ROE lever, the value layers, the scenario levels and every quoted input value match the code.

Every documentation item was fixed in METHODOLOGY.md, without code changes. Items where the code itself looks wrong were documented and left unchanged, because fixing them would change results.

**Code looks wrong (documented, not changed in 50a3f96; F1 and F3–F8 fixed in the next commit, F2 kept by design):**

| # | Finding | Resolution |
|---|---|---|
| F1 | "Earnings attributable" depends on layer order. Carry-forward gives programs, deferral and load enabled zero, and Con Edison attributes $1.95B to capacity | METHODOLOGY 3.10 and 10.2, report caption, CLAUDE.md open item |
| F2 | Load enabled is a small net cost system-wide (Central: Con Edison −$65M, Dominion −$156M) | Documented as intended (the benefit is in the access block): METHODOLOGY 3.5 |
| F3 | Flexible-connection MW are deferral headroom and also, in full, connection cost avoided. They are about 90% of that measure ($705M vs $67M without, Con Edison) | METHODOLOGY 4.5 and 10.2, CLAUDE.md open item. Presentation only |
| F4 | Efficiency in waiting bands counts as MW connected sooner and attracts connection capex | METHODOLOGY 3.5, 4.5 and 10.2, CLAUDE.md. Small |
| F5 | The efficiency capacity triple count (found in this pass) also raises the pool, earnings and the capacity bill line. The share is 14–25% of customer savings, not 19–25% (RG&E 14%) | METHODOLOGY 3.6 and 10.2 corrected |
| F6 | The `'capex'` pool basis (unused) gives customers the capacity and value streams about 1.7 times over | METHODOLOGY 3.10 and 10.2 |
| F7 | Six inputs are tagged `sourced` or `_VERIFY` although their sources say "Setting" | METHODOLOGY 10.2, CLAUDE.md. JSON not changed (it would change status counts) |
| F8 | Pepco's carve-out (2026/27) and capacity layer (2027/28) use different year-zero prices | METHODOLOGY 3.6, Pepco note |

**Documentation disagreed with the code (fixed in METHODOLOGY.md):**

| # | Fix |
|---|---|
| F9 | Customer savings has three parts; the ROE change is inside delivery and shown for information (4.2) |
| F10 | MW connected sooner is the sum over bands of max(0, BAU − SS) (4.5, glossary) |
| F11 | Dominion's ordinary-load delay is a proxy too (3.3) |
| F12 | Override order: `network=` > `overrides=` (7) |
| F13 | The `'capex'` formula includes the value streams (3.10) |
| F14 | `flex_pays_cost` targets are alternative modes, on the per-customer average bill (4.3) |
| F15 | A constrained area is the sub-band with the delay inputs set (3.3, glossary) |
| F16 | Seven test descriptions corrected to what each test checks (8) |

**Calculations not documented (now documented in METHODOLOGY.md):**

| # | Now documented |
|---|---|
| F17 | New load in a constrained area waits until capacity passes existing load (3.3) |
| F18 | Waiting MW are converted to unsold GWh at the system load factor (3.3) |
| F19 | Flexibility targeting rule (3.5) |
| F20 | Delay cohort edge cases (3.3) |
| F21 | Connection capex is charged only above the running maximum; O&M on the stock (3.5) |
| F22 | `spend0` for per-month lines (3.4) |
| F23 | Starting adjustments are volumetric by default (3.1) |
| F24 | Generated bands centre on the explicit mean when `mean_utilisation` is null (3.3) |
| F25 | Everything the programs level moves in a scenario (2.4) |
| F26 | Behaviour with system needs off (3.2) |
| F27 | Value layers need programs active; their firm MW include efficiency (3.7) |
| F28 | Why the loss peak value uses the full multiplier (3.9) |
| F29 | Conditions for the 2026 RR match (4.1) |
