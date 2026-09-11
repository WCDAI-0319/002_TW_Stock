status: BLOCKED
watcher_execution: MANUAL
task_id: JOB1-RAPID20-PIT-SOURCE-CERTIFICATION-20260911-25
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input

## Purpose
Formalize Rapid20's 2017-2025 raw-market/PIT source foundation from official TWSE+TPEx data and replace the inherited `PIT_PROXY_RESEARCH_ONLY` source status. This is source certification only. Do not tune thresholds, generator selection, D32/D36, exits, PnL, NAV, or 2026.

Recommended model: `GPT-5.6 Terra / High`.

## Required order
1. Pull `main` fast-forward only and preflight this exact READY pair.
2. Phase 0 first: consume ALL `DATA/Download/`. Current ingress must be exactly `GPT_HANDOFF_20260911_RAPID20_PIT_SOURCE_CERTIFICATION/HANDOFF.md`; archive it and verify Download empty before substantive work.
3. Read `MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md`, `MODEL/RUN1_FINAL_SELF_CONTAINED_SPEC.yaml`, current Rapid20 code, and the consumed handoff.
4. Backup affected surfaces.
5. Build/certify official 2017-2025 TWSE+TPEx ordinary-common-stock OHLCV and independent dated lifecycle/universe exactly as specified. Do not reuse the Monster50 448-code industry set as Rapid20's full-market universe.
6. Build complete official corporate-action event coverage for raw-price quarantine across TWSE and TPEx; freeze event session plus next 60 trading sessions as unsafe for that stock.
7. Build official 0050 benchmark history with the handoff's PIT-safe corporate-action continuity convention so ETF distributions cannot mechanically contaminate `rs20`.
8. Compute the frozen Rapid20 features only from decision-time data and enforce the frozen D93 signal gate.
9. Load the recovered 2018-2025 annual threshold table verbatim. Never re-search or retune threshold values. Assert `training_end < signal_date` for every emitted candidate.
10. Produce official-vs-legacy feature and signal-overlap diagnostics on clean overlapping rows, but do not select parameters from those diagnostics.
11. Run source/schema/CA/universe/PIT tests, deterministic replay, full repo tests, `git diff --check`, ownership audit and final Rule Audit.
12. Reconcile Rapid20 source status and output one certification package. Push and STOP.

## Acceptance
- Official TWSE/TPEx 2017-2025 OHLCV source lineage is reproducible with hashes/schema/units.
- Full-market dated ordinary-equity universe is independently valid; ETFs/ETNs/warrants/TDR/preferred/funds/CB/non-common instruments are excluded.
- TWSE+TPEx price-discontinuity event families are represented and `e..e+60` stock quarantine is tested.
- 0050 ex-dividend/ex-right events cannot inject artificial benchmark returns into `rs20`.
- Frozen feature formulas and recovered threshold values remain unchanged.
- No 2026 data/outcomes, no outcome tuning, no D32/D36/exit research.
- Deterministic replay and Rule Audit pass.

## Completion
`RAPID20_PIT_SOURCE_CERTIFICATION_BLOCKED`

The source certification cannot advance: full official 2017-2025 raw caches, independent dated lifecycle/transfer evidence, complete TWSE/TPEx price-discontinuity event ledgers, and full official 0050 continuity inputs are absent. See `RESULTS/JOB1_RAPID20_PIT_SOURCE_CERTIFICATION_BLOCKED_20260911.md`. Push and STOP.
