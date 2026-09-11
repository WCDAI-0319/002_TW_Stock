# TW-G Acquisition-First Closure

Task: `JOB1-TWG-ACQUISITION-FIRST-CLOSURE-20260911-32`

## Authority
- `HISTORY/ingress/JOB1-TWG-FINAL-G-CLOSURE-20260911-24/HANDOFF.md` — frozen 33 ORIGINAL + 13 mandatory `REPLACEMENT_V1` contracts.
- `TEMPORARY/TWG_FEASIBILITY_SCAN_20260911.md` — pre-dispatch architecture finding.
- Current TW-G matrix/foundation and Job30/31 blocker results are evidence only.
- Use `SKILLS/data/SKILL.md`; final audit uses `SKILLS/workspace-hygiene/SKILL.md`.

## Goal
Finish TW-G once, but **do not enter bulk execution until Phase 0 proves it is executable**. Preserve 23 materialized sensors; close the remaining 46 without G re-research.

## Phase 0 — mandatory feasibility gate
This phase is deliberately cheap. Before bulk download or canonical CODE/DATA changes:
1. Consume/archive ingress and verify `DATA/Download/` empty.
2. Inventory local `DATA/raw/tw_g/**` and all known caches first. Record exact path/count/hash. Reuse valid local evidence; do not reacquire blindly.
3. Enumerate every shared source family required by the 33 ORIGINAL + 13 `REPLACEMENT_V1` contracts and map all 46 sensor IDs to them.
4. Inspect current acquisition/parser support. `run_historical_foundation.py` is an offline materializer; do not treat parser contracts as download capability.
5. For every missing source family, perform one representative official-source command-line smoke test in the executor environment. Browser-only success is insufficient unless a deterministic downloadable attachment/request can be reproduced locally.
6. Save/hash one representative payload and prove its required schema and `available_at`/vintage semantics. Use `TEMPORARY/**` for feasibility probes.
7. Produce `TWG_FEASIBILITY_MATRIX.csv` with: `source_family,sensors,required_period,local_input_present,local_path_or_none,acquisition_mechanism,network_smoke_test,representative_payload_sha256,parser_or_schema_smoke_test,available_at_proven,hard_blocker,verdict`.
8. Confirm all 46 map to `FEASIBLE` source-family paths and that final acceptance is reachable under frozen boundaries.

**Hard gate:** if any required source family is `HARD_BLOCKED`, stop immediately with one consolidated `TWG_ACQUISITION_FEASIBILITY_BLOCKED` result. Do not implement bulk acquisition, do not create follow-up jobs.

## Phase 1 — acquisition layer, only after Phase 0 PASS
Implement the minimum reusable acquisition adapters needed for the FEASIBLE source families, following the Data Skill: official routes only, resume/cache/backoff where needed, immutable raw payloads, hashes/provenance, release/vintage timing, and reproducible manifests. Prefer source-family acquisition once for all dependent sensors.

Known source classes include TWSE/TPEx daily/mcap/valuation/foreign-flow data; ALFRED vintages; MOPS/XBRL and monthly revenue; MOEA/MOF/NDC release attachments; FSC/Banking Bureau reports; CBC series; OFR FSI; TAIFEX; and FRED. Exact source/formula semantics come only from Job24.

## Phase 2 — materialization and closure
- Preserve 23 certified sensors.
- Materialize 33 ORIGINAL + 13 named `REPLACEMENT_V1` using acquired evidence.
- Date-level NA outside certified valid intervals is valid; permanent conceptual NA is not.
- Update source manifest/attempt ledger/certification matrix and produce actual date-level observations with provenance/hash/available_at.
- Rebuild pool intermediates, coverage, and full 2,194-date 2017–2025 G ledger under the frozen engine; deterministic replay twice.
- No formula/weight/threshold/cap/engine/replacement changes; no downstream-performance inference; no 2026, Monster50, Rapid20, Job2, allocation, sizing, NAV, optimization, or release.

## Final gate
Run Temporary Sweep and resolve this task's feasibility artifacts; unresolved=0. Run focused TW-G tests, full tests, replay verification, `git diff --check`, workspace-hygiene, and Download-empty check. Reconcile status only from evidence.

Return `TWG_ACQUISITION_FIRST_CLOSURE_COMPLETE` only when 69 concepts are materially represented by frozen ORIGINAL/named `REPLACEMENT_V1`, pending/contract-only/conceptual-NA=0, evidence-backed valid intervals exist for all 46, ledger/replay/tests pass, and Temporary Sweep unresolved=0. Otherwise return one consolidated blocker result and STOP; no micro-jobs.