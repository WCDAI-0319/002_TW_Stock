# TW-G 46-Sensor Materialization Closure

Task: `JOB1-TWG-46-SENSOR-MATERIALIZATION-CLOSURE-20260911-34`

Pre-dispatch feasibility is complete and PASS: `TEMPORARY/TWG_46_SENSOR_FEASIBILITY_20260911.md` has `status: FEASIBLE`. Do not repeat feasibility as executor Phase 0.

## Authority
- `CENTRAL/CURRENT_STATUS.md`
- `HISTORY/ingress/JOB1-TWG-FINAL-G-CLOSURE-20260911-24/HANDOFF.md` — exact frozen 33 ORIGINAL + 13 mandatory `REPLACEMENT_V1` contracts/source map.
- Current TW-G source/certification/attempt ledgers and existing 23 PIT-certified panels.
- `SKILLS/data/SKILL.md`, `SKILLS/research/SKILL.md`, `SKILLS/workspace-hygiene/SKILL.md`.

## Goal
Finish the singular Job1 TW-G data gate in one job: preserve 23 certified sensors and materially acquire/certify the remaining 46 frozen historical PIT panels for 2017-2025, then rebuild the complete 69-sensor ledger.

## Required execution
1. Consume/archive this ingress first; verify `DATA/Download/` empty.
2. Inventory and reuse all valid local `DATA/raw/tw_g/**` caches before reacquisition. Hash/provenance every reused/acquired payload.
3. Implement the minimum reusable acquisition adapters missing from `CODE/tw_g`; the existing historical foundation is offline-first and must not be mistaken for a downloader.
4. Acquire by shared source family once, then fan out to all dependent sensors. Use only the exact official families/routes and available_at rules frozen in Job24.
5. Materialize all 33 ORIGINAL and 13 named `REPLACEMENT_V1`. Replacement IDs/lineage must remain explicit; never silently rename replacements as originals.
6. Preserve 23 existing certified panels/hashes unless deterministic replay requires re-materialization from the same evidence.
7. For every new panel record source URL/family, raw payload hash, parser/schema version, observed period, valid_from/to, publication/vintage/available_at rule, PIT eligibility, and date-level coverage.
8. Date-level NA is valid only for warm-up/not-yet-published/source outage/insufficient same-date coverage/outside certified interval. Permanent conceptual NA, contract-only, pending-acquisition, or invented zero fill is prohibited.
9. Rebuild all 2,194 Taiwan decision dates using frozen formulas, weights, pool budgets, percentile logic, caps, PoolRisk/Coverage, Yellow/Orange/Red/Pressure/P1xP3/Recovery. No tuning.
10. Deterministic replay at least twice; output per-sensor status/lineage/valid intervals, per-pool/per-year coverage, final state counts and all Red-route diagnostics.
11. Run Temporary Sweep for TW-G temporary artifacts; resolve/promote/archive/discard as required with unresolved=0 before closure.
12. Run focused TW-G tests, full repo tests, deterministic hash/replay checks, `git diff --check`, Download-empty check, workspace-hygiene, and required final audits.
13. Reconcile `CENTRAL/CURRENT_STATUS.md` only from evidence. Do not authorize Job2.

## Cost/control rules
- Feasibility is already PASS. Missing adapter code or bulk-download work is implementation scope, not a reason to stop early.
- If an official endpoint blocks a naive request, use its official CSV/download/archive attachment route, cache/resume/backoff, and browser-linked official attachment patterns already authorized by Job24.
- Do not create follow-up micro-jobs. Continue through all source families in this job unless a genuine external/semantic blocker makes completion impossible.
- If one family truly cannot be completed, still certify every valid interval obtainable for all other sensors and return one consolidated blocker package with exact missing intervals/evidence; do not reopen definitions.

## Hard boundaries
No formula/replacement/weight/threshold/cap/engine changes. No downstream alpha/PnL inference. No Monster50/Rapid20 tuning. No 2026. No Job2/allocation/sizing/NAV/optimization/release. Run One remains read-only.

## Completion
Return `TWG_46_SENSOR_MATERIALIZATION_CLOSURE_COMPLETE` only when all 46 pending contracts have evidence-backed materialized PIT panels/valid intervals, conceptual pending=0, the 69-sensor 2017-2025 ledger and deterministic replay pass, tests/audits pass, and Temporary Sweep unresolved=0.

If a genuine irreducible blocker remains, return `TWG_46_SENSOR_MATERIALIZATION_CLOSURE_BLOCKED` with one complete blocker package and no automatic follow-up dispatch.
