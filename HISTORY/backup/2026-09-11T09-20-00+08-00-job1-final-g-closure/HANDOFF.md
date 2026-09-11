# Handoff

Status: `TW_G_ACQUISITION_BREAKER_CLOSURE_READY_FOR_GPT_FREEZE_REVIEW`

## Start Here

Read `RESULTS/JOB_1_TWG_ACQUISITION_BREAKER_CLOSURE_20260911.md`, then `DATA/derived/tw_g_job1/historical_daily_foundation_20260910/source_manifest.json`, `sensor_source_certification_matrix.csv`, and `coverage_summary_by_pool_year.csv`.

## Current Result

- 2,194 deterministic decision rows; the replay match and output hashes are in `deterministic_replay.json`.
- Twenty-three sensors are PIT-certified materialized. This closure added P1.1-P1.5/P1.16, P4.4a, P4.7, and P6.4.
- Formal states: Green 683, Yellow 850, Orange 408, Red 1, warm-up NA 252.
- P4 mature-year coverage is 59.17%; P6 mature-year coverage is 12.50%.
- P2.5, P3.8, P6.1-P6.3 retain exact route/protection or incomplete-package evidence. P6.5 is source-ready but formula/dependency-blocked.

## Next Gate

GPT/user freeze review decides whether the improved historical G ledger passes for later Job 1 exogenous conditioning. No alpha tuning, Job 2, or automatic follow-on is authorized.
