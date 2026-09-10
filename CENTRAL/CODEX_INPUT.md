status: TW_G_SOURCE_MATERIALIZATION_R2_READY_FOR_GPT_REVIEW
watcher_execution: MANUAL
task_id: JOB1-TWG-SOURCE-MATERIALIZATION-R2-20260910-20
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input

## Purpose
Unblock the existing 2017-2025 TW-G historical daily foundation by materializing the exact public/official source routes pre-researched by GPT. Source/data engineering only; do not redesign or tune G.

Recommended model: `GPT-5.6 Sol / High`.

## Required order
1. Pull `main` fast-forward only and run normal repo recovery/preflight for this exact READY pair.
2. **Phase 0 first:** inspect and consume ALL `DATA/Download/`. Current ingress is the consolidated `GPT_HANDOFF_20260910_TWG_SOURCE_MATERIALIZATION_R2/`; archive it per governance and verify Download empty before substantive implementation.
3. Read `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md` and the consumed handoff. Preserve the already-tested state engine and PIT/leakage guards.
4. Run backup skill for affected surfaces.
5. Materialize Tier 1 official/public routes first: P1 Taiwan market structure, P3.1/.2/.4/.5/.6/.7/.8, P4.3 DFII10 under the new 70/30 closure, and P7.1 BWIBBU. Then attempt Tier 2 routes listed in handoff.
6. For every accepted source store provider/series/path identity, raw/extract hash, schema/units, valid interval, available-at and revision/vintage notes. Missing/uncertain remains NA.
7. Re-run the existing 2,194-date TW-G pipeline and report actual per-date/per-pool/per-year coverage plus formal state counts. Source existence alone never counts as coverage.
8. If one endpoint blocks acquisition, record the exact blocker and continue independent sources; do not abort the whole job on the first failed route.
9. TDD/focused tests, deterministic replay, full repo suite, `git diff --check`, final Rule Audit, reconcile docs/results, push and STOP for GPT review.

## Acceptance
- Material source coverage increases versus prior P2=30%, P4=25%, others=0 baseline.
- At least one core pool P1/P2/P3 reaches >=40% on a meaningful historical interval; target P1/P3 >=60% where source extraction supports it.
- Formal G states are no longer universally NA on the operational interval.
- P4.3 is materialized exactly as `0.70*LevelPct(DFII10)+0.30*V20Pct(DFII10)` or explicitly fail-closed with evidence.
- No PIT leakage, silent substitution, current-data backfill, threshold/cap tuning, or alpha outcome use.
- Remaining gaps are explicit sensor-specific blockers.

## Hard boundaries
No Monster50 D23/Select tuning. No Rapid20. No Job 2. No 2026 strategy outcomes. No G threshold/cap optimization. No automatic follow-on.

## Completion
End exactly one:
- `TW_G_SOURCE_MATERIALIZATION_R2_READY_FOR_GPT_REVIEW`
- `TW_G_SOURCE_MATERIALIZATION_R2_BLOCKED`

Push and STOP.
