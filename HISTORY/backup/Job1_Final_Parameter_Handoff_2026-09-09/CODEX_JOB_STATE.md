# Codex Job State

Status: READY

## Task

`JOB_1_FINAL_PARAMETER_HANDOFF_COMPLETION_20260909`

## Target

- repository: `WCDAI-0319/002_TW_Stock`
- branch: `main`

## Current Step

Final pre-Job-1 parameter-handoff completion gate.

Read and execute:

`RESULTS/JOB_1_FINAL_PARAMETER_HANDOFF_COMPLETION_CONTRACT_20260909.md`

Mandatory closure targets:

1. TW-G full P1-P7 sensor-level operational specification.
2. Crash/M10 exact D5 -> D7 formulas/thresholds/stage-permission mappings plus D68.
3. D79 M exact bucket/score/allocation mapping.
4. Re-confirm Monster50, Rapid20 and I exact parameter/reference closure.
5. Update dependency mapping where needed.
6. Mandatory fresh-operator self-check after edits and before `check and push`.

Self-check PASS is required before completion.

## Required Deliverables

- `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml`
- `DATA/Download/Run1_Final_Handoff_20260909/JOB1_DATA_DEPENDENCY_MANIFEST.md`
- `RESULTS/JOB_1_MODEL_DETAIL_HANDOFF_VERIFICATION_20260909.md`
- `RESULTS/JOB_1_FINAL_PARAMETER_HANDOFF_SELF_CHECK_20260909.md`

## Completion Gate

Success only:

`JOB_1_FINAL_PARAMETER_HANDOFF_SELF_CHECKED_AND_PUSHED__AWAITING_CENTRAL_REVERIFICATION`

Failure:

`JOB_1_FINAL_PARAMETER_HANDOFF_FAILED__CENTRAL_DECISION_REQUIRED`

Run One read only. No broad rescan. 2017-2025 only. 2026 sealed. No research/backtest/optimization/Stage A/B/C/Job 2.
