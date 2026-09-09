# Job 1 Model Detail Handoff Verification

Status: `CENTRAL_REVERIFICATION_CORRECTED__PENDING_FINAL_READBACK`

The first Codex self-check overstated PASS. Central re-verification found three packaging defects: stale unresolved fields in the operational spec, TW-G summarized above the required sensor/formula level, and an underspecified data-dependency manifest. Those defects have now been corrected directly in Run Two without changing `CENTRAL/CODEX_INPUT.md` or `CENTRAL/CODEX_JOB_STATE.md` and without dispatching a new job.

## Recovery facts verified

| Check | Result | Evidence |
| --- | --- | --- |
| D35/D36 exact source artifact recovered | PASS | Controlled copy is 1,743 bytes and SHA256 `b7f10c56daa97a0843a48cf716663d0da32affda7d8fa73d7a8cb0695cc2b15b`. |
| D36 eight exact exclusions | PASS | 3 Monster50 + 5 Rapid20 exact clauses are in `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml`. |
| M50D23-0006 Weak ignition | PASS | `industry_rs20 >= 0.00873596277146 AND ret20 <= 0.795691408487`. |
| Rapid20 yearly thresholds | PASS | 2018-2025 exact values, training windows, method and proof SHA are in the operational spec. |
| Monster50 dated-industry source status | PASS / FAIL-CLOSED | Run One concluded complete PIT intervals are unrecoverable from Run One; current/static backfill is forbidden. |
| 2026 sealed | PASS | Operational spec and manifest retain 2017-2025 development boundary only. |
| No model research/backtest in correction | PASS | Changes are handoff/specification packaging only. |

## Model-detail packaging verification

| Check | Result after correction | Notes |
| --- | --- | --- |
| Component/version ownership fixed | PASS | Monster50, Rapid20, Crash/M10, TW-G, M, I and regression/downstream boundaries are explicit. |
| Monster50 exact formulas/overlays | PASS | D31 four ignition clauses, D36 exact rules, D44, D42, D69 and D72 are explicit. |
| Rapid20 exact generator/threshold/exit details | PASS | D93-8 feature equations, signal contract, threshold table and D46 family are explicit. |
| TW-G architecture and P1 exact details | PASS | Aggregation, states, PIT windows, coverage, action caps, coupling, recovery, P1 velocity/acceleration and P1 sensor-level weights/formulas are explicit. |
| TW-G P2-P7 sensor-level handoff | PASS WITH SOURCE-GAPS FAIL-CLOSED | Every P2-P7 sensor now has weight and raw/formula contract plus risk direction, frequency/PIT timing, NA behavior and source-readiness status. Missing source certification remains explicit and is not fabricated. |
| Data dependency manifest implementation detail | PASS | Required columns/data, date range, availability/PIT rule, Run One location, Run Two state, fallback and Job1 blocker status are explicit. |
| Historical vs deployable boundary | PASS | Outcome-selected D31/D36 and diagnostic/late-repair branches are not silently promoted. |
| Job2 boundary | PASS | M exact mapping and TW-G source-panel validation remain downstream and do not block Job1 core trade-model research. |

## Remaining true gaps

1. Monster50 complete dated historical industry membership intervals are not recoverable from Run One. Original D31 semantics therefore remain non-formal until an external PIT source is supplied; any industry-free solution must be labeled a challenger.
2. Monster50 corporate-action/adjusted-price formal certification remains incomplete for release-grade validation.
3. TW-G source certification/PIT panel materialization remains downstream work; formula contracts are handed off, but unavailable sources must remain `NA/SOURCE_MISSING`.
4. D79 internal M bucket/score mapping remains explicitly deferred to Job2.

## Current gate

The handoff package is corrected but must still be read back independently before claiming final verification. No new Codex task has been created. `CENTRAL/CODEX_INPUT.md` and `CENTRAL/CODEX_JOB_STATE.md` are intentionally unchanged.
