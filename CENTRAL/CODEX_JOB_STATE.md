status: READY
task_id: JOB1-M50-CA-ACCOUNTING-CLOSURE-20260910-16
input_path: CENTRAL/CODEX_INPUT.md
input_hash_or_blob: 0b69e51222520e59f31d222f45756ad30b952781
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Job State

Status: `READY_FOR_MANUAL_CODEX_EXECUTION`

Active task: Monster50 CA Accounting Closure only.

Required order:
1. preflight and verify prior FEATURE_CA_SAFE foundation;
2. reclassify true entitlement crossings with `entry_date < event_date <= exit_date`;
3. materialize official TWSE/TPEx event terms for affected paths;
4. classify simple/complex/missing/conflict events and fail closed where required;
5. TDD implement shares + cash economic holding-path accounting;
6. repair the independent no-event verification deficiency;
7. rerun only fixed baseline/yearly/Q20/Q40/Q60 comparisons;
8. verify, report, update state, and STOP for GPT review.

Hard boundaries:
- no autonomous tuning;
- no new Select/Entry/Exit thresholds;
- no D23 replacement;
- no TW-G/G work;
- no Rapid20;
- no Job 2 allocation/sizing/add-reduce/NAV;
- no 2026 outcomes;
- Run One read only;
- no automatic follow-on.

Required report:
`RESULTS/JOB_1_M50_CA_ACCOUNTING_CLOSURE_20260910.md`

End exactly one:
- `JOB_1_M50_CA_ACCOUNTING_READY_FOR_GPT_REVIEW`
- `JOB_1_M50_CA_ACCOUNTING_BLOCKED`
