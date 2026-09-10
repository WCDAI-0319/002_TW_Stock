status: COMPLETE
watcher_execution: MANUAL
task_id: JOB1-TWG-ALL-POOLS-FINAL-SOURCE-CLOSURE-20260910-21
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input

Execution result: `TW_G_ALL_POOLS_FOUNDATION_READY_FOR_GPT_FREEZE_REVIEW`.
The dispatch was completed and consumed ingress is archived at `HISTORY/ingress/JOB1-TWG-ALL-POOLS-FINAL-SOURCE-CLOSURE-20260910-21/`.

## Purpose
Finish the remaining public/official P1-P7 TW-G source foundation in one final routine source/materialization pass. Do not split into further source rounds.

Recommended model: `GPT-5.6 Terra / High`.

## Required order
1. Pull `main` fast-forward only and preflight this exact READY pair.
2. **Phase 0 first:** consume ALL `DATA/Download/`. The consolidated package is `GPT_HANDOFF_20260910_TWG_ALL_POOLS_FINAL_SOURCE_CLOSURE/HANDOFF.md`. Archive it per governance and verify Download empty before substantive implementation.
3. Read canonical TW-G contracts; preserve the existing tested engine, thresholds, caps, PIT/leakage guards and 2017-2025 boundary.
4. Backup affected surfaces.
5. Execute the handoff across **all P1-P7 remaining sensors**, not only P1/P3/P4. Exhaust all public/official feasible routes in this pass.
6. Materialize exact sources locally with source identity, raw/extract SHA-256, schema/units, valid intervals, available_at and revision/vintage notes.
7. Important new closures: P2.6 = CBC Interbank Overnight Call-loan Rate; P7.9 = TWSE MI_QFIIS historical foreign holdings; preserve P4.3 70/30 DFII10 closure.
8. End every unresolved sensor as explicit final NA with a precise blocker. Do not leave vague `try in next round` states. Manual-application-only historical sources count as final NA for this foundation if not directly obtainable.
9. Re-run the full 2,194-date TW-G ledger; emit actual P1-P7 coverage by date/year, state/route/recovery counts, source attempt ledger and final irreducible/NA matrix.
10. No threshold/cap tuning from outcomes. No silent source/proxy substitution or current-data historical backfill.
11. Run focused tests, deterministic replay/hash, full repo suite, `git diff --check`, final Rule Audit, reconcile docs/results, push and STOP.

## One-pass acceptance
Success does not require 69/69 sensors. Success requires that all public/official feasible sources in the handoff are exhausted and each sensor ends as either:
- `PIT_CERTIFIED_MATERIALIZED`,
- `FINAL_NA_PUBLIC_SOURCE_UNAVAILABLE_OR_NOT_PIT_SAFE`, or
- `FINAL_NA_FORMULA_OR_DENOMINATOR_NOT_FROZEN`.

Return `TW_G_ALL_POOLS_FOUNDATION_READY_FOR_GPT_FREEZE_REVIEW` even with optional final-NAs if integrity/tests pass. Use `BLOCKED` only for true implementation/integrity failure, not ordinary source unavailability.

## Hard boundaries
No G redesign or threshold/cap optimization. No Monster50 D23/Select tuning. No Rapid20. No Job2. No 2026 strategy outcomes. Run One read only. No automatic follow-on.

Completed and stopped. No automatic follow-on is authorized.
