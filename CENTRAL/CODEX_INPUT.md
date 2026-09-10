status: READY
watcher_execution: MANUAL
task_id: JOB1-RESIDUAL-V2-COVERAGE-20260910-03
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input

## Job 1 — consume residual chain v2 and rerun full coverage

### Hard pre-job ingress gate
Before any substantive Job 1 work, process `DATA/Download/` first.

Required ingress files:
- `DATA/Download/job1_industry_residual_124_rebuilt_chain_v2.csv`
- `DATA/Download/job1_industry_residual_8476_patch.csv`

The first file contains 151 residual intervals; the second restores the 3 omitted `8476` intervals. Validate that the combined package yields exactly:
- 124 residual codes
- 154 dated intervals
- no invalid date ranges
- no internal lifecycle gaps
- no same-code+market overlaps

Then, before main Job execution:
1. validate/merge the ingress package;
2. materialize/move the combined data to the correct canonical Job 1 location;
3. preserve required source/evidence/provenance fields;
4. repair all active references so nothing depends on `DATA/Download/...`;
5. delete both consumed Download ingress files;
6. verify `DATA/Download/` is empty.

Do not start the coverage rerun until this ingress gate passes. This ordering prevents ghost references to transient Download paths.

### Objective
Use the canonicalized combined v2 residual lifecycle-aware industry chain to extend/patch the current Job 1 dated industry intervals, then rerun the existing coverage audit against the protected 3,766,335-row 2017-2025 presence dataset.

### Important context
The prior `104582 missing / 120 codes` result is stale relative to this v2 input.

Critical correction included in v2:
- `1752` is continuous TPEX during the required window. Reject the prior erroneous 2022 termination/transfer interpretation.

Other previously unresolved lifecycle cases are resolved in v2:
- `3452`: TPEX for the required presence window through 2020-01-10
- `6873`: TWSE Innovation Board from 2023-03-06; later Main Board transfer remains TWSE
- `8462`: TPEX through 2019-03-14, TWSE from 2019-03-15
- `8913`: TPEX tradable through 2020-01-13
- `8476`: three dated intervals supplied in the companion patch file and must be merged before canonicalization

### Source rule
Do NOT treat historical-date TWSE/TPEx category-query snapshots as PIT industry truth. Run One already found retroactive category contamination.

Preserve dated market lifecycle, valid_from/valid_to, industry transitions, source/evidence fields, and fail closed on any real conflict.

Do not use present-day/static industry backfill.

### Required work
1. Complete the Download ingress gate above.
2. Integrate the canonicalized 154 residual intervals into the current Job 1 materialized interval set without duplicate/overlapping `(code, market, date)` coverage.
3. Rerun the protected 3,766,335-row presence coverage audit.
4. If any residual remains, output exact `code + date range + expected market + reason`; do not invent data.
5. Run relevant Job 1 materializer/coverage tests.
6. Verify `DATA/Download/` is empty again before checkpoint/push.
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
- no unresolved source conflict
- relevant tests pass
- `DATA/Download/` empty
- 2026 holdout untouched

If non-zero, remain BLOCKED and report exact residuals. Do not reopen broad historical-source research unless a residual proves the v2 chain is insufficient.

### Output
Report concisely:
- ingress files found/validated/consumed
- canonical destination created/updated
- confirmation `DATA/Download/` is empty
- final interval count
- tests run/pass count
- final `missing_historical_tradable_security_date_industry`
- final `unmapped_codes`
- exact residuals if non-zero

Do not advance beyond Job 1 without user approval.
