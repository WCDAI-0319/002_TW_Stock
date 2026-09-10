status: READY
watcher_execution: MANUAL
task_id: JOB1-RESIDUAL-V2-COVERAGE-20260910-02
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input

## Job 1 — consume residual chain v2 and rerun full coverage

### Objective
Consume the user-supplied residual lifecycle-aware industry file:

`DATA/download/job1_industry_residual_124_rebuilt_chain_v2.csv`

Use it to extend/patch the current Job 1 dated industry intervals, then rerun the existing coverage audit against the protected 3,766,335-row 2017-2025 presence dataset.

### Important context
The prior `104582 missing / 120 codes` result is stale relative to this v2 input.

The v2 file has already passed structural precheck:
- 124 residual codes represented
- 154 dated intervals
- 0 invalid date ranges
- 0 internal lifecycle gaps
- 0 start-coverage anomalies
- 0 same-code+market overlaps

Critical correction included in v2:
- `1752` is continuous TPEX during the required window. Reject the prior erroneous 2022 termination/transfer interpretation.

Other previously unresolved lifecycle cases are explicitly resolved in v2:
- `3452`: TPEX for the required presence window through 2020-01-10
- `6873`: TWSE Innovation Board from 2023-03-06; later Main Board transfer remains TWSE
- `8462`: TPEX through 2019-03-14, TWSE from 2019-03-15
- `8913`: TPEX tradable through 2020-01-13

### Source rule
Do NOT treat historical-date TWSE/TPEx category-query snapshots as PIT industry truth. Run One already found retroactive category contamination.

Preserve dated market lifecycle, valid_from/valid_to, industry transitions, source/evidence fields, and fail closed on any real conflict.

Do not use present-day/static industry backfill.

### Required work
1. Verify `DATA/download/job1_industry_residual_124_rebuilt_chain_v2.csv` exists and parse it.
2. Validate its schema and interval consistency before integration.
3. Integrate these residual intervals into the current Job 1 materialized interval set without creating duplicate/overlapping `(code, market, date)` coverage.
4. Rerun the existing protected 3,766,335-row presence coverage audit.
5. If any residual remains, output exact `code + date range + expected market + reason`; do not invent data.
6. Run the relevant Job 1 materializer/coverage tests.
7. Do not enter Job 2 and do not use 2026 holdout outcomes.

### Completion gate
Required for DONE:

`missing_historical_tradable_security_date_industry = 0`

and

`unmapped_codes = []`

Also require:
- no lifecycle overlap
- no uncovered tradable-date gap
- no silent static/current industry backfill
- 2026 holdout untouched
- relevant tests pass

If the result is non-zero, remain BLOCKED and report the exact remaining residuals. Do not reopen broad historical-source research unless a residual proves the v2 chain is insufficient.

### Output
Report concisely:
- whether the v2 file was found and consumed
- final interval count
- tests run/pass count
- final `missing_historical_tradable_security_date_industry`
- final `unmapped_codes`
- exact residuals if non-zero

Do not advance beyond Job 1 without user approval.
