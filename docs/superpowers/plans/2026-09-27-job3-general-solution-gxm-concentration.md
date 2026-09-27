# Job3 General Solution — G Participation × I/M Concentration × Loser Dilution

status: COMPLETE__JOB3_GENERAL_SOLUTION_V1__AWAITING_USER_GATE
planned_task_id: JOB3-GENERAL-SOLUTION-GXM-CONCENTRATION-20260927
mainline_job: JOB3
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

## Objective

Find a year-agnostic general solution before execution fine-tuning.

Use the corrected full-cohort target-weight engine as a hard semantic invariant:

NAV X -> G×X total exposure -> normalized positive I×M targets.

Do not optimize Add/Reduce action count in this Job. That belongs to Job3.5.

## Starting evidence

Use as research references, not frozen truth:
- corrected target-weight equal-I/M baseline;
- RET20_M × ALLOCATION034_M × REVENUE_I;
- Dynamic prior-close Trend20 lifecycle;
- leader exposure / bottom-half drag / PnL concentration evidence;
- existing G ledger and formal 0050 diagnostics.

The previous residual-capacity engine and any capital-blocking interpretation based on it are historical diagnostics only.

## Phase 1 — exact causal attribution

For every invested year 2018-2025, decompose:

1. G participation:
   - average formal G cap;
   - actual gross / NAV;
   - gross / allowed G cap;
   - qualified return drag from lower total exposure;
   - RED/ORANGE/YELLOW contribution and transition timing.

2. I/M concentration:
   - target-weight distribution;
   - effective number of holdings / HHI;
   - top-decile/top-quartile score capital share;
   - leader/non-leader capital-day share;
   - bottom-half P&L drag.

3. Lifecycle:
   - valid holding coverage;
   - exit reason;
   - current dynamic-lifecycle contribution;
   - post-exit continuation diagnostic only.

2019/2024/2025 are diagnostic years, not fitting keys. 2018/2020/2021/2022/2023 are mandatory controls.

## Phase 2 — G participation axis

First run diagnostics that isolate G's opportunity cost while holding all stock-level logic fixed.

Required cells:
- current frozen G;
- no-G-cap diagnostic upper-bound (non-promotable; quantify total participation ceiling);
- bounded monotonic relaxed-G candidates with Red remaining zero and no hidden alpha feedback;
- matched current-G controls.

Do not select a relaxed G rule simply because it helps bull years. Report 2022, MDD, false-risk exposure, utilization and recovery behavior.

If G relaxation is not robust, retain current G.

## Phase 3 — I/M discrimination and loser dilution axis

Hold G fixed at the Phase-2 selected research setting for this axis, and test bounded decision-time concentration families.

Required families:
- current ret20 / Allocation034 / Revenue-I reference;
- continuous score-power concentration neighbourhood;
- low-conviction down-weighting;
- low-conviction exclusion only if decision-time separability supports it;
- at least one simpler matched control.

Do not hard-code hindsight Top-N or realized leader identity.

Before NAV, measure whether eventual bottom-half P&L names are separable at decision time using only already-available fields:
- ret10/ret20;
- trend quality / efficiency;
- volatility;
- volume acceleration;
- revenue confirmation;
- repeat-signal strength;
- lane/tier/current warning state.

Outcome labels are diagnostic/training evidence only and may never enter live inference.

## Phase 4 — 2D G × concentration causal matrix

Cross only supported G and I/M candidates.

At minimum preserve:
- current G × current I/M;
- current G × concentrated I/M;
- selected G × current I/M;
- selected G × concentrated I/M.

Report:
- standalone G effect;
- standalone concentration effect;
- interaction residual;
- yearly return;
- MDD;
- leader capital-day exposure;
- nonleader/bottom-half drag;
- effective holdings;
- utilization.

No giant grid.

## Phase 5 — lifecycle interaction

Keep Dynamic Trend20 as incumbent.

Only if Phase 4 changes the capital distribution materially, retest a bounded lifecycle neighbourhood to verify the old lifecycle choice still holds under the new concentration/exposure architecture.

No broad Exit search.

## Phase 6 — General Solution validation

Pin at most three finalists.

Run:
- 2017-2025 YEARLY_RESET;
- strongest-year exclusion;
- target-year exclusions;
- expanding chronology / reuse-aware validation;
- adjacent parameter sensitivity;
- G-state occupancy/support;
- concentration and effective holdings;
- MDD/utilization;
- leader exposure and bottom-half P&L drag;
- zero-cost baseline plus labeled cost sensitivity;
- PIT/source and execution invariant audit.

## Required output

RESULTS/JOB3_GENERAL_SOLUTION_GXM_CONCENTRATION_20260927.md
DATA/derived/job3_general_solution_20260927/

Terminal outcomes:
1. JOB3_GENERAL_SOLUTION_V1__AWAITING_USER_GATE
2. JOB3_GENERAL_SOLUTION_TRADEOFFS__AWAITING_USER_DECISION
3. JOB3_GENERAL_SOLUTION_SEARCH_BUDGET_EXHAUSTED__NO_ROBUST_WINNER

The selected result is a research-pinned GENERAL_SOLUTION_V1, not a production Freeze.

## Job3.5 handoff

Job3.5 receives the selected Job3 target architecture and may optimize:
- no-trade / hysteresis;
- minimum delta/notional;
- batching;
- action budgets;
- turnover penalties;
- liquidity-aware execution;
- opportunistic target-delta × conviction/trend/profit-state Add/Reduce.

Job3.5 must preserve the Job3 target-weight objective and separately report:
- return;
- action count;
- turnover;
- tracking error;
- cost/slippage sensitivity;
- operational burden.

## Boundaries

- no Add/Reduce action-count optimization in Job3;
- no year/date live feature;
- no future return, leader label, MFE/MAE or perfect exit in live rules;
- no 2026;
- no Job4/5/6;
- no automatic Freeze.
