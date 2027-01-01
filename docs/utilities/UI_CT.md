# United Illuminating: data notes

*Key `UI_CT`; notebook `GridDividend_Connecticut.ipynb`; data `utilities/UI_CT.json` and `utilities/UI_CT_lookback.json`. As of 2 November 2026.*

Every input with its value, source and status is in [../ASSUMPTIONS.md](../ASSUMPTIONS.md); the method is in [../METHODOLOGY.md](../METHODOLOGY.md).

## Starting point

**About UI.** UI serves about 347,000 customers in 17 towns in southwestern Connecticut (New Haven, Bridgeport). It is an Avangrid subsidiary (Iberdrola) and a transmission owner as well as a distribution company.

**Rates in force: Docket 24-10-04.**
- **Final decision** (28 October 2025), for the rate year 1 November 2025 - 31 October 2026:
  - UI asked for $490.28M (+$105.42M, 27.4%) on the existing $384.865M, at a 10.5% ROE;
  - PURA approved $450.79M at an allowed 9.45%, cut by 20 bp to 9.25% for performance and management issues;
  - about +$9.99/month at 750 kWh.
- **Reconsideration** (3 March 2026): revenue requirement $452,845,438 (+$67,980,438). It removed two ROE reductions, 10 bp (Inglis / English Station remediation) and 5 bp (DER platform / water-heater rental directives).
- Derived ROE 9.40% (`_VERIFY` against the decision text). Some penalties remain in litigation.

**Previous case: Docket 22-08-08** (25 August 2023):
- asked $91.055M / $20.120M / $19.466M at a 10.20% ROE;
- granted one year, +$22.957M (revenue requirement $384.865M), at 9.10% less 47 bp;
- about $222.4M of capital additions not allowed to earn a return.

UI's appeal failed (March 2025). UI then cut $70M of capital and roughly halved its capital budget.

UI has **no ESI tracker and no CTA rate**.

**System figures:**

| Field | Value | Status / notes |
|---|---|---|
| Rate base | $1,321.2M | Docket 24-10-04 Proposed Final Decision (10 Sep 2025), Table 2: Rate Year average rate base. The final and reconsideration figures were not located (`_VERIFY`). Form 1 functional basis: $1,430M |
| ROE / equity | 9.40% / 50% | Derived (9.45% − 20 bp + 15 bp removed on reconsideration; the OCC statement gives no ROE figure) / proposed decision Table 28 (50/50, cost of debt 4.739%; UI asked for 54%) |
| Annual capex | $69.6M | Derived: Form 1 2025 distribution additions proxy (2022-2025: $155M, $127M, $86M, $70M) |
| Total revenue | $1,105.4M | Derived: EIA-861 2025 retail revenue |
| Delivery share | 0.4097 | Derived: $452.8M / $1,105.4M |
| Customers | 348,263 | EIA-861 2025 (314,909 residential) |
| Peak | 1,272 MW | Derived: UI 2025 Loads and Resources, 1,257 MW (2025) × 1.0117 |
| Energy | 4,875 GWh | EIA-861 2025 retail sales |
| Property tax | 2.05% | Derived: Form 1 2025 |

**Reconciliation flag.** With the proposed decision's rate base, recalibrated other O&M is about 62% of the delivery revenue requirement, above the 50% plausibility bound. RG&E and Dominion carry the same flag. The flag stays.
- The decision's own rate base is lower than the Form 1 value, so a low rate base is not the explanation.
- More likely, the $452.8M revenue requirement includes amortisations and recoveries that the model treats as other O&M.
- The final decision's revenue requirement detail would settle it.

**Residential bill.** Rate R with Standard Service at 700 kWh/month. PURA's UI decision quotes 750 kWh; 700 kWh keeps the Connecticut pair comparable. Total $183.88/month (nominal):

| Category | $/month | Main lines |
|---|---:|---|
| Distribution base | 92.45 | Customer charge $13.02; distribution 11.3469¢/kWh |
| Distribution riders | −2.22 | RDM −0.3178¢ |
| Program surcharges | −24.10 | NBFMCC −2.8278¢ and SBC −1.3147¢ (credits); RE investment 0.1¢; **core:** C&LM + CAM 0.6¢ (`_VERIFY`) |
| Supply energy | 78.36 | Generation Service Charge 11.95¢ net of the capacity carve-out |
| Capacity | 5.29 | Carved out: FCA 17 |
| Transmission | 34.11 | TAC 4.8722¢/kWh |
| Taxes and fees | 0.00 | |

**Public benefits from May 2027:** central share 0.192, which returns only the bonded amount (1.43¢/kWh); low 0, high 1. See the CL&P notes.

**Published check.** OCC (1 May 2026) puts the May 2026 RAM at about −$34.15/month at 700 kWh (−13.8%), and May plus July together at about −$50 (−18%). The OCC's statement that UI's public benefits fall to "about 1.3 cent" a credit does not reconcile with the listed UI lines (−4.04¢ before C&LM), so it is not used as a check. The public-benefits credit returns to 3.3¢ from May 2027, as for CL&P.

## Key sources

