# Job2 P5/P7 redesign candidate and availability matrix

Task: `JOB2-ROADMAP-CONTINUATION-P5P7-POOL-REDESIGN-THROUGH-G-20260919`

Evidence class: `AVAILABILITY_ONLY / NON_FORMAL / NOT_PIT_CERTIFICATION / NOT_PERFORMANCE`

## Fixed interface

P5 remains broad Taiwan listed/OTC corporate fundamental, earnings,
cash-return, and demand deterioration, with budget 12. P7 remains Taiwan
market valuation, leverage, concentration/crowding, and speculative
participation fragility, with budget 8. P1-P4/P6, PoolRisk, CoverageFactor,
StressBreadth, G states, thresholds, caps, and Recovery Wave 2 are untouched.

## Candidate composition

| Pool | Candidate | Weight | Construct and direction | Source and availability | Status / redundancy disposition | Old/new mapping |
| --- | --- | ---: | --- | --- | --- | --- |
| P5 | `P5R.1_REPORTED_REVENUE_DETERIORATION_BREADTH` | 4.8 | `100 * eligible issuers with monthly YoY revenue < 0 / eligible issuers`; higher is riskier; monthly release-held value | Official MOPS SII+OTC four-lane archived monthly tables; 2017-2025 108 months; M+1/10 after close then next Taiwan open | Selected for availability simulation only. Two 2026-08 snapshots normalize identically, but historic publication-vintage proof and the source/PIT promotion record remain pending. | Replaces old P5.1 only as an explicit redesigned construct: wider source-chain record and weight; not an exact recovery. |
| P5 | `P5R.2_PROFIT_AND_CASH_RETURN_DETERIORATION_BREADTH` | 4.0 | Filing-period breadth of operating-profit deterioration and adverse operating-cash conversion; higher is riskier | MOPS financial-report family; quarterly/annual; actual filing time required | Retained candidate, not in simulation. Historic filing version, field, universe, and available-at mapping have not been established. | Combines the old profitability/cash-return intent without claiming recovery of P5.3/P5.8. |
| P5 | `P5R.3_CORPORATE_DEMAND_DIVERGENCE` | 3.2 | Issuer revenue deterioration distinct from P6 aggregate export momentum; higher is riskier | Requires a source family with issuer-level or sector-level corporate-demand evidence distinct from P6 | Retained research slot, not in simulation. Direct reuse of P6 total exports is rejected as cross-pool duplication. | Does not recover old P5.5/P5.6. |
| P7 | `P7R.1_MARGIN_FINANCING_LEVEL` | 3.2 | Expanding PIT percentile of the official aggregate margin-financing balance level; higher is riskier | Existing official TWSE `MI_MARGN` reconstruction: 2018-04-24 through 2024-07-11, next Taiwan session | Selected for availability simulation only. It uses the certified source lineage already used by P2.5 but needs a separate P7 level-transform replay and explicit cross-pool non-redundancy check. P2.5's deleveraging velocity remains unchanged. | Replaces old P7.5 with a level construct; same raw source is not an assertion of exact recovery. |
| P7 | `P7R.2_CROSS_MARKET_VALUATION_LEVEL` | 3.2 | Cross-market TWSE+TPEx valuation level after matched-universe aggregation; higher valuation is riskier | Official `BWIBBU_d` plus TPEx dated valuation panels; daily release-held | Retained candidate, not in simulation. Repeated same-date payloads are stable, but matched universe/weights/revision/available-at evidence is incomplete. | Replaces old P7.1/P7.2 only through a new documented aggregate, not a silent proxy. |
| P7 | `P7R.3_SPECULATIVE_PARTICIPATION_INTENSITY` | 1.6 | Broad turnover / margin-participation intensity relative to PIT history; higher is riskier | Needs matched TWSE+TPEx turnover scope and lifecycle treatment | Retained candidate, not in simulation. It must not reuse P3 liquidity/flow semantics. | Does not recover old P7.7/P7.9. |

The compositions exactly exhaust P5=12 and P7=8. The selected availability
slots intentionally equal the Candidate-B 40% floors (4.8 and 3.2); under the
unchanged CoverageFactor these are degraded-information contributions, not
full-coverage claims and cannot alone support a Red/single-pool collapse.

## Repeated-source evidence

- P5R.1: the two official MOPS 2026-08 snapshots retained at
  `DATA/raw/forward_pit/SRC_TWG_P5_1_MOPS_CROSS_MARKET/` have different raw
  HTML hashes, but all four parser-normalized panels have identical row counts
  and content hashes. This establishes parsing reproducibility, not a historic
  release vintage.
- P7R.2: the repeated official 2026-09-18 TWSE/TPEx valuation bundle has
  identical payload hashes. It remains a source-chain observation only.
- P7R.1 draws only on the existing P2.5 official source interval. Its proposed
  P7 level transform has not yet been materialized.

## Availability simulation

The simulation starts from the existing 2,194-row daily research ledger and
changes only coverage: P5R.1 is 0.4 from `2017-02-10`; P7R.1 is 0.4 from
`2018-04-24` through `2024-07-11`. It then invokes the unchanged JOB2A4
Candidate-B readiness evaluator.

| Result | Value |
| --- | --- |
| Decision dates | 2,194 |
| Row-ready dates | 781 |
| Longest contiguous row-ready run | 781 |
| Interval >=252 | yes |
| Complete years with P5/P7 breadth | 2018, 2019, 2020, 2021, 2022, 2023 |
| Availability-only evaluator result | `formal_release: true` |

This last value means only that the selected, unchanged **coverage predicate**
would be satisfied if both candidate sources became eligible. It is explicitly
not a trust promotion, not PIT certification, not a risk/value computation,
not a G-state replay, not a formal G ledger, and not a Job2 Block-B--G
authorization.

## Artifact integrity

| Artifact | SHA-256 |
| --- | --- |
| `availability_coverage.csv` | `5F732B5BC66D0AF4AABE1975F94FC71C8721E45A70A2270E01D71F5F5AB218DB` |
| `candidate_b_row_readiness.csv` | `CD3E48709B9EFC40CF2E26916DB59D5B4BBDF2E2A1EA920F75099EE9F0E61E48` |
| `candidate_b_year_readiness.csv` | `D1DF30315BFDE37FBB540898310A20E5A5207B9E026AC72D948FC1B53C20E4D3` |
| `candidate_b_readiness.json` | `280BDA82E660BEF47661A59088C5AC0E396742F5C3F3EBB6446F861E758B092B` |
