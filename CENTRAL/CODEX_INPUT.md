status: READY
watcher_execution: MANUAL
task_id: JOB1-DATA-SOURCE-CLOSURE-20260911-27
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: f98e036c5abf95e643a9a18ca9161e54aefc4214

# Codex Input

## Purpose
Close all currently verified Job 1 data/source gaps in one package: materialize the remaining 46 TW-G PIT panels, materialize and certify the four missing Rapid20 official source inventories plus its frozen feature/candidate foundation, reconcile canonical status to the resulting evidence, and implement mechanical GPT write-scope enforcement.

Recommended model: `GPT-5.6 Terra / High`.

## Required order
1. Pull `main` fast-forward only and preflight this exact READY pair.
2. Phase 0 first: consume ALL `DATA/Download/`. Current ingress must be exactly `GPT_HANDOFF_20260911_JOB1_DATA_SOURCE_CLOSURE/HANDOFF.md`; archive it and verify Download empty before substantive work.
3. Read every authority/evidence file enumerated in the consumed handoff. Treat the handoff as the complete work contract.
4. Run the backup workflow before mutating data/model/governance/preflight surfaces.
5. Execute Workstream A TW-G 46-panel materialization to terminal materialized original/replacement statuses only.
6. Execute Workstream B Rapid20 official 2017-2025 source/lifecycle/CA/0050 materialization and frozen feature/candidate certification. Do not stop at URLs, route probes, contracts or code-only primitives.
7. Execute Workstream D mechanical GPT write-scope guard and wire it into normal Codex preflight.
8. Execute Workstream C canonical management/status reconciliation only after actual A+B evidence is known.
9. Run all focused/full tests, deterministic replays, diff check, ownership audit and final Rule Audit.
10. Output one completion package. Push and STOP.

## Hard boundaries
- Monster50 dated-industry gap is already closed; preserve it.
- No 2026 market/outcome data.
- No alpha/PnL/NAV, exits, allocation, sizing, Job 2 or portfolio work.
- No G threshold/cap/engine tuning.
- No Rapid20 threshold search/retuning, generator selection, D32/D36 optimization.
- Run One remains read-only.
- Do not create automatic follow-up micro-jobs.

## Acceptance
- TW-G: 69/69 sensors have actual PIT historical panels; terminal status only `PIT_CERTIFIED_MATERIALIZED` or `PIT_CERTIFIED_REPLACEMENT_MATERIALIZED`; zero contract-only/pending sensors.
- Rapid20: actual official 2017-2025 TWSE/TPEx source cache/inventory, independent lifecycle/transfer chain, complete required price-discontinuity event ledgers, 0050 continuity inputs, certified frozen feature panel and 2018-2025 candidate/source coverage outputs exist.
- Research conclusions are backed by committed/durable data artifacts and reproducible hashes, not descriptions alone.
- Canonical `CURRENT_STATUS` / `HANDOFF` / `ROADMAP` / `OPEN_PROBLEMS` match actual evidence.
- Mechanical GPT write-scope guard permits only `CENTRAL/CODEX_INPUT.md`, `CENTRAL/CODEX_JOB_STATE.md`, `DATA/Download/**` for GPT dispatch ranges and is integrated into Codex preflight.
- Deterministic replay, full tests, `git diff --check`, ownership audit and Rule Audit pass.
- `DATA/Download/` empty at completion.

## Completion
End exactly one:
- `JOB1_DATA_SOURCE_CLOSURE_COMPLETE`
- `JOB1_DATA_SOURCE_CLOSURE_BLOCKED`

`COMPLETE` is forbidden if any G sensor remains contract-only/pending or Rapid20 remains description/code-only without its official historical inventories. If blocked, return one consolidated evidence/blocker table and STOP.
