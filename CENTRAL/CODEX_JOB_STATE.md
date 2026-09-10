status: READY
task_id: JOB1-RESIDUAL-V2-COVERAGE-20260910-02
input_path: CENTRAL/CODEX_INPUT.md
input_hash_or_blob: a9d7006e359fb8069a8ce4bde0a5f9074c5dfe14
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Job State

Status: `READY_AFTER_LOCAL_PULL`

Active task: consume the tracked `DATA/Download/` ingress package, canonicalize/delete it before substantive Job 1 work, integrate the combined 154 residual intervals, and rerun the protected 3,766,335-row coverage audit.

Required ingress files:
- `DATA/Download/job1_industry_residual_124_rebuilt_chain_v2.csv`
- `DATA/Download/job1_industry_residual_8476_patch.csv`

Ingress gate must yield exactly 124 residual codes / 154 intervals and leave `DATA/Download/` empty before main Job work.

Completion gate:
- `missing_historical_tradable_security_date_industry = 0`
- `unmapped_codes = []`

If non-zero, remain BLOCKED and report exact residual code/date/market/reason. Do not enter Job 2 or touch 2026 holdout outcomes.
