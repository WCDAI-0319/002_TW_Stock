# Job 1 Model Detail Handoff Correction Contract

Status: `CORRECTION_REQUIRED_AFTER_CENTRAL_REVERIFICATION_FAIL`

## Purpose

Correct the first Codex handoff package after independent Central review found three packaging defects. This is a correction-only job. Do not perform model research, replay/backtest, optimization, Stage A/B/C, Job 2, or 2026 work.

The rollback restored the repository contents to the original Codex handoff state. The later Central-authored correction commits are audit history only and MUST NOT be used as implementation authority or copied as answers. Re-derive the correction from the authoritative model/source files below.

## Independent authority reads

Read and reconcile these sources directly:

1. `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml` current rolled-back version
2. `MODEL/Monster50/MONSTER50_CURRENT_INCUMBENT_SPEC.md`
3. `MODEL/RUN1_FINAL_SELF_CONTAINED_SPEC.yaml`
4. `DATA/Download/Run1_Final_Handoff_20260909/low_growth_exclusion_minimized_rules_D35.csv`
5. Run One `DATA/derived/S-M10-001/n100_rapid_only/RAPID20_PIT_THRESHOLDS_PARAM_REBUILD_V1.csv`
6. Run One `DATA/TW_G_V01_MARKET_SAFETY_SPEC.md`
7. Run One `DATA/TW_G_V02_P2_P7_CONTRACT.md`
8. Run One `DATA/D93_MONSTER50_SOURCE_TO_GENERATED_CLOSURE.md`
9. current `DATA/Download/Run1_Final_Handoff_20260909/JOB1_DATA_DEPENDENCY_MANIFEST.md`
10. current `RESULTS/JOB_1_MODEL_DETAIL_HANDOFF_VERIFICATION_20260909.md`

Do not broadly rescan Run One.

## Central re-verification failures that MUST be corrected

### C1 — stale unresolved fields / internal contradictions

`MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml` currently states some parameters are unresolved even though the same handoff already recovered them.

Required correction:

- Add the exact `M50D23-0006` Weak ignition clause from authoritative evidence:
  `industry_rs20 >= 0.00873596277146 AND ret20 <= 0.795691408487`
- Treat the exact D35/D36 8-rule file as recovered, using the controlled copy and exact fingerprint:
  - size: 1743 bytes
  - SHA256: `b7f10c56daa97a0843a48cf716663d0da32affda7d8fa73d7a8cb0695cc2b15b`
- Record all 3 Monster50 and 5 Rapid20 D36 exclusions exactly from that file.
- Treat Rapid20 2018-2025 prior-year threshold values/training windows as recovered when supported by the authoritative threshold table and proof SHA.
- Remove stale gap statements that contradict recovered evidence.
- Keep only true unresolved items, especially Monster50 dated industry intervals, formal corporate-action/adjusted-price certification, and explicitly deferred Job2 items.

Do not infer or approximate any parameter.

### C2 — TW-G handoff is not operationally detailed enough

The first handoff summarized P2-P7 sensor families but did not copy the full operational contract to sensor level.

Required correction in `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml`:

- Merge v0.1 and v0.2 using the documented supersession rules.
- Preserve from v0.1 where not superseded: seven-pool architecture, P1 exact helper contracts, PoolRisk aggregation, PIT percentile regime, P1xP3 coupling, action caps, recovery rules.
- Use v0.2 for P2-P7 exact contracts, CoverageFactor-adjusted StressBreadth, P4 Forward Policy Trajectory, Red terminology/source planning.
- For EVERY P1-P7 sensor, record at minimum:
  - sensor name
  - weight
  - exact raw/formula contract as specified
  - risk direction
  - frequency/observation cadence when defined
  - velocity definition when defined
  - PIT/available-at timing rule
  - NA/missing policy
  - source readiness / source gap
  - Red evidence eligibility or explicit `SPEC_GAP` when not fully defined
- Preserve TW-G caps exactly as current candidate: Green 1.00, Yellow 0.80, Orange 0.50, Red 0.00, Recovery Wave 2 0.65.
- Do NOT substitute old D79-B G caps or old G/GMI formulas.
- Any field not explicitly defined by the authority docs must be `SPEC_GAP` / `SOURCE_MISSING`; do not invent values.

### C3 — data dependency manifest is underspecified

Expand `DATA/Download/Run1_Final_Handoff_20260909/JOB1_DATA_DEPENDENCY_MANIFEST.md` into an implementation dependency matrix.

For each dependency, record at minimum:

- consumer/module
- exact required columns/data items
- required date range
- decision-time / `available_at` / PIT rule
- Run One expected path and filename
- known backup/recovery path when applicable
- known size/SHA256 when available
- Run Two present/missing status
- fallback allowed or forbidden
- whether the gap blocks Job1 research, formal incumbent replay, release-grade certification, or only Job2/downstream

At minimum cover:

- Rapid20 raw OHLCV + 0050
- Rapid20 threshold table
- D35/D36 exact 8-rule artifact
- Monster50 dated industry intervals
- Monster50 corporate-action / adjusted-price truth
- Monster50 monthly revenue provenance where relevant
- Crash/M10 D5/D7 inputs as downstream context
- TW-G P1 through P7 source groups separately
- M and I downstream boundaries

Missing data must remain fail-closed. No current constituent/taxonomy backfill, no later revision leakage, no accepted-trade/PnL/NAV/MFE/MAE/first-hit input leakage, no 2026 outcomes.

## Verification requirements

Update `RESULTS/JOB_1_MODEL_DETAIL_HANDOFF_VERIFICATION_20260909.md` only after re-reading the corrected files.

The verification must explicitly test and report PASS/FAIL for:

1. all four Monster50 D31 ignition clauses present exactly;
2. all eight D36 exclusions present exactly and tied to exact artifact fingerprint;
3. Rapid20 2018-2025 thresholds/training windows present and source-provenanced;
4. no stale unresolved statement contradicts recovered parameters;
5. TW-G P1-P7 is sensor-level, not label/family summary;
6. each TW-G sensor has required operational fields or explicit `SPEC_GAP`/`SOURCE_MISSING`;
7. dependency manifest has implementation-level columns and blocker/fallback semantics;
8. historical/diagnostic/current/deferred authority boundaries remain explicit;
9. 2026 remains sealed;
10. no model research/backtest/optimization occurred in this correction job.

If any critical check fails, stop with `JOB_1_MODEL_DETAIL_HANDOFF_CORRECTION_FAILED` and report exactly what remains unresolved. Do not self-promote to PASS.

## Check and push

After corrections and verification, execute repository `check and push` under current governance, then stop.

Successful completion state:

`JOB_1_MODEL_DETAIL_HANDOFF_CORRECTED_AND_PUSHED__AWAITING_CENTRAL_REVERIFICATION`

No Job 1 model expansion begins in this task.