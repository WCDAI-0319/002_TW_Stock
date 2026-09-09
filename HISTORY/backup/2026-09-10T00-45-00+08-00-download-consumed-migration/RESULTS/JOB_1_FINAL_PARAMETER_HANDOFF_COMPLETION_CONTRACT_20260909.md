# Job 1 Final Parameter Handoff Completion Contract

Status: `MANDATORY_EXECUTION_CONTRACT`

## Objective

Close the remaining model-parameter handoff gaps before any Job 1 model research resumes. This task is specification/recovery/verification only.

A fresh operator must be able to identify the current owner, exact known parameters/formulas, exact reference files, PIT/source status, and unresolved blockers for every active component without broad Run One rediscovery.

## Scope

Required completion targets:

1. TW-G: complete full P1-P7 sensor-level operational contract.
2. Crash/M10: recover and encode D5 -> D7 exact operational formulas/thresholds/state-permission mapping and references.
3. M allocation: recover and encode exact D79 M bucket/score/allocation mapping and references.
4. Re-verify Monster50, Rapid20, and I remain parameter-complete and reference-complete; do not redesign them.
5. Update implementation-level dependency mapping only where required by the recovered formulas.
6. Perform mandatory self-check after all edits and before `check and push`.

Run One is read-only. Development evidence is 2017-2025 only. 2026 remains sealed.

## Prohibited Work

Do NOT:

- perform model expansion, challenger design, replay/backtest, optimization, Stage A/B/C, Job 2, or 2026 analysis;
- change model generation choice or promote diagnostic/history artifacts;
- use rolled-back Central-authored correction commits as implementation authority;
- broadly rescan Run One;
- infer missing formulas, thresholds, mappings, source semantics, or PIT rules;
- mark a component PASS merely because a reference filename exists.

If an exact parameter cannot be recovered from named authoritative code/docs/results, mark `SPEC_GAP` / `SOURCE_MISSING` / `UNRECOVERABLE` and fail the applicable gate.

# Mandatory Read Order

1. `HANDOFF.md`
2. `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml`
3. `RESULTS/JOB_1_MODEL_DETAIL_HANDOFF_VERIFICATION_20260909.md`
4. `DATA/Download/Run1_Final_Handoff_20260909/JOB1_DATA_DEPENDENCY_MANIFEST.md`
5. `MODEL/Monster50/MONSTER50_CURRENT_INCUMBENT_SPEC.md`
6. `MODEL/RUN1_FINAL_SELF_CONTAINED_SPEC.yaml`
7. Targeted Run One sources below only.

# A. TW-G completion

Authority:

- Run One `DATA/TW_G_V01_MARKET_SAFETY_SPEC.md`
- Run One `DATA/TW_G_V02_P2_P7_CONTRACT.md`

Supersession:

- v0.1 owns architecture, P1 helper contracts, P1/P3 coupling, action caps and Recovery unless v0.2 explicitly updates them.
- v0.2 owns P2-P7 exact contracts, CoverageFactor-adjusted StressBreadth, P4 Forward Policy Trajectory, explicit Red terminology and source/PIT planning matrices.
- old D79-B / old G/GMI caps are forbidden.

`MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml` must contain EACH P1-P7 sensor as its own record. No grouped placeholder such as `remaining sensors`, `P4_to_P7`, or `see source file for formulas` is acceptable.

For every sensor, encode as far as authority defines:

- name
- pool
- weight
- raw formula / transform
- risk direction
- cadence/frequency
- velocity formula or release-to-release rule where defined
- percentile/normalization rule
- decision-time / available_at rule
- NA/missing rule
- source readiness/PIT status
- Red evidence eligibility or `SPEC_GAP`

Also encode exactly:

- PoolRisk aggregation and state thresholds
- PIT percentile windows/minimum histories
- Coverage and CoverageFactor
- StressBreadth formula
- G caps GREEN/YELLOW/ORANGE/RED and Recovery Wave2 cap
- Yellow trigger
- P1xP3 coupling
- P1 velocity/acceleration
- single-pool/catastrophic Red semantics
- Recovery Wave1/Wave2 routes and global confirmation rules

A fresh operator must NOT need to reopen Run One TW-G docs to implement the formula layer.

# B. Crash/M10 parameter closure

Target authority chain:

- Run One `DATA/FORMULA_BLACK_BOX_AUDIT_D93_0.md`
- Run One `DATA/FORMULA_TRANSPARENCY_REPAIR_PLAN_D93_1.md`
- Run One `DATA/D93_G_M10_FORWARD_CLOSURE.md`
- Run One `CODE/n100_replay/m10_candidate_stage.py`
- Run One current D5/D7 source/code/results explicitly referenced by those files
- D68 evidence: `DATA/GIM_CRASH_D68_SIDECAR.md` and corresponding code/results if needed

Required output in `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml`:

1. D5 feature layer:
   - exact feature names
   - exact formulas/transforms
   - required raw inputs
   - rolling windows/thresholds
   - decision-time rule
   - PIT/source status

2. D7 candidate-stage/permission layer:
   - exact stage labels/states
   - exact thresholds/conditions producing each state
   - exact `candidate_permission` mapping
   - any RCR/auxiliary mapping consumed downstream
   - explicit distinction between generated formula and archived schedule-table evidence

3. D68:
   - `D68-C4-RED-PLUS-BROAD-STRESS-WEAK`
   - RED => block all
   - BROAD_STRESS => block weak/addon only
   - otherwise no broad crash block
   - exact inputs it consumes from D5/D7

