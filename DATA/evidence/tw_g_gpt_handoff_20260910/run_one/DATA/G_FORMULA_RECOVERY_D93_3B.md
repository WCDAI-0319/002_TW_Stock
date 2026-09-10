# D93-3B G Formula Recovery Formalization

Date: 2026-09-05

Status: `PASS_WITH_REPAIR_REQUIRED`

Mode: `NON_PIT_DIAGNOSTIC_ONLY`

## Scope

D93-3B formalizes the local OLD DB G/source deep parse into the active `DATA/` and `RESULTS/` evidence path. The raw scan workspace remains local scratch only.

No model rule was changed. No D93/D94/D95 replay was run. No 2026 data was used for backtest or tuning. No top-level `MODEL/*.yaml` file was edited. Original archive/source files were searched read-only and were not modified or unzipped in place.

## Output Tables

| Table | Path |
|---|---|
| G/source candidates | `DATA/derived/D93_3B_G_FORMULA_RECOVERY/g_source_candidates.csv` |
| Field inventory | `DATA/derived/D93_3B_G_FORMULA_RECOVERY/field_inventory.csv` |
| Evidence previews | `DATA/derived/D93_3B_G_FORMULA_RECOVERY/evidence_previews.csv` |
| Machine manifest | `RESULTS/D93_3B_G_FORMULA_RECOVERY/manifest.json` |

## Formal Read

D93-3B changes the G status from "exact legacy G/G1-G5 not recovered" to "strong G recovery evidence found, but not yet converted into a verified forward-generation contract."

The most important recovered evidence candidates are:

| Evidence | Current read |
|---|---|
| `C_G_CONTROL_REFERENCE_2017_2025_v1.csv` | G control reference table with `G1_control`, `G2_control`, `G3_control`, `G4_control`, `G5_control`, `G_control_raw`, and `G_control_state` style fields. |
| `TASK1_G_SCORING_CONTROL_PARTIAL_2017_2025_v1.csv` | G scoring/control partial table covering 2017-2025, likely closest table bridge between G inputs and G control state. |
| `TASK1_G_SCORING_ENGINE_SPEC_v1.md` | Formula/spec candidate for the G scoring engine; requires line-level review before accepting as formula-transparent. |
| `build_c_g_control.py` | Code candidate for building G control reference; requires line-level review and input validation. |
| `G_EXTERNAL_PIT_PANEL_2014_2025_WARMUP_v1.csv.gz` | External G input/PIT panel candidate; supports G input recovery but not by itself a full formula. |
| `SOURCE_DGS2_2014_2025_WARMUP.csv.gz` and `SOURCE_DFII10_DERIVED_2014_2025_WARMUP.csv.gz` | G external input/source candidates; require PIT/source convention verification. |
| `G_M10_CRASH_REFERENCE_R50_REL_2017_2025_v1.csv` and `G_LEGACY_MARKET_INTERNALS_REFERENCE_2017_2025_v1.csv` | M10/crash/proxy reference evidence; useful for lineage, not a replacement for D79-B G semantics. |

## Black-Box Status After D93-3B

| Component | Prior D93-3A status | D93-3B update | Forward status |
|---|---|---|---|
| Exact legacy G/GMI/G1-G5 | `LEGACY_MISSING` | Strong source/code/table candidates found | `FORMULA_CANDIDATE_REQUIRES_REVIEW` |
| G control state | Finite proxy / schedule-dependent | Control reference and partial scoring tables found | `FORMULA_BUT_INPUT_REVIEW_REQUIRED` |
| G external inputs | PIT/source unclear | PIT panel and DGS2/DFII10 source candidates found | `FORMULA_BUT_PIT_REVIEW_REQUIRED` |
| M10 crash proxy | Table/proxy lineage | Crash/reference tables found | `M10_PROXY_LINEAGE_CONFIRMED` |
| D79-B G cap mapping | `FORMULA_CONFIRMED` once regime exists | Unchanged | Safe after generated G state exists |
| Selection / Entry | Historical accepted-result dependency | Unchanged by D93-3B | Still blocked; D93-3C next |

## What Is Still Missing For Formula Transparency

G is not yet fully formula-transparent or forward-generatable. The remaining work is:

1. Review `TASK1_G_SCORING_ENGINE_SPEC_v1.md`, `TASK1_G_SCORING_CONTROL_CONFIG_v1.json`, `run_G_scoring_control_v1.py`, and `build_c_g_control.py` line by line.
2. Reconstruct the exact G1-G5 formulas, thresholds, missing-value policy, warmup convention, and output state mapping.
3. Map every G input to a source table with `available_at`, period, source hash, and PIT status.
4. Confirm whether `G_control_state` can be generated for future dates from allowed raw inputs without lookup against historical result tables.
5. Add guard tests that block G from consuming route return, realized PnL, MFE, MAE, first-hit labels, benchmark-relative future outcomes, or accepted-trade ledgers.

## Relationship To M10

D93-3B supports the current Central interpretation:

- G is the intended outer portfolio exposure/mode layer.
- M10 appears to be a crash/proxy/control predecessor or support table in recovered evidence.
- D79-B remains the active diagnostic G mapping only after a generated regime state exists.
- M10 must not be treated as Selection/Entry ranking input or as a substitute for recovered G formula transparency.

## Decision

Preserve D93-3B as a formal G/source recovery checkpoint and continue with D93-3C Selection/Entry lineage repair planning before D93 replay.

D93/D94/D95 remain paused as forward/live claims. D93 may resume only as historical `NON_PIT_DIAGNOSTIC_ONLY` replay with D93-0 through D93-3B caveats attached.
