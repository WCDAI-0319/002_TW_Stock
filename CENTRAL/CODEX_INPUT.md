# Codex Input

Status: READY

## Task

`JOB_1_RUN1_FINAL_MODEL_HANDOFF_ACCEPTANCE_20260909`

## Purpose

Before any further Run Two research, first ingest and reconcile the completed Run One final-component audit. This job is **authority transfer only**.

Do not expand Monster50, Rapid20, G, M, I, Crash/M10, sizing, benchmark, sources, features, parameters, or backtests in this step.

## Mandatory Read Order

1. `RESULTS/RUN1_FINAL_MODEL_HANDOFF_20260909.md`
2. `RESULTS/RUN1_FINAL_COMPONENT_AUTHORITY_MAP_20260909.md`
3. `RESULTS/RUN1_FINAL_AUTHORITY_RESOLUTION_DETAIL_20260909.md`
4. `RESULTS/JOB_1_CLEAN_BASELINE_20260909.md`
5. `CENTRAL/CURRENT_STATUS.md`

Do not broadly rescan Run One unless one of these authority files explicitly points to a contradiction that cannot otherwise be resolved.

## Required Acceptance Work

Reconcile Run Two authority/status so Codex explicitly understands the recovered Run One end-state by component:

### Monster50
- primary Select/Entry: `D31/D36`
- checkpoint: `D47`
- early/failure exit: `D44`
- hold/profit/exit: `D42/D43`, strong prior `D42-HOLD30-EXITWARN`
- repeated-loss overlay: `D69-M50-LOSS-LOOP-WEAK-CAP3-ADDON-CAP2-10D`
- company-memory exit: `D72-C6-WEAK-ONLY-REPEAT-D3-GUARDED`
- retained comparison alternatives: `D50-QUALITY`, `D50-BALANCED`
- D20 Type1/taxonomy/multiplier: legacy/superseded, not current authority
- unresolved source prerequisite: dated historical industry inputs for original D31/D36 semantics

### Rapid20
- generator: `RAPID20-D93-8-GENERATED-SCANNER`
- Select/Entry: `D32/D36`
- Profit/Exit family: D46 Fast / Max / Balanced
- D58 proof-fast and D62 no-follow-through: late accepted repair evidence, not direct current source truth; unconditional next-open Run Two rebuilds already failed incremental selection
- D56: sensitivity only
- D63/D64: historical/regression evidence only
- current Run Two research candidate: `R20-R2-D32STYLE-PRIOR-YEAR-PROXY-V1 + D46-MAX-T40-20BD`, research-only and not frozen

### Crash / M10
- generator concept: D5/D7 state engine
- policy strong prior: `D68-C4-RED-PLUS-BROAD-STRESS-WEAK`
- D76 hard blocks rejected for promotion

### G
- formal direction: TW-G new mainline
- old G/GMI schedules: historical/diagnostic only

### M
- strong-prior allocation/ranking behavior: D79

### I
- current v1: `I = 1.00`

### Integrated / downstream
- D73/D74/D75: regression/freeze evidence, not formal source truth
- D77/D78: downstream portfolio/sizing/0050 evidence, outside Job 1 component authority

## Output Requirement

Create/update one compact Run Two authority record confirming the accepted per-component map and any remaining unresolved items.

Update only governance/authority/status files required to make this handoff explicit. Do not create new model candidates or research outputs.

If there is any contradiction with current Run Two authority, document it and resolve according to the newer explicit Run One final handoff unless that would violate a later explicit user decision.

## Completion State

Finish this acceptance-only job as:

`RUN1_FINAL_MODEL_HANDOFF_ACCEPTED__READY_FOR_COMPONENT_EXPANSION`

No Job 2. Run One read only. No 2026 outcomes. No model research in this step.
