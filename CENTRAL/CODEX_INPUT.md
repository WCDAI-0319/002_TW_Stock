# Codex Input

Status: READY

## Task

`JOB_1_RUN1_SELF_CONTAINED_OPERATIONAL_SPEC_ACCEPTANCE_20260909`

## Purpose

Before any component expansion, ingest one self-contained Run One model specification so future sessions do not need to rediscover model generations or parameter ownership from scattered Run One artifacts.

This is still **handoff/authority transfer only**. No new model research, tuning, backtest, source acquisition, or component expansion.

## Single Primary Authority

Read first and treat as the controlling Run One handoff:

`MODEL/RUN1_FINAL_SELF_CONTAINED_SPEC.yaml`

This file already contains:
- final component/model ownership;
- recovered exact formulas/thresholds where available;
- current vs legacy/regression classification;
- source/PIT status;
- explicit unresolved parameter gaps;
- a fail-closed rule forbidding parameter inference.

Supporting audit files are secondary evidence only and should not be read unless this spec contains a direct contradiction or an explicitly unresolved field that must be verified later.

## Required Acceptance Work

1. Confirm every component pointer in Run Two agrees with `MODEL/RUN1_FINAL_SELF_CONTAINED_SPEC.yaml`.
2. Create/update one compact Run Two authority/status record stating that future work starts from this self-contained spec, not from Run One rediscovery.
3. Preserve every listed `UNRESOLVED` parameter as unresolved; do not infer or reconstruct it in this acceptance job.
4. Record that future parameter recovery may search only the exact unresolved field being filled; it may not reopen component generation/model selection.
5. Do not broaden the job into Monster50/Rapid20/G/M/I/Crash research yet.

## Mandatory Understanding

A future operator should be able to open `MODEL/RUN1_FINAL_SELF_CONTAINED_SPEC.yaml` and immediately know:
- which model owns each component;
- the recovered parameters/formulas;
- what is legacy or regression only;
- what remains genuinely unknown;
- what must not be inferred.

The purpose is to prevent another stale-version or scattered-artifact recovery cycle.

## Completion State

Finish only as:

`RUN1_SELF_CONTAINED_OPERATIONAL_SPEC_ACCEPTED__READY_FOR_TARGETED_PARAMETER_CLOSURE`

No Job 2. Run One read only. No 2026 outcomes. No model expansion in this step.
