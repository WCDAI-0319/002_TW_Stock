status: READY
task_id: JOB_1_FULL_COMPLETION_SOURCE_GENERATED_20260909
input_path: CENTRAL/CODEX_INPUT.md
input_hash_or_blob: e605c6690f42b163c49f08ddc49230e938964d13
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Job State

Status: `JOB_1_FULL_COMPLETION_DISPATCHED__USER_AUTHORIZED`

## Task

`JOB_1_FULL_COMPLETION_SOURCE_GENERATED_20260909`

## User Authorization

Complete Job 1 end-to-end in one continuous execution. Use the approved versioned industry reconstruction package to re-test and, if evidence supports it, close the stale Monster50 dated-industry blocker.

## Required End State

Execute through:

1. preflight / authority-source reconciliation;
2. PIT `industry_intervals_2017_2025` materialization and integrity audit;
3. `missing_historical_tradable_security_date_industry = 0` closure or precisely proven residual blocker;
4. fresh `industry_rs20` / `stock_vs_ind20` and required feature generation from dated intervals + approved raw OHLCV;
5. full source-generated Monster50 pipeline;
6. Stage A/B/C validation;
7. Rapid20 challenger closure;
8. integrated Job 1 final conclusion;
9. fresh-operator self-check with `SELF_CHECK_PASS__JOB1_FINAL_STATE_EVIDENCE_CONSISTENT` when internally consistent;
10. CURRENT_STATUS/HANDOFF/source-authority reconciliation as evidence supports;
11. `check and push`;
12. stop at Job 1 user gate.

## Hard Boundaries

- 2017-2025 only for development/validation.
- 2026 strategy outcomes sealed.
- Run One read only.
- No Job 2.
- No accepted-trade source truth.
- No static/current industry backfill.
- No historical-date PE/category industry label as PIT truth.
- No year-specific rescue.
- Do not force a freeze if source/PIT/validation evidence does not support it.

Do not stop merely because `CURRENT_STATUS.md`, `HANDOFF.md`, the old execution contract, or dependency manifest still contain the pre-package “dated industry source missing” wording. Test the user-approved package first and reconcile stale state only from evidence.