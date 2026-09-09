# Codex Input

Status: READY

## Task

`JOB_1_MODEL_DETAIL_HANDOFF_AND_DATA_DEPENDENCY_VERIFICATION_20260909`

## Purpose

Before any further Job 1 model work, complete a full model-detail handoff and data-dependency audit, recover explicitly missing local Run One artifacts, run `check and push`, then stop for Central re-verification.

Do **not** perform model expansion, backtests, optimization, Stage A/B/C, Job 2, or 2026 work in this task.

## Primary Contract

Read first:

`RESULTS/JOB_1_MODEL_DETAIL_HANDOFF_AND_DATA_DEPENDENCY_CONTRACT_20260909.md`

Then follow its mandatory sequence exactly.

## Mandatory Read Order

1. `RESULTS/JOB_1_MODEL_DETAIL_HANDOFF_AND_DATA_DEPENDENCY_CONTRACT_20260909.md`
2. `HANDOFF.md`
3. `MODEL/Monster50/MONSTER50_CURRENT_INCUMBENT_SPEC.md`
4. `MODEL/RUN1_FINAL_SELF_CONTAINED_SPEC.yaml`
5. `CENTRAL/CURRENT_STATUS.md`
6. targeted Run One sources named by the contract only

Do not broadly rescan Run One.

## Mandatory Sequence

### Phase 0A — Detailed model handoff

Create/update:

`MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml`

It must contain the exact known formulas/parameters, authority status, source/PIT status, and ownership boundaries for:

- Monster50 D31/D36 + D44 + D42/D43 + D69 + D72
- Rapid20 D93-8 + D32/D36 + D46 family; D58/D62/D63/D64 status
- Crash/M10 D5/D7 + D68-C4
- TW-G full v0.1/v0.2 merged operational contract down to sensor weights/formulas/source readiness
- M = D79 ranking/allocation strong prior, G outer cap only
- I = 1.00
- regression/downstream exclusions

The TW-G section must not be label-only. It must incorporate the exact Run One sources:

- `DATA/TW_G_V01_MARKET_SAFETY_SPEC.md`
- `DATA/TW_G_V02_P2_P7_CONTRACT.md`

### Phase 0B — Data dependency manifest

Create:

`DATA/Download/Run1_Final_Handoff_20260909/JOB1_DATA_DEPENDENCY_MANIFEST.md`

Map every model input to exact filename/path/provenance/PIT status/presence/missing/recovery action.

### Phase 0C — Targeted missing-file recovery

Search the local read-only Run One evidence root only for explicitly missing named artifacts.

Priority target:

`low_growth_exclusion_minimized_rules_D35.csv`

Known fingerprint:

- size 1743 bytes
- SHA256 `b7f10c56daa97a0843a48cf716663d0da32affda7d8fa73d7a8cb0695cc2b15b`

Run Two already contains the three Monster50 D36 exclusions in `MODEL/Monster50/MONSTER50_CURRENT_INCUMBENT_SPEC.md`. Recover the five Rapid20 exclusions from the exact D35/D36 set if possible. If exact bytes are unavailable, reconstruct deterministically only as permitted by the contract and require the archival fingerprint metrics. Never guess.

### Phase 0D — Handoff verification

Create:

`RESULTS/JOB_1_MODEL_DETAIL_HANDOFF_VERIFICATION_20260909.md`

Use the PASS/FAIL checklist in the contract. This verification must demonstrate that a fresh operator can identify every component, exact known parameter, required source, missing source, and authority boundary without model-version rediscovery.

## Check And Push

After the handoff/spec/dependency/verification work is complete, execute repository `check and push` according to current HANDOFF/governance.

Do not continue into model research after `check and push`.

## Completion State

Finish only as:

`JOB_1_MODEL_DETAIL_HANDOFF_CHECKED_AND_PUSHED__AWAITING_CENTRAL_REVERIFICATION`

Run One read only. 2026 sealed. No Job 2. No model research/backtest/optimization in this job.
