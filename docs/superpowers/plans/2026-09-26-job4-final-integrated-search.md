# Job4 Final Integrated Model Search — Return Leakage to Final Candidate

task_id: JOB4-FINAL-INTEGRATED-MODEL-SEARCH-20260926
status: USER_AUTHORIZED
mainline_job: JOB4
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

## Goal

Find a robust Final Integrated Model for Job4. Do not fine-tune locally yet; that belongs to Job5.

The completed G-conditioned block is evidence, not the end of Job4. Start from the canonical Job2 frozen incumbent and explain/repair return leakage through:

selection -> entry -> funded capital -> holding/winner participation -> exit -> capital recycle.

Run continuously through attribution, targeted repair, integration and validation. Do not stop after one failed mechanism, one family, one wave, or one finalist.

## A. Foundation and accounting parity

1. Reproduce the frozen Job2 yearly-reset stream exactly.
2. Reconcile the formal 0050 total-return benchmark and the strategy accounting basis.
3. If the strategy can be upgraded to source-backed dividend/corporate-action total-return accounting without changing decision rules, create a separately versioned research accounting replay and use the same basis for incumbent and all challengers.
4. If exact parity remains unavailable, preserve the qualified benchmark comparison and do not use the mismatch to invent alpha.
5. Keep 2026 sealed.

## B. Return-leakage attribution

For every invested year 2018-2025, with emphasis on but no special-case fitting to 2019/2024/2025, decompose opportunity and realized portfolio return through:

- eligible/selectable opportunity pool;
- selected/ranked identities;
- entries actually funded;
- initial funded fraction / notional;
- subsequent capital additions/reductions;
- time invested and idle cash;
- winner participation / funded-notional share;
- hold duration and early/late exit;
- post-exit capital recycle delay and next-best opportunity;
- G/cap constraints and locked exposure;
- execution/action/cash constraints.

Use hindsight only for diagnostics/counterfactual attribution, never as a live rule input.

Build paired counterfactual waterfalls. At minimum estimate:
- selection leakage;
- entry-timing leakage;
- funding/allocation leakage;
- hold/exit leakage;
- recycle/cash leakage;
- safety/G constraint cost;
- execution feasibility cost.

Avoid double counting: counterfactual increments must have a declared order and interaction/residual term.

## C. Bottleneck decision

Rank bottlenecks by:
1. repeatability across years;
2. economic size;
3. decision-time observability;
4. causal plausibility;
5. repairability without hindsight;
6. robustness/control-year damage.

Do not rank by target-year gain alone.

Select up to three evidence-backed architecture repair families. The executor may choose the families after attribution, but must preregister the exact live rule and bounded neighbourhood before reading its candidate NAV.

Possible families include, only if attribution supports them:
- global ranking/select architecture;
- entry timing / confirmation;
- capital concentration / allocation / initial sizing;
- winner hold / exit architecture;
- capital recycle / replacement routing;
- interaction between the above;
- execution-aware priority.

Previously rejected mechanisms may re-enter only if the new attribution gives a different causal hypothesis. T86 and G-conditioning are not mandatory.

## D. Repair waves

Run up to three bounded research waves in the same ROADMAP_JOB lock.

Each wave:
1. preregister live rule and controls;
2. run simple GLOBAL/control version and any justified conditioned version;
3. isolate the component effect;
4. run 2017-2025 yearly-reset stateful NAV;
5. keep at most two survivors;
6. integrate only supported components;
7. record rejection reason and continue.

No giant grid. Use center plus at most two adjacent variants per continuous parameter family.

If the first wave finds no survivor, do not terminalize immediately: continue to the next highest-ranked independent bottleneck. Stop research only when all preregistered, evidence-backed in-scope bottleneck families in the three-wave budget have been evaluated or a robust Final Integrated Candidate has emerged.

## E. Final candidate criteria and validation

A serious finalist must:
- improve the incumbent on a broad multi-year basis, not one exceptional year;
- not depend on year/date identity;
- survive removal of its strongest contributing year;
- have a stable adjacent parameter neighbourhood;
- avoid material degradation of MDD/execution/capital feasibility without explicit trade-off;
- show that improved ranking/selection actually converts to funded capital and realized NAV;
- pass shared-cash, G/cap, event-order, no-leverage and PIT invariants;
- preserve 2026 seal.

Validation:
- 2017-2025 yearly-reset full replay;
- leave-one-year-out and strongest-year exclusion;
- target-year exclusion diagnostics for 2019/2024/2025 without target-year tuning;
- expanding chronology/reuse-aware validation;
- adjacent-parameter sensitivity;
- concentration, utilization, idle cash, turnover, action count and locked exposure;
- matched simpler/global controls;
- benchmark/accounting parity status;
- independent adversarial review when available.

Do not call reused historical validation independent untouched OOS.

## F. Outputs

Primary:
RESULTS/JOB4_FINAL_INTEGRATED_MODEL_SEARCH_20260926.md

Machine evidence:
DATA/derived/job4_final_integrated_20260926/

Required:
- baseline/accounting manifest;
- leakage waterfall by year and aggregate;
- bottleneck ranking;
- candidate registry;
- rejection ledger;
- module/interaction causal tables;
- yearly KPI matrix;
- robustness package;
- final verification;
- exact lineage from incumbent to finalist.

Terminal outcome exactly one:
1. JOB4_FINAL_MODEL_CANDIDATE__AWAITING_USER_FREEZE
2. JOB4_FINAL_MODEL_TRADEOFF_CANDIDATES__AWAITING_USER_DECISION
3. JOB4_FINAL_SEARCH_BUDGET_EXHAUSTED__NO_ROBUST_CANDIDATE

Outcome (3) must state exactly which bottleneck families were tested and what remains outside scope. It does not mean an exhaustive mathematical impossibility.

## Boundaries

- Job1/Job2 freeze history and Job3/previous Job4 block evidence remain immutable.
- Job5 fine-tuning is not authorized.
- Job6/2026 forward evaluation is not authorized.
- No 2026 strategy outcomes.
- No year-specific exception.
- No future-return/MFE/perfect-exit input to live rules.
- No G definition/cap changes without a new user decision.
- No automatic Freeze. Final candidate selection/Freeze remains the user gate.

## Continuous execution

Acquire one ROADMAP_JOB lock and run A -> F continuously.
Internal checkpoints are durable evidence, not user-facing stop gates.
If interrupted by environment/session loss, resume the same task/lock from the latest durable checkpoint.
