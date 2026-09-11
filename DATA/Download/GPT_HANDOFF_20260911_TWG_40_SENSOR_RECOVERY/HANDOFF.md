# Job37 TW-G 40-Sensor Recovery Closure

Task: `JOB1-TWG-40-SENSOR-RECOVERY-CLOSURE-20260911-37`
Main base: `31e1e369f39fc42064518a42a960a32abc0ce2ca`

## Starting truth

- Preserve the Job34 checkpoint: 29 `PIT_CERTIFIED_MATERIALIZED`, 28 ORIGINAL pending, 12 `REPLACEMENT_V1` pending; 2,194 decision dates.
- Prior Job37 attempt was rejected stale before substantive work; Job38 has now enforced the preflight-first mutation barrier. Do not repeat or reinterpret the stale attempt as research progress or research BLOCKED.
- Reuse and validate `DATA/raw/tw_g/acquisition_breaker_20260911/` against `RESULTS/JOB1_TWG_46_SENSOR_MATERIALIZATION_CLOSURE_BLOCKED_20260911.json` before acquisition.
- A second ignored durability copy exists at `DATA/raw_backup/tw_g/acquisition_breaker_20260911/`; use it only for recovery, never as substitute evidence.
- Formulas, source contracts, replacements, weights, thresholds, caps, engine, NA semantics and 2017-2025 boundary are frozen.

## Execute to terminal state

1. Preflight is the absolute first execution gate. Before it returns `EXECUTE`, do not backup, cleanup, auto-repair, mutate tracked files, commit, or push.
2. Validate retained raw-family counts/hashes and resume inventory; do not reacquire valid existing objects.
3. Complete all non-TWSE pending source families first, shared-family once then fan out to every mapped sensor. This includes frozen contracts using OFR, ALFRED/FRED vintages, TAIFEX, MOPS/XBRL, FSC/Banking Bureau, NDC, MOEA/MOF/DGBAS/CBC and other already named official families.
4. For TWSE/TPEx-dependent families, use only normal published official query/CSV/OpenAPI routes. Use bounded concurrency or sequential requests, conservative rate limiting, caching, retry/backoff and resume. Do not bypass Anti-DDoS/browser verification, CAPTCHA, access controls, or other challenges. Do not purchase paid datasets without explicit user approval.
5. A challenge on one family must not terminate the whole job. Mark that family externally blocked, continue every independent source family, and materialize/certify each completed panel immediately.
6. Preserve source URL/family, raw SHA256, parser/schema version, observed period, valid_from/to, publication/vintage/available_at, PIT eligibility and coverage. Date-level NA is allowed only under the frozen contract; contract-only/pending placeholders do not count as materialized.
7. Update the certification matrix from current evidence. Run the frozen 69-sensor replay only after panel updates; verify deterministic replay twice and reconcile CURRENT_STATUS/HANDOFF from evidence only.
8. Run focused tests, full tests, `git diff --check`, source/hash checks and workspace hygiene required by current policy. Do not open Job2 or 2026.

## Completion

`COMPLETE` requires all 69 sensors materialized/certified, pending=0, deterministic 2,194-date replay, canonical promotion and durable result evidence.

If external sources still prevent full closure, first finish every feasible family, preserve all newly materialized sensors, then produce one consolidated committed BLOCKED package naming exact remaining sensor IDs, source families, attempted lawful routes, retained hashes and resume procedure. No microjobs and no early BLOCKED merely because one family failed.

Terminal user-facing output must be:

JOB: JOB1-TWG-40-SENSOR-RECOVERY-CLOSURE-20260911-37
STATUS: COMPLETE | BLOCKED
TOKEN: TWG_40_SENSOR_RECOVERY_COMPLETE | TWG_40_SENSOR_RECOVERY_BLOCKED
SUMMARY: concise materialized/pending counts and exact blocker if any
