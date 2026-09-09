# Codex Job State

Status: READY

## Task

`JOB_1_MODEL_DETAIL_HANDOFF_AND_DATA_DEPENDENCY_VERIFICATION_20260909`

## Target

- repository: `WCDAI-0319/002_TW_Stock`
- branch: `main`

## Current Step

Mandatory pre-Job-1 handoff gate only.

First build the detailed self-contained operational model spec, including full Monster50, Rapid20, Crash/M10, TW-G sensor/formula/source detail, M/I boundaries, and data dependencies.

Then perform targeted local Run One recovery only for explicitly named missing artifacts, especially the D35/D36 minimized rule set / five Rapid20 exclusions.

Then write the handoff verification report, execute `check and push`, and stop.

Do not perform model expansion, replay/backtest, optimization, Stage A/B/C, Job 2, or 2026 work.

## Primary Contract

`RESULTS/JOB_1_MODEL_DETAIL_HANDOFF_AND_DATA_DEPENDENCY_CONTRACT_20260909.md`

## Required Deliverables

- `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml`
- `DATA/Download/Run1_Final_Handoff_20260909/JOB1_DATA_DEPENDENCY_MANIFEST.md`
- `RESULTS/JOB_1_MODEL_DETAIL_HANDOFF_VERIFICATION_20260909.md`

## Completion Gate

Finish only as:

`JOB_1_MODEL_DETAIL_HANDOFF_CHECKED_AND_PUSHED__AWAITING_CENTRAL_REVERIFICATION`

Run One read only. No 2026 outcomes. No Job 2.
