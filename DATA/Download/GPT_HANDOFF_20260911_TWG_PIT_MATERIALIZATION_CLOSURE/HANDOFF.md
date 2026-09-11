# TW-G PIT Materialization Closure

Task: `JOB1-TWG-PIT-MATERIALIZATION-CLOSURE-20260911-30`

## Goal
Close TW-G in one authorized Job 1 execution: materialize all 46 pending historical PIT sensor panels, rebuild the full 69-sensor 2017-2025 foundation, and end with either verified 69/69 materialization or one consolidated blocker package. Do not create follow-up micro-jobs.

## Authority
- `CENTRAL/CURRENT_STATUS.md`
- `RESULTS/JOB_1_TWG_FINAL_G_CLOSURE_20260911.md`
- `DATA/derived/tw_g_job1/historical_daily_foundation_20260910/sensor_source_certification_matrix.csv`
- existing `source_attempt_ledger.csv`, `source_manifest.json`, `sensor_risk_observations.csv`, `daily_g_ledger_2017_2025.csv`, coverage/replay artifacts in that foundation
- `MODEL/**` frozen TW-G contracts referenced by the matrix
- `CODE/tw_g/{sources.py,materialize.py,pit.py,engine.py,run_historical_foundation.py}` and existing TW-G tests
- `SKILLS/data/SKILL.md`; final checkpoint also uses `SKILLS/workspace-hygiene/SKILL.md`

## Frozen boundaries
- 2017-01-01 through 2025-12-31 only. No 2026 outcomes.
- Freeze all 69 formulas, weights, thresholds, caps, percentile windows, pool logic, P1xP3 coupling and state engine.
- Preserve the 23 already `PIT_CERTIFIED_MATERIALIZED` sensors unless reproducibility proves corruption.
- The 33 ORIGINAL pending sensors must use their frozen original contracts. The 13 `REPLACEMENT_V1` pending sensors must keep their named replacement lineage. No new replacement taxonomy or silent concept substitution.
- Never infer source values/taxonomy/availability from downstream states, alpha, PnL, labels, or desired coverage.
- No Monster50/Rapid20 work, Job2, allocation, sizing, NAV, optimization or release work.

## Execution
1. Consume/archive this ingress and verify `DATA/Download/` empty before substantive work.
2. Read the 69-row certification matrix first. Treat its `actual_status`, source route, formula, schema, `available_at` rule and lineage as row-level contract.
3. Group the 46 pending rows by shared source family to avoid duplicate acquisition. Exhaust the contracted official/historical routes and documented archives. Persist raw/source evidence, provenance, hashes, availability rules and acquisition failures under the Data Skill contract.
4. Materialize each pending sensor into exact date-level PIT observations. A contract, URL, route probe, code primitive or static/current table is not materialization.
5. Update the certification matrix only from evidence. Terminal success statuses are `PIT_CERTIFIED_MATERIALIZED` or `PIT_CERTIFIED_REPLACEMENT_MATERIALIZED`; zero contract-only/pending rows are allowed at COMPLETE.
6. Rebuild sensor observations, pool intermediates, date/pool coverage, daily G ledger and coverage summaries for all 2,194 Taiwan decision dates using the frozen engine. Preserve unchanged 23-sensor lineage by hash/reference rather than unnecessary duplicate raw evidence.
7. Run deterministic replay twice; outputs must match. Verify no look-ahead against every `available_at` rule and no 2026 contamination.
8. Produce one machine-readable closure manifest with all 69 sensor ids, lineage, source id/path, period, schema, availability rule, PIT status and SHA/provenance; produce one primary human-readable result.
9. Before closure run the mandatory Temporary Sweep: resolve any `TEMPORARY/MANIFEST.csv` entries created by this task to PROMOTED/SUPERSEDED/DISCARDABLE with lineage; unresolved > 0 blocks closure. Do not run cleanup/deletion without separate approval.
10. Run focused TW-G tests, full tests, deterministic replay check, `git diff --check`, workspace-hygiene audit and Download-empty check. Reconcile `CENTRAL/CURRENT_STATUS.md` and `HANDOFF.md` to evidence only after results are known.

## Completion
`TWG_PIT_MATERIALIZATION_CLOSURE_COMPLETE` only if:
- 69/69 sensors have actual historical PIT panels with terminal materialized status;
- pending/contract-only sensors = 0;
- all 46 newly materialized rows have source/provenance/hash/availability evidence;
- full 2017-2025 ledger rebuild and replay pass;
- Temporary Sweep unresolved = 0;
- tests/checks pass and no frozen rule changed.

Otherwise return exactly one `TWG_PIT_MATERIALIZATION_CLOSURE_BLOCKED` package containing a complete blocker table for every unresolved sensor/source family, with attempts/evidence, and STOP. Do not auto-dispatch another job.