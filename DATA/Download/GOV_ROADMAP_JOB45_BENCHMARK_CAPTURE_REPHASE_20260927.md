# Roadmap Rephase: Job4 Before Job4.5 + Benchmark-Capture Root Cause

status: USER_AUTHORIZED_TRANSITION
task_id: GOV-ROADMAP-JOB45-BENCHMARK-CAPTURE-REPHASE-20260927
task_class: architecture_review
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
mainline_job: JOB3
uses_2026_outcomes: false
execution_scope: TASK

## User authorization

User explicitly changed the roadmap on 2026-09-27:

- remove Job3.5 as a stage between Job3 and Job4;
- move the former Job3.5 scope to a new Job4.5;
- run Job4 first;
- Job4.5 runs only after Job4 completes;
- preserve Job5 and Job6 sequencing unless required wording changes are needed for consistency.

This task is governance-only. Do not execute Job4 or Job4.5 in this transaction.

## Exact starting state

Expected origin/main:
b14955b51254336d09dacebf4dccc9b0b5d230c8

Expected origin/gpt-dispatch parent before this ingress:
b158e30390d952706aa548f26e708a282293edc5

Before mutation:
- fetch origin/main and origin/gpt-dispatch;
- require exact expected main SHA or STOP;
- require no RUNNING owner;
- require clean worktree;
- do not reset/rebase/force;
- use scoped backup before governance mutation.

## Required roadmap semantics

### Job3

Job3 remains complete at JOB3FBM with FRONT_MIDDLE_BACK as RESEARCH_CANDIDATE / PIT_PROXY_RESEARCH_ONLY.

Do not reopen Job3 merely because Job4 investigates residual benchmark-capture weakness.

### Job4 — Final Alpha/Exposure Architecture Integration + Robustness

Job4 starts from the user-accepted Job3 general-solution candidate.

Job4 owns final architecture-level integration and adversarial robustness BEFORE execution-policy optimization.

Job4 must NOT optimize:
- Add/Reduce action policy;
- hysteresis/no-trade bands;
- batching/scheduled rebalancing;
- action budget;
- minimum target delta/notional execution triggers;
- turnover penalty as an execution policy;
- liquidity-aware order priority;
- execution scheduling.

Those move to Job4.5.

Job4 output is a PRE-EXECUTION FINALIST / alpha-exposure architecture candidate, not yet the Final Integrated Model ready for Freeze.

### Mandatory Job4 benchmark-capture root-cause block

The completed Job3 FRONT/MIDDLE/BACK research improved the model versus its matched baseline in 2019, 2024, and 2025, but only modestly:

- 2019: BASE 17.63% -> FMB 18.71%, +1.08 pp improvement; 0050 36.13%, residual deficit about -17.42 pp.
- 2024: BASE 15.31% -> FMB 16.34%, +1.03 pp improvement; 0050 49.28%, residual deficit about -32.94 pp.
- 2025: BASE 5.72% -> FMB 7.72%, +2.00 pp improvement; 0050 38.05%, residual deficit about -30.33 pp.

Therefore Job4 MUST explicitly diagnose why the residual benchmark-capture gap remains after all three Job3 layers.

At minimum decompose, using diagnostics/counterfactuals without introducing hindsight into live rules:

1. OUTER G / market participation:
   - actual gross utilization vs allowed G utilization;
   - idle cash/opportunity loss;
   - full-G or bounded exposure counterfactuals where legal;
   - quantify how much of each annual 0050 deficit can be attributed to exposure level rather than stock selection.

Known diagnostic starting facts from matched FMB replay:
- 2019 mean gross utilization ~76.3%;
- 2024 ~76.5%;
- 2025 ~81.1%;
while mean G-cap utilization is near the allowed cap.
This means FRONT/MIDDLE/BACK cannot by themselves close an outer-G participation gap.

2. SELECTION / BENCHMARK CAPTURE:
   - whether selected universe/holdings captured the strongest contemporaneous benchmark drivers;
   - sector/industry/size concentration where decision-time/source-safe diagnostics exist;
   - distinguish universe miss, selector miss, and target-allocation miss.

3. CONCENTRATION / CAPITAL ROUTING:
   - effective holdings and capital share in high-score cohorts;
   - whether remaining breadth still dilutes strong names;
   - distinguish decision-time score weakness from insufficient transform strength.

