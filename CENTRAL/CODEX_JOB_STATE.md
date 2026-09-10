status: READY
task_id: JOB1-CORE-TRADE-VALIDATION-PLUS-DOJOB-20260910-06
input_path: CENTRAL/CODEX_INPUT.md
input_hash_or_blob: 987f3e5ea26666b3282628c1bfac04865c723863
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Job State

Status: `READY_FOR_MANUAL_CODEX_EXECUTION`

Execution order:
1. optimize and verify `do job` manual workflow
2. then execute Job 1 Monster50 core trade validation

`do job` target behavior:
- pull `main` with `git pull --ff-only origin main`
- inspect pre/post-pull changed paths
- dispatch-only => validate and auto execute
- dispatch + `DATA/Download/**` => run ingress gate, clear Download, then auto execute
- any other changed paths => STOP and require user confirmation
- dirty tree / ff-only failure / dispatch mismatch / ingress failure => STOP
- watcher optional; `do job` must work without watcher

Job 1 validation must output expectancy/trade, density, high-upside capture, concentration/outlier dependence, robustness, and the independent trade ledger for 2017-2025 only.

Do not enter Job 2. Do not use 2026 outcomes.

End state must be one of:
- `JOB_1_CORE_TRADE_VALIDATION_READY_FOR_USER_DECISION`
- `JOB_1_CORE_TRADE_VALIDATION_BLOCKED`
