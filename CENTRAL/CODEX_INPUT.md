status: COMPLETE
watcher_execution: MANUAL
task_id: JOB1-RESIDUAL-V2-COVERAGE-20260910-04
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input

Execution result: `JOB1-RESIDUAL-V2-COVERAGE-20260910-04` completed. The canonical residual chain covers the protected 2017-2025 presence dataset with `missing_historical_tradable_security_date_industry = 0` and `unmapped_codes = []`. No follow-on Job is authorized by this record.

## Job 1 — residual v2 segmented ingress + full coverage rerun

### Hard pre-job ingress gate
Before any substantive Job 1 work, process `DATA/Download/` first.

Required ingress files:
- `DATA/Download/job1_residual_v2_part01.csv`
- `DATA/Download/job1_residual_v2_part02.csv`
- `DATA/Download/job1_residual_v2_part03.csv`
- `DATA/Download/job1_residual_v2_part04.csv`
- `DATA/Download/job1_residual_v2_part05.csv`
- `DATA/Download/job1_residual_v2_part06.csv`
- `DATA/Download/job1_residual_v2_part07.csv`
- `DATA/Download/job1_residual_v2_part08.csv`

Do not use the superseded malformed single-file ingress or old 8476 patch; both were removed from main.

Preflight requirements:
1. Parse every part with a standard CSV parser; every row must have exactly the 12 header fields.
2. Concatenate the 8 parts, preserving all rows.
3. Validate combined package exactly:
   - 124 residual codes
   - 154 dated intervals
   - 0 invalid date ranges
   - 0 internal lifecycle gaps within each expected listing lifecycle
   - 0 same-code+market overlaps
4. If any check fails, stop BLOCKED and report exact file/row/reason. Do not execute main Job work.

If preflight passes, before main Job execution:
1. materialize/merge the combined ingress into the correct canonical Job 1 data location;
2. map compact source refs (`JOB1_EVENTS_AUDITED`, `JOB1_LISTING_INITIAL`, `TWSE_OFFICIAL_DELIST`, `TWSE_OFFICIAL_LISTING`, `TPEX_OFFICIAL_LIFECYCLE`) back to the existing canonical evidence tables/official provenance already in repo;
3. preserve evidence_grade and dated lifecycle semantics;
4. repair all active references so no formal artifact depends on `DATA/Download/...`;
5. delete all 8 consumed ingress files;
6. verify `DATA/Download/` is empty;
7. only then begin substantive Job 1 coverage work.

### Objective
Use the canonicalized 154 residual intervals to patch/extend the current Job 1 dated industry materialization and rerun the protected 3,766,335-row 2017-2025 presence coverage audit.

Important corrections already encoded:
- `1752`: continuous TPEX in the required window; reject prior erroneous 2022 termination/transfer interpretation.
- `3452`: TPEX for required presence through 2020-01-10.
- `6873`: TWSE Innovation Board from 2023-03-06; later Main Board move remains TWSE.
- `8462`: TPEX through 2019-03-14, TWSE from 2019-03-15.
- `8913`: TPEX tradable through 2020-01-13.
- `8476`: full three-interval chain is included in part08.

### Source/PIT rule
Do NOT treat historical-date TWSE/TPEx category-query snapshots as PIT industry truth. Do not static-backfill present-day industry. Preserve dated market lifecycle and audited industry event transitions. Fail closed on real conflicts.

### Completion gate
DONE requires all of:
- `missing_historical_tradable_security_date_industry = 0`
- `unmapped_codes = []`
- no lifecycle overlap
- no uncovered tradable-date gap
- no silent current/static industry backfill
- no unresolved source conflict
- relevant tests pass
- `DATA/Download/` empty
- 2026 holdout untouched

If non-zero, remain BLOCKED and report exact `code + date_range + expected_market + failure_class + reason` only. Do not enter Job 2.

### Output
Report concisely:
- 8 ingress files parsed successfully or exact failure
- combined code/interval counts
- canonical destination
- Download empty confirmation
- tests run/pass count
- final interval count
- final missing metric
- final unmapped_codes
- exact residuals if non-zero
