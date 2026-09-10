status: READY
task_id: JOB1-TWG-AUTHORITY-AND-DAILY-CONDITIONING-20260910-13
input_path: CENTRAL/CODEX_INPUT.md
input_hash_or_blob: 7390d9de49732350b7d4acf48520450403bb9b02
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Job State

Status: `READY_FOR_MANUAL_CODEX_EXECUTION`

Active task: recover the latest user-approved TW-G authority and, only if exact authority plus PIT-safe source coverage are sufficient, materialize the 2017-2025 daily G conditioning ledger.

Primary direction:
- calendar-year regime partitions are superseded by daily G conditioning for Job 1 research;
- G remains frozen/exogenous and must not consume alpha outcomes;
- latest authority must use the later-generation `0.70 WeightedMean + 0.30 Top2Tail` family when verified;
- old `0.60 median + 0.40 max` is superseded and must not be silently implemented;
- fail closed if exact latest G parameters or PIT historical inputs are unresolved;
- do not tune Monster50, Rapid20 or G in this task;
- do not fix the separate Monster50/Rapid20 CA/overlap blockers here;
- 2026 remains sealed;
- Run One remains read only;
- no Job 2 allocation/sizing/add-reduce/NAV work.

Required report:
`RESULTS/JOB_1_TWG_AUTHORITY_DAILY_CONDITIONING_20260910.md`

End exactly one:
- `JOB_1_TWG_DAILY_CONDITIONING_READY_FOR_GPT_REVIEW`
- `JOB_1_TWG_DAILY_CONDITIONING_BLOCKED`

No automatic follow-on task.
