# Job3 T86 Information-Value Test

status: USER_AUTHORIZED_BOUNDED_INFORMATION_VALUE_TEST
task_id: JOB3-T86-INFORMATION-VALUE-TEST-20260925
mainline_job: JOB3
execution_scope: TASK
uses_2026_outcomes: false

## Objective

Measure whether reconstructed trust-qualified TWSE T86 institutional-flow data adds decision-time information beyond the incumbent ret20 ranking.

Compare:
1. existing RET20_PRIORITY_ONLY reference;
2. strongest defensible T86-only ranking score;
3. RET20 + T86 combined ranking score.

This is a bounded information-value test, not a Rescue reopen and not Job4.

## Frozen non-ranking stack

Hold fixed:
- frozen universe;
- frozen Select eligibility;
- Entry;
- Exit;
- G / LIGHT_SWITCH_015;
- OBS10;
- frozen sizing/add-reduce semantics;
- execution;
- one shared cash pool;
- per-code caps;
- no leverage.

Only ranking/capital priority may change.

## T0 — semantic gate

Read:
- DATA/T86_OBSERVED_VERSION_CONTRACT.md
- RESULTS/JOB3_T86_TIMING_REVISION_HISTORICAL_REBUILD_20260925.md
- DATA/derived/job3_t86_rebuild_20260925/terminal_summary.json
- existing ret20/leader Rescue evidence

Do not treat selectType=ALL as a universe expansion.

Legacy/modern semantics:
- comparable modern foreign_net is NA for legacy rows;
- foreign_net_native is regime-specific raw-basis evidence, not automatically comparable across regimes;
- total_net is native-regime total and cross-regime equivalence is not independently proven;
- do not silently bridge semantic regimes.
Use only fields/windows whose decision-time meaning is defensible. Explicit NA/censoring is preferred to assumption.

## T1 — bounded T86 feature family

Build a small interpretable family, not a grid.

Candidate inputs where semantically valid:
- investment trust net flow;
- dealer net flow;
- modern foreign net flow;
- total institutional net only if the exact use avoids unsupported cross-regime continuity;
- 5-session and 20-session cumulative/persistence views;
- normalization by decision-time turnover or another defensible scale;
- cross-sectional percentile/rank.

Use T86 report date t no earlier than its reconstructed earliest-use session.

No future labels/outcomes may enter score construction.

## T2 — separability and incremental information

Leader labels are diagnostic-only.

For 2019 / 2024 / 2025 and available control years report:
- rank correlation / AUC or equivalent;
- top-decile/top-quartile leader enrichment;
- same-date non-leader controls;
- incremental lift over ret20;
- missingness / coverage;
- industry/lane concentration;
- year-to-year consistency.

Pre-declare a center T86 formulation based on source semantics and simple hypothesis, not target-year return maximization.

If center shows real incremental information, test only a bounded weak/center/strong neighbourhood or equivalent three-point transform.

## T3 — three primary ranking comparisons

Mandatory:
- RET20_PRIORITY_ONLY — existing incumbent, reproduce or reference exact prior stateful evidence;
- T86_PRIORITY_ONLY_V1;
- RET20_X_T86_PRIORITY_V1.

The combined score must be a small interpretable continuous/rank construction.
Do not giant-grid relative weights.

If T86 has no incremental separability at all, the task may skip new NAV candidates only if the no-value proof is quantitative and robust; otherwise run the primary NAV comparisons.

## T4 — stateful NAV

Run identical 2017-2025 YEARLY_RESET NAV for serious T86 candidates.

Report:
- annual return / year-end wealth;
- formal 0050 return/excess;
- 2019/2024/2025 gap closure;
- MDD;
- mean utilization / idle cash;
- turnover;
- cap invariants;
- funded entry lots;
- leader top-decile/top-quartile rank capture;
- leader funded rate;
- leader funded-notional share;
- mean/median initial funded fraction;
- same-date non-leader comparison.

No change to lifecycle, replacement, sizing, Add/Reduce or G.

## T5 — causal comparison

Quantify:
- T86-only effect versus frozen ranking baseline where relevant;
- ret20 incumbent effect;
- incremental RET20+T86 effect over ret20;
- whether separability gains actually convert to funded leader exposure/NAV;
- control-year damage;
- parameter-neighbourhood stability.

Do not call diagnostic leader lift a tradable gain unless stateful NAV supports it.

## T6 — terminal package

Produce:
RESULTS/JOB3_T86_INFORMATION_VALUE_TEST_20260925.md

Machine-readable outputs:
DATA/derived/job3_t86_information_value_20260925/

Terminal conclusion exactly one:
1. T86_NO_INCREMENTAL_INFORMATION_VALUE
2. T86_INCREMENTAL_SEPARABILITY_NO_NAV_VALUE
3. T86_INCREMENTAL_INFORMATION_AND_NAV_VALUE_SUPPORTED

For (3), quantify the supported increment but DO NOT automatically reopen Rescue, promote a model, or start Job4. Those remain explicit user decisions.

## Continuous execution

Run T0 -> T6 continuously.
Do not stop after feature construction, separability, a rejected T86 score, or one NAV.
Use GPT-6 Astra + High project runtime already configured.
Do not inspect/use 2026 strategy outcomes.
