status: BLOCKED
task_id: JOB1-CORE-TRADE-VALIDATION-PLUS-DOJOB-20260910-06
input_path: CENTRAL/CODEX_INPUT.md
input_hash_or_blob: 5dea7ef63a336cee1411df8b770d5e2fe3edd2e2
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Job State

Status: `JOB_1_CORE_TRADE_VALIDATION_BLOCKED`

Completed Part A: manual `do job` preflight helper is available at `tools/do_job_preflight.ps1`.

Part B blocker: the current dependency manifest requires PIT-certified full-period market/0050, dated industry features, corporate-action price convention, and a resolved fresh Select/Entry generator. None is currently eligible for a formal independent trade ledger; D31/D36 remains diagnostic-only.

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
