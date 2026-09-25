# Job3 T86 timing/revision evidence + direct historical rebuild

status: USER_AUTHORIZED_BOUNDED_SOURCE_EVIDENCE_AND_REBUILD
task_id: JOB3-T86-TIMING-REVISION-HISTORICAL-REBUILD-20260925
mainline_job: JOB3
execution_scope: TASK
uses_2026_outcomes: false

## Objective

Resolve the exact remaining T86 trust blocker from the completed prior gate:
- free-endpoint publication / available-at timing;
- revision / overwrite semantics.

Do not weaken DATA/PROJECT_DATA_TRUST_POLICY.md.

If the forward-PIT gate becomes certifiable, continue immediately in this SAME TASK to reconstruct and validate free official TWSE T86 for 2017-2025. Do not stop for another user confirmation between certification and rebuild.

## Boundaries

- Job1 / Job2 frozen history unchanged.
- Terminal Job3 Rescue conclusion unchanged.
- Prior T86 gate report remains immutable historical evidence.
- Job4 NOT AUTHORIZED.
- No model promotion or alpha tuning.
- No paid route.
- 2026 strategy outcomes remain SEALED.

Current/live 2026 T86 may be inspected only for source-certification evidence:
endpoint response, headers, schema, raw hash, retrieval timestamp, first-populated observation, deterministic replay, revision/overwrite behavior.

Never inspect/use 2026 strategy trades, NAV, PnL, performance, future-winner labels, MFE/MAE, benchmark-relative outcomes, or 2026 price-return labels.

## T0 — reconcile exact blocker

Read:
- DATA/PROJECT_DATA_TRUST_POLICY.md
- RESULTS/JOB3_INFORMATION_EXPANSION_T86_PIT_GATE_20260925.md
- DATA/derived/job3_t86_pit_gate_20260925/t86_forward_gate_20260925.json

Do not redo unrelated Job3 research.

## T1 — source-native timing / effective availability evidence

Use only free official/public TWSE evidence.

Investigate, in bounded order:
1. official free T86 report documentation / help / API behavior;
2. response headers / metadata / page semantics;
3. free official documentation describing report generation/availability;
4. deterministic bounded current-session captures around publication availability;
5. subsequent same-date recaptures sufficient to test whether already-published payload changes.

Retain:
- retrieval timestamp with timezone;
- requested report date;
- HTTP status;
- relevant non-secret headers;
- raw immutable payload SHA256;
- row count / schema hash in value-free sidecar;
- whether response is empty/unpopulated/populated;
- subsequent recapture hash and structural differences.

Do not treat the paid TWSE e-shop schedule as the free endpoint's publication contract.

If source-native release metadata is absent, repeated observed captures may support a conservative effective earliest-use rule ONLY if the project trust policy can legitimately certify it. Explain why; do not assume.

Revision policy must fail closed:
- if same-date payload can change, define a deterministic rule for which version is decision-time admissible and how revisions are retained;
- if no revision is observed, distinguish observed non-revision evidence from an unsupported claim that revision is impossible.

## T2 — forward PIT verdict

Required verdict:
- FORWARD_PIT_CERTIFIABLE
or
- FORWARD_PIT_CAPABLE_PENDING_EVIDENCE with exact blocker.

A certifiable result must have:
- exact source identity;
- deterministic capture / normalize / replay;
- immutable raw + hash;
- retrieval timestamp;
- supported conservative available-at / earliest-use rule;
- schema/version evidence;
- fail-closed missing/outage/empty treatment;
- supported revision/overwrite handling;
- tests preventing same-day lookahead.

If T2 fails after lawful free-source evidence is exhausted:
terminalize T86_FORWARD_TIMING_REVISION_BLOCKED.
Do NOT run historical reconstruction.

## T3 — direct 2017-2025 historical reconstruction

ONLY IF T2 passes.

Immediately reconstruct all reachable 2017-2025 free official T86 trading-date panels.

Do not ask user again.

Requirements:
- source-derived trading dates, not guessed calendar dates where avoidable;
- complete retrieval log;
- raw or equivalently durable source/provenance strategy consistent with repo storage rules;
- canonical normalization of at least security_code, foreign investor net, investment trust net, dealer net, total institutional net when source schema supports them;
- explicit units;
- historical schema continuity mapping;
- conservative earliest-use timestamp inherited from the certified forward rule;
- no outcome-derived filling;
- explicit NA/gap records for missing/failed dates;
- deterministic replay;
- SHA256/provenance manifests;
- no 2026 historical research rows.

Use chunking/checkpointing if needed, but remain inside the SAME TASK.

## T4 — historical verification

Quantify:
- expected vs retrieved trading dates;
- populated vs empty/failed dates;
- row counts by year;
- security coverage by year;
- schema variants / mapping;
- duplicate key checks;
- impossible/invalid values;
- gaps and censoring;
- deterministic replay/hash verification;
- PIT earliest-use semantics.

Required historical verdict:
- HISTORICAL_VERIFIED_RECONSTRUCTION
or
- HISTORICAL_FAIL with exact blocker.

Do not run alpha/backtest work in this task.

## T5 — canonical authority sync

Only to supported evidence, update:
- DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv
- DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv
- DATA/DATA_CATALOG.md
- DATA/SOURCE_MANIFEST.md
- source-specific T86 contract/manifest if needed.

Preserve prior terminal evidence.

## T6 — terminal package

Produce:
RESULTS/JOB3_T86_TIMING_REVISION_HISTORICAL_REBUILD_20260925.md

Machine-readable evidence:
DATA/derived/job3_t86_rebuild_20260925/

Terminal conclusion exactly one:
1. T86_FORWARD_TIMING_REVISION_BLOCKED
2. T86_FORWARD_CERTIFIED__HISTORICAL_REBUILD_FAILED
3. T86_FORWARD_CERTIFIED__HISTORICAL_REBUILD_VERIFIED

For (3), report exact coverage and remaining gaps, but DO NOT automatically use T86 in strategy research. Strategy use is a later user gate.

## Continuous execution

Run T0 -> T6 continuously.
Do not return progress-only checkpoints.
Do not stop after forward certification.
Once T2 passes, rebuild 2017-2025 directly.
Only stop at a declared terminal conclusion or a genuine unavailable external dependency after all lawful in-task alternatives are exhausted.