4. LIFECYCLE:
   - whether winners were exited/underheld too early;
   - whether weak names consumed capital too long;
   - use observable decision-time diagnostics only for executable proposals.

5. INTERACTIONS:
   - G exposure x selection;
   - G exposure x concentration;
   - selection x concentration;
   - concentration x lifecycle;
   - G x concentration x lifecycle where supported.

6. COST/EXECUTION DIAGNOSTIC ONLY:
   - Job4 may measure turnover/action burden and modeled cost sensitivity as diagnostics;
   - it must not optimize execution policy before Job4.5.

Job4 must report a residual-gap attribution for 2019/2024/2025 and determine whether the weakness is primarily:
- participation/exposure;
- universe/selection;
- concentration/capital routing;
- lifecycle;
- interaction;
- unresolved data/PIT limitation.

Do not use calendar-year identity as a live rule. These years are diagnostics, not fitting keys.

### Job4.5 — Add/Reduce, Action Burden, Execution and Cost Optimization

Move the complete former Job3.5 scope here.

Job4.5 starts only after Job4 selects the pre-execution alpha/exposure architecture.

The Job4 architecture is fixed unless an implementation defect invalidates it.

Track A — Execution efficiency:
- action count;
- turnover;
- hysteresis/no-trade bands;
- minimum notional/target-delta triggers;
- batching/scheduled rebalance;
- action budgets;
- turnover penalties;
- liquidity feasibility/priority;
- estimated cost/slippage;
- tracking error to Job4 target portfolio.

Track B — Opportunistic Add/Reduce:
- bounded decision-time overlay using target delta x conviction/trend/profit/repeat signal/holding age/warning state;
- compare exact-target execution, efficiency-only control, and Add/Reduce overlay;
- future returns, MFE/MAE, perfect exit and post-exit outcomes remain diagnostic only.

Job4.5 output:
- selected execution/rebalance/Add-Reduce policy or material Pareto finalists;
- one Final Integrated Model ready for explicit user Freeze only after alpha/exposure architecture + execution policy are integrated and validated.

### Job5

Job5 starts only after explicit user Freeze of the Job4.5 Final Integrated Model.

Job5 remains bounded local parameter fine-tuning of the frozen architecture/policy.
Do not use Job5 to reopen architecture search.

### Job6

Unchanged:
- sealed 2026 forward check;
- use only the frozen Job5 final;
- 2026 remains sealed before Job6.

## Authority synchronization

Reconcile at minimum:
- CENTRAL/ROADMAP.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/MAINLINE_AUTHORIZATION.json
- CENTRAL/ACTIVE_JOB_CONTRACT.json only if required to remove stale Job3.5 transition wording without altering completed Job3 evidence
- MODEL/ARCHITECTURE.md where Job3.5/Job4 ownership text exists
- README/AGENTS only if their concise routing text becomes stale
- affected tests/policies validating roadmap phase ownership

Search only exact affected pointers/strings; no broad repo rescan.

Required end state:
- Job3 complete / JOB3FBM remains current user gate;
- Job3.5 no longer exists as active roadmap substage;
- Job4 is pre-execution architecture integration/robustness;
- Job4.5 owns former Job3.5 execution scope;
- Job5 Freeze prerequisite points to Job4.5 Final Integrated Model;
- Job6 unchanged;
- Job4/4.5 are not automatically authorized by this governance transaction unless the user separately authorizes transition after review.

## Jev / readiness / runtime requirements

Use the newly operationalized lifecycle:
- TASK_START_CONTEXT;
- INTERACTION_REVIEW;
- TERMINAL_UNRESOLVED_RISK;
- NEXT_RUNTIME_RECOMMENDATION;
plus any other applicable checkpoint.

If Jev is unavailable, record explicit skip/fallback rather than fabricating output.

Terminal package must include next-run GPT/Codex runtime recommendation for the immediate next decision/task.

## Verification

- targeted roadmap/authority tests;
- governance/rule/reference/model-dependency checks required by changed scope;
- stale-pointer search for Job3.5 ownership wording;
- exact ownership consistency;
- git diff --check;
- push through legal terminal workflow;
- exact pushed-SHA governance CI success;
- ACK this same governance task COMPLETE.

## Terminal behavior

STOP after governance COMPLETE.

Do NOT:
- execute Job4;
- execute Job4.5;
- Freeze/promote;
- inspect 2026 outcomes;
- delete/move quarantine/archive evidence.
