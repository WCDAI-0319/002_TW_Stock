status: READY
task_id: JOB1-RESIDUAL-V2-COVERAGE-20260910-04
input_path: CENTRAL/CODEX_INPUT.md
input_hash_or_blob: 7ff5ecc55d35a635d6944ada4cd7e59db428bba6
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Job State

Status: `READY_FOR_PREFLIGHT_AFTER_LOCAL_PULL`

Active task: validate the 8 segmented DATA/Download ingress CSV files, require exactly 124 residual codes / 154 dated intervals, canonicalize and clear Download, then rerun the protected 3,766,335-row Job 1 industry coverage audit.

Completion gate:
- `missing_historical_tradable_security_date_industry = 0`
- `unmapped_codes = []`

Do not execute if ingress parsing/count/interval validation fails. Do not enter Job 2 or touch 2026 holdout outcomes.