Do not substitute the archived 2017-2025 D7 schedule as operational source truth if formula/code exists. If D5 or D7 exact logic remains unrecoverable, mark the exact missing subcomponent and fail Crash/M10 parameter closure.

# C. M allocation closure

Target authority:

- Run One `DATA/GIM_PORTFOLIO_GOVERNOR_D79A.md`
- Run One `DATA/GIM_PORTFOLIO_GOVERNOR_D79B.md`
- Run One `CODE/n100_replay/gim_portfolio_governor_d79.py`
- Run One `RESULTS/D79_GIM_PORTFOLIO_GOVERNOR/` relevant D79 reports
- Run One `DATA/SELECTION_ENTRY_LINEAGE_AUDIT_D93_3C.md`

Already fixed:

- `I = 1.00`
- `candidate_score = I * M = M`
- G is outer exposure cap only and MUST NOT rank candidates.

Recover exact M logic:

- input fields/features used by M
- transformations/normalization
- bucket definitions / cutoffs
- exact M score values or formula
- ranking/tie/order semantics
- allocation/position sizing mapping driven by M
- interaction with G cap and I=1.00
- any lane/module-specific exceptions
- source/PIT status

If exact mapping is present only in code, extract it into the operational spec and cite the code path. If multiple D79 variants differ, identify which variant owns the current M strong prior and classify the others as sensitivity/diagnostic. Do not silently choose a variant.

# D. Re-confirm existing completed components

Do not redesign. Only verify exact parameter + reference-file closure.

## Monster50

Must confirm all of:

- D31 four ignition clauses
- D36 exact 3 Monster exclusions and full recovered 8-rule artifact fingerprint
- D44 parameters
- D42/D43 exact hold/warning rules
- D69 exact repeat-loss limits
- D72 exact weak-repeat exit tightening
- source blockers clearly separated from formula completeness

Reference examples include:

- Run Two `MODEL/Monster50/MONSTER50_CURRENT_INCUMBENT_SPEC.md`
- Run One `CODE/n100_replay/monster50_relaxed_profit_exit_replay_d49.py`
- Run One D69 evidence/code
- Run One `CODE/n100_replay/company_loss_memory_exit_d72.py`
- controlled D35/D36 CSV

## Rapid20

Must confirm all of:

- D93-8 feature formulas and signal rule
- CA quarantine rule
- 2018-2025 exact prior-year threshold table + proof SHA
- D36 five Rapid exclusions
- D46 Fast/Max/Balanced exact parameters
- D58/D62/D63/D64 classifications remain historical/diagnostic as applicable

Reference examples include:

- Run One `CODE/n100_replay/rapid20_profit_redesign_d46.py`
- Run One threshold CSV
- Run One D93-8 reconstruction/closure docs
- controlled D35/D36 CSV

## I

Confirm only:

- `I = 1.00`
- no active information-score formula
- real information score deferred

# E. Required Deliverables

Update:

1. `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml`
2. `DATA/Download/Run1_Final_Handoff_20260909/JOB1_DATA_DEPENDENCY_MANIFEST.md`
3. `RESULTS/JOB_1_MODEL_DETAIL_HANDOFF_VERIFICATION_20260909.md`

Create:

4. `RESULTS/JOB_1_FINAL_PARAMETER_HANDOFF_SELF_CHECK_20260909.md`

# F. Mandatory Codex self-check — MUST happen after edits

After all edits are complete, Codex must STOP implementation work and independently re-read the three updated deliverables as if it were a fresh operator.

The self-check report must contain a table with one row per component/subcomponent and these columns:

- component
- parameter completeness
- exact reference file(s)
- formula/threshold independently re-read
- source/PIT status
- unresolved item
- PASS/FAIL

Mandatory self-check assertions:

1. TW-G has no grouped sensor placeholders and no instruction requiring Run One formula lookup for implementation.
2. Every P1-P7 sensor has an individual record or an explicit `SPEC_GAP` if authority itself lacks the field.
3. Crash/M10 D5 and D7 are not represented only by architecture labels; concrete formulas/conditions/mappings are present or closure FAILS.
4. D68 exact permission logic is present.
5. M is not represented only by `candidate_score=M`; actual D79 bucket/score/allocation mapping is present or closure FAILS.
6. Monster50 exact parameters and references are complete.
7. Rapid20 exact parameters and references are complete.
8. I=1.00 is explicit.
9. No stale `unresolved` item remains for an already-recovered parameter.
10. No legacy/diagnostic branch has been silently promoted.
11. No 2026 outcome is used.
12. No model research/backtest/optimization occurred.

Self-check status must be one of:

- `SELF_CHECK_PASS__READY_FOR_CHECK_AND_PUSH`
- `SELF_CHECK_FAIL__DO_NOT_PUSH_AS_COMPLETE`

Codex may only claim task completion if self-check is PASS.

# G. Check and Push Gate

Only after `SELF_CHECK_PASS__READY_FOR_CHECK_AND_PUSH`:

1. execute repository `check and push` under current HANDOFF/governance;
2. confirm the pushed commit contains all required deliverables;
3. stop immediately.

If any critical parameter remains unrecovered, do NOT fake completeness. Push a fail-closed handoff if governance permits, and finish with the failure state below.

# Completion States

Success only:

`JOB_1_FINAL_PARAMETER_HANDOFF_SELF_CHECKED_AND_PUSHED__AWAITING_CENTRAL_REVERIFICATION`

Failure:

`JOB_1_FINAL_PARAMETER_HANDOFF_FAILED__CENTRAL_DECISION_REQUIRED`

No Job 1 research begins in this task.