- **Bill:** OCC bill page, OCC RAM FAQ and the OCC Standard Service advisory (22 May 2026). uinet.com, which hosts the Rate R tariff, did not respond in this build.
- **Rate cases:** PURA 24-10-04 release (28 October 2025); OCC statement on the reconsideration (3 March 2026); Docket 22-08-08 summary.
- **Finances:** FERC Form 1 2021 and 2025 via PUDL (respondent 299). UI's Q1 2026 unaudited statements: capex $59.8M (Q1 2025 $84.1M).
- **Load:** UI *2025 Report on Loads and Resources* (28 February 2025):
  - normal-weather summer peak 1,257 MW (2025) to 1,395 MW (2034), 1.17% a year (UI states 1.23%);
  - sales 4,923 to 5,873 GWh.

  The growth is from EVs and heat pumps. Peak fell 7.7% over 2015-2024. Large loads are included but not quantified.
- **Efficiency:** EIA-861 2025, 33,200 MWh first-year savings (0.68% of sales), at $0.128 per lifetime kWh (the Cautious level). Central is $0.056 (`_VERIFY`; see the CL&P notes). 2026 forecast benefit-cost ratios (EEB cost-effectiveness deck, 13 May 2026): UI CTET 2.95 / TRC 2.53.
- **Demand response today:** 10.1 MW (EIA-861 2025).
- **Programs, Central:**
  - demand response: the C&LM Plan statewide target × 0.21 = 49.4 MW;
  - storage: Energy Storage Solutions is BAU (121.8 MW by 2030 = 580 × 0.21, in the NBFMCC). Shared savings adds 10% of BAU peak × 0.2 (28 MW by 2035), costed at $308/kW-yr from the ESS incentives.
- **Transmission:**
  - UI customers pay the pooled RNS rate, so the transmission path is scaled to the 2026 RNS forecast. CL&P now uses the same basis. UI's own additions ($212M, $164M on a $1.1B base) would grow the line about 13% a year. BAU TAC line: $34.11 (2026), $40.84 (2030), $69.92 (2050) a month.
  - (a) share 0.050, scaled by the 12CP factor (0.25 / 0.5 / 1.0), reported separately: Central $0.29B undiscounted.
- **Losses:** 2.86% (requirements 5,068 GWh vs sales 4,923 GWh, 2025).

## Published-plan BAU

- **Distribution capex:** no UI plan was located. The 2025 Form 1 additions proxy ($69.6M), grown at inflation: $71.3M to $78.7M over 2026-2030 (`_VERIFY`). This is a low path, after the capital cut.
- **Category split:** RG&E proxy (also an Avangrid company; `_VERIFY`).
- **Load the plan assumes:** 1.17% a year of peak growth.

## The earnings opportunity at UI

| | Cautious | Central | Ambitious |
|---|---:|---:|---:|
| Monthly saving 2035 / 2050 | 0.33 / 0.34 | 1.25 / 3.41 | 3.15 / 10.43 |
| Customer savings 2026–50, $B undiscounted (NPV 3%) | 0.11 (0.07) | 0.47 (0.30) | 1.34 (0.83) |
| Shared savings earnings, $B undiscounted | 0.05 | 0.20 | 0.57 |

**Efficiency energy in the pool opens the opportunity.** Before 30 December 2026 the pool carried the cost of efficiency and not the energy it saves. It was negative in almost every year, and UI earned nothing at Cautious or Central. With both in the pool (METHODOLOGY 3.9b), the pool is positive from 2028 and Central earnings are $0.20B (undiscounted nominal).

- Of the gross value at Central, $0.71B is efficiency energy, $0.36B delivery and $0.28B capacity. Program costs take off $0.74B.
- **At Cautious the residential bill is about 1 cent a month above BAU in 2041–2043**, and below it in every other year from 2028. Total customer savings stay positive.
- **Storage:** shared savings pays only for storage above the ESS programme (28 MW by 2035), at the ESS incentive level ($308/kW-yr).

Conditions that would make it larger:
- a capital plan with more growth-driven work (peak grows 1.17% a year, while the plan path is about $70–80M a year);
- cheaper flexibility than the ESS incentive levels;
- efficiency delivered at the national cost.

## Look-back

- **Bill by category, January 2022 (OCC) → 2026, at 700 kWh, $/month:**
  - distribution base +$18.32 (distribution charge +$18.14, customer charge +$0.18);
  - decoupling −$2.22;
  - transmission +$11.18;
  - supply including capacity +$8.94;
  - public benefits $19.36 → −$24.10, or +$16.01 → −$28.30 excluding C&LM;
  - total $191.13 → $183.88.
- **Revenue-requirement bridge ($M):** capital +12; base-rate operating +122 (customer accounts and uncollectibles); programme O&M (account 908) +3; 2026 step +68.

## Utility-specific vs borrowed

As for CL&P (see [Eversource_CT.md](Eversource_CT.md)). UI-specific:
- the bill and rate cases;
- Form 1;
- load;
- efficiency;
- demand response today;
- losses.

UI borrows the Pepco upgrade-cost range and has no large-load segment.

## Main `_VERIFY` gaps to close

The tornado ranks these by how much they move the 2050 saving:
1. **Efficiency savings above BAU** and the **efficiency cost**.
2. **Supply, transmission and program-surcharge growth.**
3. **The final Docket 24-10-04 rate base** (the proposed decision's is used) and a UI distribution capital plan.
5. **Network loading and connection timelines:** the UI hosting-capacity map; UI's flexible-interconnection proposal.

## Notes

- **Winter peaking, the temporary public-benefits credit and the PBR framework** apply as for CL&P.
- **Look-back:** the $222.4M of capital excluded from return in 2023 (largely allowed in 2025) sits inside the Form 1 capital-driven bridge. The bridge cannot separate it.
