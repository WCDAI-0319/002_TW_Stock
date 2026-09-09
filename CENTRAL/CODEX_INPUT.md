# Codex Input

Status: READY

## Task

`JOB_1_FINAL_PARAMETER_HANDOFF_COMPLETION_20260909`

## Purpose

Close all remaining parameter-handoff gaps before any Job 1 model research resumes.

This is a recovery/specification/verification-only task. Do not perform model expansion, replay/backtest, optimization, Stage A/B/C, Job 2, or 2026 work.

## Primary Contract

Read first and execute exactly:

`RESULTS/JOB_1_FINAL_PARAMETER_HANDOFF_COMPLETION_CONTRACT_20260909.md`

## Mandatory targets

1. TW-G: full P1-P7 sensor-level operational contract; no grouped placeholders and no runtime instruction to look back into Run One for formulas.
2. Crash/M10: recover and encode concrete D5 feature formulas and D7 stage/permission thresholds/mappings, with exact reference files and PIT/source status; D68 exact logic must remain explicit.
3. M allocation: recover exact D79 input/bucket/score/allocation mapping; `candidate_score=M` alone is insufficient.
4. Re-confirm Monster50, Rapid20 and I remain exact-parameter + reference-file complete; do not redesign them.
5. Update the implementation dependency manifest only as required by recovered formulas.
6. After all edits, perform the mandatory independent Codex self-check in the contract BEFORE `check and push`.

## Self-check is a hard gate

Create:

`RESULTS/JOB_1_FINAL_PARAMETER_HANDOFF_SELF_CHECK_20260909.md`

Codex must re-read the final deliverables as a fresh operator and verify every component/subcomponent. Do not rely on the fact that Codex itself wrote the changes.

Only if self-check status is:

`SELF_CHECK_PASS__READY_FOR_CHECK_AND_PUSH`

may Codex execute `check and push` and claim success.

If TW-G remains grouped, Crash/M10 remains architecture-only, M remains `candidate_score=M` without exact mapping, or any recovered parameter lacks an exact reference, self-check MUST FAIL.

## Independence / authority rules

- Run One is read-only.
- Do not use rolled-back Central-authored correction commits as implementation authority.
- Use only the named current Run One/Run Two authority files/code/results in the contract.
- Do not broadly rescan Run One.
- Missing exact fields must be `SPEC_GAP` / `SOURCE_MISSING` / `UNRECOVERABLE`; never infer.
- 2017-2025 only; 2026 sealed.

## Success state

Finish only as:

`JOB_1_FINAL_PARAMETER_HANDOFF_SELF_CHECKED_AND_PUSHED__AWAITING_CENTRAL_REVERIFICATION`

Failure state:

`JOB_1_FINAL_PARAMETER_HANDOFF_FAILED__CENTRAL_DECISION_REQUIRED`

Stop after `check and push`. No Job 1 research begins in this task.
