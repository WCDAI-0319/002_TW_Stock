status: READY
task_id: JOB1-DENSITY-AUDIT-AND-TUNE-20260910-08
input_path: CENTRAL/CODEX_INPUT.md
input_hash_or_blob: 8fa3e5f750d43dc7a187970fa930a526c4e5c941
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Job State

Status: `READY_FOR_MANUAL_CODEX_EXECUTION`

Mission: audit why Job 1 produces ~1,000+ independent trades/year, compute the missing final performance/robustness metrics from canonical ledgers, and tune BOTH retained lanes for lower redundant signal density without importing Job 2 portfolio logic.

Lane semantics:
- Monster50 = primary/core lane, retain and tune
- Rapid20 = independent secondary lane, retain and tune
- do not merge them

First output must distinguish independent-ledger accounting from genuinely excessive signal frequency and quantify same-code overlap/repeat contribution.

Then produce density-vs-quality Pareto candidates and end at:
`JOB_1_TUNED_CANDIDATES_READY_FOR_USER_DECISION`

Do not enter Job 2. Do not use 2026 outcomes.
