# Current Status

mainline_status: `JOB1_TWG_46_SENSOR_MATERIALIZATION_CLOSURE_BLOCKED`
governance_status: `GOV_STRUCTURAL_CLEANUP_BLOCKED`

## Job 1 current truth

- Monster50's dated-industry hard gap remains closed; its current audit has zero missing historical tradable-security-date industry rows, unmapped codes, unresolved market rows, lifecycle conflicts, event-chain conflicts, and failure rows.
- Rapid20 source certification remains `RAPID20_PIT_SOURCE_CERTIFICATION_BLOCKED` and `PIT_PROXY_RESEARCH_ONLY`; it is independent of this checkpoint.
- TW-G Job34 is closed as a recoverable, non-canonical blocked checkpoint. The preserved foundation contains 29 `PIT_CERTIFIED_MATERIALIZED` sensors, 28 `EXECUTABLE_ORIGINAL_CONTRACT_PENDING_ACQUISITION` sensors, and 12 `REPLACEMENT_V1_CONTRACT_PENDING_ACQUISITION` sensors. The remaining 40 contracts remain date-level `NA` and do not count as coverage.
- The official raw cache is retained in place at `DATA/raw/tw_g/acquisition_breaker_20260911/`. It has seven schema-valid `MI_INDEX` objects and seven schema-valid `T86` objects, plus 1,784 schema-valid `MI_MARGN` objects. Its complete resume inventory, source hashes, acquisition evidence, and WAF proof are frozen in `RESULTS/JOB1_TWG_46_SENSOR_MATERIALIZATION_CLOSURE_BLOCKED_20260911.json` and the scoped backup.
- The sole blocker is external: TWSE returned an Anti-DDoS browser challenge while the required historical `MI_INDEX` and `T86` cache families were still incomplete. No bypass was attempted, and no further TWSE acquisition is authorized in this checkpoint.

## TW-G checkpoint boundary

`DATA/derived/tw_g_job1/historical_daily_foundation_20260910/` is a `BLOCKED_CHECKPOINT_NON_CANONICAL` artifact, not the canonical 69-sensor ledger. It has 2,194 decision dates and a previously verified deterministic replay, but its 40 pending contracts prevent promotion. Do not use it for Job 2, allocation, sizing, NAV, optimization, release, or performance conclusions.

The precise pending-sensor dependency propagation, frozen source evidence, valid intervals, hashes, and resume procedure are in `RESULTS/JOB1_TWG_46_SENSOR_MATERIALIZATION_CLOSURE_BLOCKED_20260911.md`.

## Next Gate

There is no active READY control pair on main. `gpt-dispatch` is the sole dispatch authority. No automatic follow-up, Job 2, 2026 work, allocation, sizing, NAV, or performance work is authorized. A future explicitly authorized recovery must first validate the retained raw cache against the blocked-checkpoint resume manifest, then obtain the missing official data without weakening the frozen contracts.

## Governance cleanup checkpoint

- Job40 moved the tracked TW-G ingress evidence to `HISTORY/ingress/tw_g_gpt_handoff_20260910/`, archived the tracked request and historical plan, and moved active executor runtime semantics to `tools/.runtime/codex/`.
- The remaining Job40 blocker is local-only: the obsolete generated `.codex-watcher/` directory could not be removed because the local execution safety policy rejected the requested deletion. It contains no authority or canonical evidence and remains ignored solely as a cleanup residue. See `RESULTS/GOV_STRUCTURAL_CLEANUP_BLOCKED_20260912.md`.
