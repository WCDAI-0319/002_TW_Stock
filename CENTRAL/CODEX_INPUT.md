# Codex Input

Status: READY

## Task

`JOB_1_FINAL_COMPLETION_EXECUTION_20260909`

## Purpose

Complete the remaining **Job 1 - Core Trade Model** work and stop at the Job 1 user gate. Do not force a freeze through unresolved source/PIT blockers.

## Primary Contract

Read first and execute exactly:

`RESULTS/JOB_1_FINAL_COMPLETION_EXECUTION_CONTRACT_20260909.md`

## Mandatory execution

1. Preflight and authority/status reconciliation.
2. Monster50 final Job 1 closure using the current source-generated objective and recovered priors.
3. Rapid20 final Job 1 closure using the current D93-8 -> D32/D36 -> D46 authority.
4. Integrated Job 1 conclusion package.
5. Mandatory fresh-operator Codex self-check after implementation and before `check and push`.
6. `check and push`, then stop.

## Critical Monster50 rule

Monster50 remains the primary/core Job 1 lane. Its current D31 semantics require dated historical industry intervals for `industry_rs20` and `stock_vs_ind20`.

If a valid approved dated-industry source is still unavailable:

- do NOT use current/static industry backfill;
- do NOT silently create/promote an industry-free challenger;
- do NOT claim Monster50 freeze-ready;
- finish the lane/source state fail-closed and surface the user decision.

An industry-free Monster50 challenger requires explicit user authorization and is not authorized by this task.

## Rapid20 rule

Rapid20 is preserved as secondary/challenger. Do not reject it from the weak Fast baseline. Validate only to the degree its source/PIT status permits. Do not promote source-proxy evidence as formal production truth.

## Hard boundaries

- 2017-2025 only.
- 2026 sealed.
- Run One read only.
- No broad Run One rescan.
- No Job 2 work or optimization.
- No accepted-trade table as source truth.
- No future PnL/NAV/MFE/MAE/first-hit/future return as decision inputs.
- No year-specific rescue rules.
- D73/D74/D75 remain regression/freeze evidence only.

## Mandatory self-check

Create:

`RESULTS/JOB_1_FINAL_COMPLETION_SELF_CHECK_20260909.md`

Required pass marker:

`SELF_CHECK_PASS__JOB1_FINAL_STATE_EVIDENCE_CONSISTENT`

The self-check must verify source-generated semantics, Monster50 source handling, Rapid20 source status, authority boundaries, 2026 seal, no Job 2 work, KPI support, and that the final freeze/block state matches evidence.

Only after this self-check passes may Codex execute `check and push`.

## Allowed final states

- `JOB_1_CORE_TRADE_MODEL_FREEZE_CANDIDATE__AWAITING_USER_DECISION`
- `JOB_1_PRIMARY_SOURCE_BLOCKED__AWAITING_USER_DECISION`
- `JOB_1_VALIDATION_FAILED__AWAITING_USER_DECISION`

Never convert a blocked/failed state into freeze-ready by assumption.

Stop after `check and push`. No Job 2.
