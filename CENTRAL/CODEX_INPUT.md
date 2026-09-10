status: BLOCKED
watcher_execution: MANUAL
task_id: JOB1-TWG-HISTORICAL-DAILY-FOUNDATION-20260910-19
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input

## Purpose
Materialize the PIT-safe 2017-2025 TW-G historical daily foundation. This is deterministic source/data engineering and state-engine implementation only; no alpha tuning.

Recommended model: `GPT-5.6 Sol / High`.

## Required order
1. Follow normal repo recovery/read order and pull `main` fast-forward only.
2. Run `tools/do_job_preflight.ps1` for this exact READY pair.
3. **Phase 0 first:** inspect and consume ALL `DATA/Download/` ingress. The consumed consolidated package is archived at:
   `HISTORY/ingress/JOB1-TWG-HISTORICAL-DAILY-FOUNDATION-20260910-19/`
4. Read archived `HANDOFF_MANIFEST.md` and `ACCEPTANCE_MATRIX.md`, plus canonical `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md`; validate against current authority.
5. Canonicalize the user-approved CA-censored research gate and compatible TW-G authority merge. Do not resurrect superseded G parameters.
6. Remove consumed ingress and verify `DATA/Download/` is empty **before substantive implementation**.
7. Before governance/model/data-authority/code mutations, execute `SKILLS/backup/SKILL.md` for the affected surface.
8. Implement with TDD. Materialize the locked public/official MVP sensor set first; optional/uncertified sensors remain `NA`, never zero or favorable-state imputation.
9. Build source lineage/PIT adapters, date-level coverage, P1-P7 pool states, Yellow/Orange/Pressure/Red/Persistence/Coupling/Recovery, and the deterministic 2017-2025 daily G ledger exactly per the execution spec.
10. Use pre-2017 warm-up only where required by PIT windows. Do not use 2026 strategy outcomes.
11. Run focused TW-G tests, deterministic replay/hash check, complete repo suite, `git diff --check`, and required final Rule Audit after all reconciliation.
12. Reconcile canonical source/model/current-state/handoff docs, produce reports, push, and STOP for GPT review.

## Required reports
- `RESULTS/JOB_1_TWG_HISTORICAL_DAILY_FOUNDATION_20260910.md`
- `RESULTS/JOB_1_TWG_HISTORICAL_DAILY_FOUNDATION_RULE_AUDIT_20260910.md` when Rule Audit is required by the final changed surface.

## Hard boundaries
- No Monster50 D23/Select research or tuning.
- No G threshold/cap optimization from returns or alpha outcomes.
- No Rapid20 research.
- No Job 2 allocation/sizing/NAV/compounding.
- No 2026 strategy outcomes.
- Run One evidence read only.
- No silent source substitution or current-data historical backfill.
- No automatic follow-on.

## Completion
End exactly one:
- `TW_G_HISTORICAL_DAILY_FOUNDATION_READY_FOR_GPT_REVIEW`
- `TW_G_HISTORICAL_DAILY_FOUNDATION_BLOCKED`

Push and STOP.

## Execution Result

Final state: `TW_G_HISTORICAL_DAILY_FOUNDATION_BLOCKED`.

The deterministic 2017-2025 foundation and all required fail-closed ledgers were produced, but the accepted source subset reaches only P2 30% and P4 25% maximum coverage. No date reaches an operational 40% pool threshold, so formal G state/cap output remains `NA` pending GPT review and an additional exact-source package.
