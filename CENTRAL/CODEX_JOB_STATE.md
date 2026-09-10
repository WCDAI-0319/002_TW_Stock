status: READY
task_id: JOB1-RESIDUAL-V2-COVERAGE-20260910-03
input_path: CENTRAL/CODEX_INPUT.md
input_hash_or_blob: 8db09a17607ab957efbf29f56b39a45b9a89bb44
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Job State

Status: `READY_FOR_MANUAL_CODEX_EXECUTION`

Active task: process the tracked `DATA/Download/` ingress first, canonicalize/delete it before substantive Job 1 work, integrate the combined 154 residual intervals, and rerun the protected 3,766,335-row coverage audit.

Required ingress files:
- `DATA/Download/job1_industry_residual_124_rebuilt_chain_v2.csv`
- `DATA/Download/job1_industry_residual_8476_patch.csv`

Ingress gate must yield exactly 124 residual codes / 154 intervals and leave `DATA/Download/` empty before main Job work.

Completion gate:
- `missing_historical_tradable_security_date_industry = 0`
- `unmapped_codes = []`

If non-zero, remain BLOCKED and report exact residual code/date/market/reason. Do not enter Job 2 or touch 2026 holdout outcomes.
