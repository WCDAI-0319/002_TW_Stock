# Scoped Backup Manifest — Job34 BLOCKED Checkpoint

Created before the Job34 status, handoff, temporary-sweep, result, audit, commit, and dispatch-ACK mutations.

## Included snapshot

- `CENTRAL/CURRENT_STATUS.md` and `HANDOFF.md` before reconciliation.
- `TEMPORARY/MANIFEST.csv` and the Job34 feasibility scan before Temporary Sweep resolution.
- `CODE/tw_g/run_historical_foundation.py`, `CODE/tw_g/sources.py`, and `tests/test_tw_g_sources.py` with the completed partial-materialization work.
- `DATA/derived/tw_g_job1/historical_daily_foundation_20260910/` with the 29-materialized / 40-pending non-canonical foundation checkpoint.
- `HISTORY/ingress/JOB1-TWG-46-SENSOR-MATERIALIZATION-CLOSURE-20260911-34/` as consumed-dispatch provenance.

## Raw cache preservation

The raw cache is intentionally ignored by Git and remains in place rather than being duplicated into the repository history:

`DATA/raw/tw_g/acquisition_breaker_20260911/`

Its complete per-family file counts, byte counts, aggregate SHA256 values, valid-object counts, and WAF proof are frozen in `RESULTS/JOB1_TWG_46_SENSOR_MATERIALIZATION_CLOSURE_BLOCKED_20260911.json`. A future authorized resume must compare the retained cache to that inventory before reuse. No raw object was deleted, moved, or altered by this checkpoint workflow.
