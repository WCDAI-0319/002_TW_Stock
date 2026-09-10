status: COMPLETE
watcher_execution: MANUAL
task_id: JOB1-TWG-FALSE-FINAL-NA-CORRECTION-20260911-22
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input

## Purpose
Correct the prior TW-G all-pool closure where verified official historical sources were incorrectly terminalized as unavailable merely because acquisition/materialization was incomplete. Finish every still-feasible source in the consolidated GPT handoff, rebuild the 2017-2025 foundation, then STOP for GPT freeze review.

Recommended model: `GPT-5.6 Terra / High`.

## Required order
1. Pull `main` fast-forward only and preflight this exact READY pair.
2. Phase 0 first: consume ALL `DATA/Download/`. Current ingress must be exactly `GPT_HANDOFF_20260911_TWG_FALSE_FINAL_NA_CORRECTION/HANDOFF.md`; archive it and verify Download empty before substantive work.
3. Read canonical TW-G contract, `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml`, current source manifest, source-attempt ledger and final-NA matrix.
4. Backup affected surfaces.
5. Execute the handoff corrections across P1/P2/P3/P4/P5/P6/P7. In particular:
   - independently re-evaluate index-only P1.1-P1.5 and P1.16 instead of applying a constituent-survivorship blocker to the whole pool;
   - retry P2.5 and P3.8 with throttling/cache/backoff and official alternate hosts rather than treating HTTP403 as source absence;
   - materialize P3.3 from VXVCLS + existing VIX;
   - attempt P4.4a, P4.6, P4.7, P4.8 from the verified official/vintage routes;
   - acquire P4.1/P5.5 source evidence but count them only if exact formula semantics are already frozen;
   - materialize P6.1-P6.5 from verified MOEA/MOF/DGBAS historical releases under conservative release-date PIT timing;
   - reclassify P7.9 correctly: official historical source exists; materialize only if its market-cap-weighted dependency is closed.
6. Use the terminal status semantics defined in the handoff. `HTTP 403` or incomplete prior download is not `SOURCE_UNAVAILABLE`.
7. Never invent a formula/denominator/taxonomy to raise coverage. Genuine formula/dependency gaps stay fail-closed.
8. Reuse prior certified/raw sources before redownloading. Continue independent routes if one route blocks.
9. Re-run the deterministic 2,194-date ledger and emit corrected per-pool/per-year coverage, state/route/recovery counts, and old-status -> new-status mapping.
10. Run focused tests, deterministic replay, full repo suite, `git diff --check`, final Rule Audit, reconcile active docs/results, push and STOP.

## Acceptance
- Every prior false-final-NA identified in the handoff is either actually materialized or reclassified with the correct acquisition/formula/dependency status and concrete evidence.
- P1 index-only sensors are not blocked by constituent membership unless their own exact formula truly requires it.
- P6.1-P6.5 official historical routes are fully attempted as one coherent macro package; mere prior non-materialization is not an acceptable terminal reason.
- No threshold/cap tuning, no proxy substitution, no current-data historical backfill, no 2026 outcomes.
- 2,194-date replay remains deterministic and all repository/rule audits pass.

## Hard boundaries
No TW-G redesign or threshold/cap optimization. No Monster50 D23/Select tuning. No Rapid20. No Job2. No 2026 strategy outcomes. Run One read only. No automatic follow-on.

## Completion
End exactly one:
- `TW_G_FALSE_FINAL_NA_CORRECTION_READY_FOR_GPT_FREEZE_REVIEW`
- `TW_G_FALSE_FINAL_NA_CORRECTION_BLOCKED`

Completed and stopped for GPT freeze review.
