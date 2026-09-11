# Codex Job State

Status: READY

## Task

`JOB_1_MODEL_DETAIL_HANDOFF_CORRECTION_20260909`

## Target

- repository: `WCDAI-0319/002_TW_Stock`
- branch: `main`

## Current Step

Correction-only gate after Central re-verification failed the first model-detail handoff packaging.

Read:

`RESULTS/JOB_1_MODEL_DETAIL_HANDOFF_CORRECTION_CONTRACT_20260909.md`

Correct exactly these three areas before any model work:

1. stale unresolved contradictions in the operational spec, including independently confirming M50D23-0006 Weak, exact D35/D36 8-rule closure, and Rapid20 yearly thresholds;
2. TW-G full P1-P7 sensor-level operational detail from Run One v0.1/v0.2 authority documents;
3. implementation-level data dependency manifest with explicit PIT/source/fallback/blocker semantics.

Then re-run handoff verification, execute `check and push`, and stop.

Do not use rolled-back Central correction commits as authority. Do not broadly rescan Run One.

## Completion Gate

Success:

`JOB_1_MODEL_DETAIL_HANDOFF_CORRECTED_AND_PUSHED__AWAITING_CENTRAL_REVERIFICATION`

Failure:

`JOB_1_MODEL_DETAIL_HANDOFF_CORRECTION_FAILED`

No Job 1 model expansion, replay/backtest, optimization, Stage A/B/C, Job 2, or 2026 work.