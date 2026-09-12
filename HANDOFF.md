# Handoff

This is a recovery aid, not a current-status registry. Read `CENTRAL/CURRENT_STATUS.md` for the sole human-readable current truth.

## Stable recovery pointers

1. `CENTRAL/CURRENT_STATUS.md`
2. `RESULTS/JOB1_TWG_46_SENSOR_MATERIALIZATION_CLOSURE_BLOCKED_20260911.md`
3. `RESULTS/JOB1_TWG_46_SENSOR_MATERIALIZATION_CLOSURE_BLOCKED_20260911.json`
4. `HISTORY/backup/2026-09-11T20-37-22+08-00-twg-46-sensor-materialization-closure-blocked/BACKUP_MANIFEST.md`
5. `RESULTS/GOV_STRUCTURAL_CLEANUP_COMPLETE_20260912.md`

## Recovery boundary

- The retained raw source cache is local and intentionally remains under `DATA/raw/tw_g/acquisition_breaker_20260911/`; validate it against the resume inventory before any future work.
- The derived foundation at `DATA/derived/tw_g_job1/historical_daily_foundation_20260910/` is a non-canonical blocked checkpoint: 29 materialized sensors and 40 pending contracts. It is not an authorization for downstream research or a replacement for the frozen complete ledger.
- The active Job34 transaction was closed as `BLOCKED` on `origin/gpt-dispatch`; active dispatch state, if any, is always read from that branch rather than repeated here.
- The 30-file TW-G package at `HISTORY/ingress/tw_g_gpt_handoff_20260910/` is retained legacy evidence required by the foundation runner. `tools/.runtime/codex/` is the ignored executor runtime location.
- `do job` validates and locks only a READY transaction from `origin/gpt-dispatch`; main has no dispatch, inbox, or temporary lane.
- Do not resume acquisition, create a job, or dispatch automatically. A future recovery requires explicit authorization and must preserve the frozen source contracts and blocker propagation recorded in the result.

## Active boundaries

- Rapid20 PIT source gate: `RESULTS/JOB1_RAPID20_PIT_SOURCE_CERTIFICATION_BLOCKED_20260911.md`
- TW-G blocked checkpoint: `RESULTS/JOB1_TWG_46_SENSOR_MATERIALIZATION_CLOSURE_BLOCKED_20260911.md`
- Monster 0 audit gate: `RESULTS/JOB_1_CURRENT_MONSTER50_DEPENDENCY_RULE_AUDIT.md`
