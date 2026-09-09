# Codex Input

Status: READY

## Task

`JOB_1_MODEL_DETAIL_HANDOFF_CORRECTION_20260909`

## Purpose

Correct the previously completed Job 1 model-detail handoff after independent Central re-verification failed three packaging requirements.

This is a correction-only task. Do not perform model expansion, replay/backtest, optimization, Stage A/B/C, Job 2, or 2026 work.

## Primary Contract

Read first:

`RESULTS/JOB_1_MODEL_DETAIL_HANDOFF_CORRECTION_CONTRACT_20260909.md`

Then execute it exactly.

## Mandatory correction targets

1. Remove stale unresolved contradictions in `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml`; independently confirm and insert the exact recovered M50D23-0006 Weak clause, exact D35/D36 8-rule set, and Rapid20 2018-2025 prior-year threshold chain from authoritative sources.
2. Expand TW-G in the operational spec to full P1-P7 sensor-level operational detail using Run One `DATA/TW_G_V01_MARKET_SAFETY_SPEC.md` and `DATA/TW_G_V02_P2_P7_CONTRACT.md`, respecting supersession rules. Do not use old D79-B caps or old G/GMI formulas.
3. Expand `DATA/Download/Run1_Final_Handoff_20260909/JOB1_DATA_DEPENDENCY_MANIFEST.md` into an implementation-level dependency matrix with required fields/range/PIT timing/Run1 location/provenance/presence/fallback/blocker semantics.
4. Re-run handoff verification only after re-reading the corrected artifacts.
5. Execute `check and push`, then stop for Central re-verification.

## Independence rule

The prior Central-authored correction commits were rolled back. They remain audit history only and MUST NOT be used as implementation authority or copied as answers. Re-derive the correction from the authoritative Run One/Run Two sources named in the correction contract.

Do not broadly rescan Run One.

## Success state

Finish only as:

`JOB_1_MODEL_DETAIL_HANDOFF_CORRECTED_AND_PUSHED__AWAITING_CENTRAL_REVERIFICATION`

If a critical correction cannot be verified, finish as:

`JOB_1_MODEL_DETAIL_HANDOFF_CORRECTION_FAILED`

Run One read only. 2017-2025 only. 2026 sealed. No Job 2. No model research/backtest/optimization.