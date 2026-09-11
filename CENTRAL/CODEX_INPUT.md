status: COMPLETE
watcher_execution: MANUAL
task_id: JOB1-TWG-ACQUISITION-BREAKER-CLOSURE-20260911-23
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input

## Purpose
Close the remaining TW-G acquisition blockers using the exact reproducible official acquisition routes researched by GPT, materially raise multi-pool 2017-2025 coverage, rebuild the historical G ledger, then STOP for GPT review. This is source/data engineering only; do not redesign or tune G.

Recommended model: `GPT-5.6 Terra / High`.

## Required order
1. Pull `main` fast-forward only and preflight this exact READY pair.
2. Phase 0 first: consume ALL `DATA/Download/`. Current ingress must be exactly `GPT_HANDOFF_20260911_TWG_ACQUISITION_BREAKER_CLOSURE/HANDOFF.md`; archive it and verify Download empty before substantive work.
3. Read canonical TW-G contract, `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml`, current source manifest/matrix and the consumed handoff.
4. Backup affected surfaces.
5. Execute all acquisition recipes in the handoff, reusing existing certified/cached data before downloading again.
6. Highest-value mandatory attempts:
   - P1.1-P1.5/P1.16: acquire TAIEX OHLC via 108 monthly TWSE `MI_5MINS_HIST` CSV requests, not daily requests; constituent history is not a blocker for these six index-only sensors.
   - P2.5: use current TWSE `/rwd/zh/marginTrading/MI_MARGN` route with sequential cache/resume/backoff and conservative balance timing.
   - P3.8: use current TWSE `/rwd/zh/fund/T86` route and already-materialized FMTQIK turnover only if same-scope denominator is contract-valid.
   - P4.4a: materialize FRED/Board `DFEDTARU` directly.
   - P4.7: crawl original DGBAS CPI releases with release dates/attachments.
   - P6.1-P6.5: acquire original MOEA/MOF/DGBAS monthly release snapshots using the exact archive routes in the handoff.
7. For P6.3/P6.5 and any other sensor where raw acquisition succeeds but exact formula semantics are genuinely not frozen, preserve the raw package and reclassify `SOURCE_READY_FORMULA_OR_DEPENDENCY_BLOCKED`; do not invent semantics.
8. `HTTP 403`, parser failure, rate limiting, or an interrupted script is never source-unavailable. Cache/resume/backoff and report exact acquisition evidence if still blocked.
9. Rebuild the deterministic 2,194-date ledger and report old->new sensor status, per-pool/per-year coverage, formal G state counts, Orange/Red route evidence and Recovery counts.
10. No threshold/cap tuning, proxy substitution, current-history backfill, alpha outcome use, or 2026 outcomes.
11. Run focused tests, deterministic replay, full repo suite, `git diff --check`, final Rule Audit, reconcile active docs/results, push and STOP.

## Acceptance
- P1 index-only sensors are actually attempted through monthly TAIEX OHLC acquisition; they must not remain blocked by constituent membership.
- P4.4a direct DFEDTARU acquisition is resolved unless concrete endpoint/schema evidence disproves it.
- P6.1-P6.5 original-release archives are actually crawled/acquired; prior `not acquired in this execution` wording alone is not acceptable.
- Every remaining acquisition blocker has concrete reproducible failure evidence after the new route/protocol, not a vague source-unavailable label.
- Actual coverage is reported only from joined PIT-valid observations. Arithmetic targets in the handoff are diagnostic expectations, never quotas.
- 2,194-date replay remains deterministic and repository/rule audits pass.

## Hard boundaries
No TW-G threshold/cap optimization or redesign. No Monster50 D23/Select tuning. No Rapid20. No Job2. No 2026 strategy outcomes. Run One read only. No automatic follow-on.

## Completion
End exactly one:
- `TW_G_ACQUISITION_BREAKER_CLOSURE_READY_FOR_GPT_FREEZE_REVIEW`
- `TW_G_ACQUISITION_BREAKER_CLOSURE_BLOCKED`

Push and STOP.

## Execution Close

Final state: `TW_G_ACQUISITION_BREAKER_CLOSURE_READY_FOR_GPT_FREEZE_REVIEW`.

The 2026-09-11 execution materialized P4.7 and P6.4 from original DGBAS release packages, preserved the remaining exact-source acquisition evidence, completed deterministic replay, and stops for GPT freeze review.
