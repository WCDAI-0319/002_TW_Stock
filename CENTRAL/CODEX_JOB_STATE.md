# Codex Job State

Status: READY

## Task

`JOB_1_MONSTER50_FREE_PIT_INDUSTRY_RECONSTRUCTION_20260909`

## Target

- repository: `WCDAI-0319/002_TW_Stock`
- branch: `main`

## Current Step

Reconstruct the Monster50 2017-2025 PIT industry-membership source using free official data only.

Read and execute:

`RESULTS/JOB_1_MONSTER50_FREE_PIT_INDUSTRY_RECONSTRUCTION_CONTRACT_20260909.md`

Required method:

`2017 baseline + official industry-change events + listing/entry events + 2025 ending reconciliation -> valid_from/valid_to intervals`

This task is source reconstruction only. No model replay/backtest/optimization, no Job 2, no 2026.

## Completion Gate

Mandatory fresh-operator self-check must PASS before `check and push`:

`SELF_CHECK_PASS__FREE_PIT_INDUSTRY_RECONSTRUCTION_EVIDENCE_CONSISTENT`

Allowed final states:

- `JOB_1_MONSTER50_FREE_PIT_INDUSTRY_SOURCE_RECONSTRUCTED__AWAITING_CENTRAL_REVERIFICATION`
- `JOB_1_MONSTER50_FREE_PIT_INDUSTRY_SOURCE_PARTIAL__USER_DECISION_REQUIRED`
- `JOB_1_MONSTER50_FREE_PIT_INDUSTRY_SOURCE_FAILED__USER_DECISION_REQUIRED`

Stop after `check and push`. Central verification is required before any model work resumes.
