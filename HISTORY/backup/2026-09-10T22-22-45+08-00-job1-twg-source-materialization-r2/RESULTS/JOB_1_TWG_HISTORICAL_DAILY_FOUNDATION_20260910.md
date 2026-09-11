# Job 1 TW-G Historical Daily Foundation

Status: `TW_G_HISTORICAL_DAILY_FOUNDATION_BLOCKED`

## Result

The approved TW-G formula/state architecture is now executable and deterministically replayable, but the historical source foundation is not operationally complete. The output covers 2,194 Taiwan decision dates from 2017-01-03 through 2025-12-31. Every formal G state and cap is fail-closed `NA` because no pool/date reaches 40% valid-weight coverage.

## Completed Work

- Consumed all `DATA/Download/` ingress before implementation and moved the exact contract to `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md`.
- Canonicalized `CA_CENSORED_RESEARCH_ALLOWED__FORMAL_FREEZE_BLOCKED` in the Monster50 CA authority without making CA status a TW-G input.
- Implemented and unit-tested the current 0.70/0.30 pool aggregation, valid-weight renormalization, coverage factors/confidence, PIT mid-rank percentiles, Yellow, Orange A/B/C, Pressure, Pressure Red, Cross-Pool Fast Red A/B, single-pool catastrophic/persistence, P1-P3 coupling, and Recovery gates.
- Implemented decision-time as-of joins and hard rejection of alpha/PnL/MFE/MAE/future-label/year-identity inputs.
- Materialized daily ledger, source certification matrix, date/pool coverage, intermediate pool/state panel, failure/NA ledger, yearly coverage summary, source manifest, and deterministic replay record.

## Source And Coverage Result

| Pool | Materialized sensors | Maximum valid-weight coverage | Operational dates |
| --- | --- | ---: | ---: |
| P1 | none | 0% | 0 |
| P2 | P2.1, P2.2 | 30% | 0 |
| P3 | none | 0% | 0 |
| P4 | P4.2, P4.5 | 25% | 0 |
| P5 | none | 0% | 0 |
| P6 | none | 0% | 0 |
| P7 | none | 0% | 0 |

The certification matrix contains 69 sensors: 4 `PIT_CERTIFIED_MATERIALIZED`, 1 `NA_FORMULA_AMBIGUOUS` (P4.3), and 64 `NA_SOURCE_OR_PIT_NOT_MATERIALIZED`. P2 begins at 10% after warm-up and reaches 30% during 2024; P4 reaches 25% after warm-up in 2018. Exact pool/year values are in `coverage_summary_by_pool_year.csv`.

## State Result

- Formal state rows: 2,194 `NA`; 0 Green, Yellow, Orange, or Red.
- Formal cap rows: 2,194 `NA`.
- Recovery Wave 1/2 rows: 2,194 `NA` because P1 coverage is 0%; the recovery logic is implemented and tested but cannot be historically evaluated from the accepted source subset.
- Non-live route evidence: 5 Orange B velocity observations and 33 Orange C single-extreme observations.
- Red routes: 0.

Route evidence does not override global readiness. This prevents a low-coverage warning from being misrepresented as a certified live G state.

## Determinism And PIT

Two complete materializations produced identical canonical hashes. Daily ledger hash: `e7131d23ea6a7607935d5bb9cc153d7e6d96edc3b031ce0f30c08a513279e294`.

The 2025-12-31 observations whose conservative availability falls in 2026 are excluded from the 2017-2025 decision horizon. No 2026 strategy outcome, alpha outcome, realized PnL, MFE/MAE, future label, branch result, accepted-trade result, or calendar-year identity enters the engine.

## Remaining Blocker

Formal TW-G use requires an additional exact-source/PIT materialization package sufficient to reach operational pool coverage. P4.3 also requires exact approved blend coefficients. Until those issues are resolved and reviewed, Job 1 G conditioning remains blocked.

## Verification

Final focused/full-suite counts and Rule Audit status are recorded in `RESULTS/JOB_1_TWG_HISTORICAL_DAILY_FOUNDATION_RULE_AUDIT_20260910.md`.

No Monster50 D23/Select tuning, Rapid20 research, Job 2, allocation/sizing/NAV, or 2026 outcome work was performed. Run One remained read only.
