status: READY
task_id: JOB1-CORE-TRADE-VALIDATION-20260910-05
input_path: CENTRAL/CODEX_INPUT.md
input_hash_or_blob: 1ce72dbad19419f61dde93750b1b0bafa1bb12f9
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Job State

Status: `READY_FOR_MANUAL_CODEX_EXECUTION`

Active task: complete the actual Job 1 Monster50 core trade validation after industry-data prerequisite closure.

Required pipeline:
`Universe -> Select -> Entry -> Profit -> Exit -> Independent Trade Ledger`

Decision package must cover net expectancy/trade, median, win rate, Profit Factor, yearly density, high-upside capture (+10/+20/+30/+50), concentration/outlier dependence, yearly stability, holding/execution diagnostics, and fair incumbent comparison where reproducible.

Do not enter Job 2. Do not use 2026 outcomes.

End state must be one of:
- `JOB_1_CORE_TRADE_VALIDATION_READY_FOR_USER_DECISION`
- `JOB_1_CORE_TRADE_VALIDATION_BLOCKED`
