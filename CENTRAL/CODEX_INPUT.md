# Codex Input

Status: READY

## Task

`JOB_1_FINALIZE_TO_TERMINAL_STATE_20260909`

## User Direction

Finish the already-started Job 1 now. Do not create another intermediate checkpoint as the terminal outcome.

The previous task `JOB_1_END_TO_END_CONVERGENCE_ORIGINAL_DEFINITION_FIRST_20260909` already completed definition recovery for Monster50 and Rapid20 and created outcome-safe rebuild foundations. Resume from the latest repository state and perform only the unfinished work.

Do NOT rerun completed work unless verification proves it invalid.

## Non-Negotiable Completion Rule

This run must continue until Job 1 reaches exactly one terminal state:

- `JOB_1_CORE_TRADE_MODEL_READY_FOR_USER_FREEZE`
- `JOB_1_FINAL_TRADEOFF_AWAITING_USER_DECISION`
- `JOB_1_IRREDUCIBLE_BLOCKER_AWAITING_USER_DECISION`

`IN_PROGRESS`, `READY`, lane-level blocker states, source-plan states, reconciliation states, and partial completion checkpoints are NOT valid final states for this run.

If ordinary source/formula gaps remain and a concept-preserving workaround, reconstruction, proxy, source acquisition, candidate comparison, or replay is possible under the existing authorization, execute it rather than stop.

Only use `JOB_1_IRREDUCIBLE_BLOCKER_AWAITING_USER_DECISION` after documenting reasonable recovery attempts and proving that no valid autonomous path remains without a user semantic decision.

## Preserve Original Definitions

### Monster50
- Mother-set research label: +50% within 20 trading days primary, 40 trading days extended diagnostic.
- This is ex-post research labeling only, never a live signal, profit target, holding cap, or forced exit.
- Current lineage / strong priors: D31/D36 Select/Entry concept, D42/D43 Hold/Profit, D44 Early Failure, D69 Repeated-Loss Permission, D72 Weak-only Company Memory.
- D20 Type1/taxonomy/1.10-to-1.01 multiplier remains LEGACY_ONLY unless direct current evidence proves otherwise.
- Archival D31/D36 is non-deployable because D23/D30 outcome-selected pools/thresholds; preserve its concept/features/strong-weak structure and converge an outcome-safe reconstruction before abandoning it.

### Rapid20
- Recover/preserve current objective and D93-8 -> D32/D36 -> D46 lineage.
- D56/D58 quick-exit ownership must be resolved by evidence/PK.
- Outcome-safe D32-style rebuild work already exists; continue from it rather than restarting.

## Unfinished Work To Complete

1. Close the minimum reproducible 2017-2025 source/PIT chain required by the current definitions, using source reconstruction, official replacements, or documented PIT-safe proxies where allowed.
2. Complete outcome-safe Monster50 and Rapid20 Select/Entry implementations and tests.
3. Run leakage/PIT/2026-holdout guards.
4. Run Stage A/B/C validation on 2017-2025 only.
5. Compare incumbent-style rebuilds vs challengers only where challengers are genuinely needed.
6. Run decision-time Profit/Failure/Exit replay:
   - Monster50: D42/D43 + D44 + D69 + D72
   - Rapid20: D46 and explicit D56/D58 ownership resolution
7. Produce final cross-lane Job 1 comparison and freeze-candidate package.
8. Update CURRENT_STATUS, HANDOFF, CODEX_JOB_STATE, DECISION_LOG, model authority, source manifests/catalogs, and required Job 1 final files.
9. Verify repo consistency, checkpoint, and push.

## Required Final Deliverables

At minimum ensure these are complete and current:

- `RESULTS/JOB_1_DEFINITION_INHERITANCE_AUDIT.md`
- `MODEL/Monster50/MONSTER50_CURRENT_DEFINITION.md`
- `MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md`
- `RESULTS/JOB_1_MONSTER50_FINAL.md`
- `RESULTS/JOB_1_RAPID20_FINAL.md`
- `RESULTS/JOB_1_CORE_TRADE_MODEL_COMPARISON.md`
- `RESULTS/JOB_1_CORE_TRADE_MODEL_FREEZE_CANDIDATE.md`
- leakage/PIT/2026-holdout guard evidence
- updated source manifests/catalogs and module authority

## Hard Constraints

- Long-only; no leverage, short selling, or directional derivatives/futures.
- 2017-2025 development only; 2026 sealed until Job 5.
- Run One read only.
- No year-specific tuning.
- No future-output contamination in deployable signals.
- Original/current definition first; new development only as reconstruction/challenger/fallback.
- Do not start Job 2.

## Final Reporting

When finished, report only:
- terminal Job 1 state
- Monster50 selected status/configuration
- Rapid20 selected status/configuration
- key validation results
- any true remaining tradeoff/blocker
- final commit SHA
