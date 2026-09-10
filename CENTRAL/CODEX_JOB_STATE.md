status: COMPLETED
task_id: JOB1-RUN1-FORENSIC-PERFORMANCE-COMPARISON-20260910-10
input_path: CENTRAL/CODEX_INPUT.md
input_hash_or_blob: f34327f76f9984b7f55522eb264e8b39c9b90307
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Job State

Status: `JOB_1_RUN1_FORENSIC_READY_FOR_USER_DECISION`

Completed task: forensic comparison of Run One Monster50-style performance against current Run Two Job 1 baseline/finalists before any further tuning.

Required focus:
1. Read Run One root `C:\Users\User\Desktop\OPEN_AI\飆股` as STRICTLY READ ONLY.
2. Recover actual Run One per-trade / MFE / accepted-trade / portfolio metrics and their exact semantics.
3. Explain why remembered Run One returns may exceed current Run Two ~1.5-2.5% mean realized return/trade.
4. Test semantic differences: MFE vs realized, winner/accepted filtering, overlap, Select/Entry universe, exit rules, price convention, portfolio/NAV metrics, period/cohort.
5. Build an apples-to-apples bridge where possible.
6. Return up to 5 PIT-safe `SAFE_TO_RETEST` ideas; do not execute another tuning sweep yet.

Current Run Two executable semantics remain one active position per code. All 9,410 trigger signals remain preserved; 6,282 active-position repeated triggers remain future Job 2 evidence.

Do not use 2026 outcomes. Do not start Job 2, Crash/TW-G, sizing, allocation, compounding, or add/reduce-position logic.

Required output:
`RESULTS/JOB_1_RUN1_FORENSIC_PERFORMANCE_COMPARISON_20260910.md`

End state exactly one of:
- `JOB_1_RUN1_FORENSIC_READY_FOR_USER_DECISION`
- `JOB_1_RUN1_FORENSIC_BLOCKED`

Final state: `JOB_1_RUN1_FORENSIC_READY_FOR_USER_DECISION`. The report at `RESULTS/JOB_1_RUN1_FORENSIC_PERFORMANCE_COMPARISON_20260910.md` records verified performance semantics, the apples-to-apples bridge, and non-promoted safe concepts. No Job 2 work is authorized.
