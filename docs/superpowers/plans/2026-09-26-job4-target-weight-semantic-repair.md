# Job4 Target-Weight Semantic Audit and Repair

task_id: JOB4-TARGET-WEIGHT-SEMANTIC-REPAIR-20260926
status: USER_AUTHORIZED
mainline_job: JOB4
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

## User canonical portfolio semantics

At each observable rebalance decision:

1. Current total portfolio NAV is X.
2. G determines total target invested exposure: G × X (for example 0.8X, 0.5X).
3. Every currently valid/investable stock receives a decision-time score I_i × M_i.
4. Normalize positive scores across the complete active target cohort:
   target_notional_i = G × X × (I_i × M_i) / sum_j(I_j × M_j).
5. Compare each code's target notional with its current marked exposure.
6. Positive delta => add/buy; negative delta => reduce/sell; zero target => exit if otherwise executable.
7. Buys and sells are one coherent rebalance transaction using observable execution semantics. Existing holdings do not get permanent priority merely because they already occupy G capacity.
8. G controls total exposure; I×M controls cross-sectional distribution inside that exposure.

This task first restores/tests this baseline semantics. It MUST NOT yet optimize the discretionary add/reduce priority algorithm.

## Why this task exists

Job2 Block E explicitly states its Allocation test is a daily-cohort proxy and leaves cash, overlap, rebalancing and executable NAV to Block G.
Job2 Block F repeats that rebalancing/daily NAV are left to Block G.
The current Block G engine instead:
- pro-rata reduces existing holdings only when gross exceeds G cap;
- computes residual_capital = G×NAV - existing gross;
- funds new entries only from that residual;
- applies allocation fractions only within the new-entry cohort.

That is not equivalent to full-portfolio daily target-weight rebalance.

Run1 itself used independent-trade profit-sum and therefore could not validate portfolio target-weight semantics. The Run1->Run2 bridge verified stateful accounting but did not assert this semantic invariant.

## A. Semantic archaeology — do not guess I/M

Before changing code, reconstruct the intended decision-time I and M meanings from canonical and retained Run1/Run2 evidence.

Read exact pointers only:
- MODEL/ARCHITECTURE.md
- MODEL/JOB2_LIFECYCLE_FREEZE_20260921.yaml
- MODEL/modules/Allocation_M/V2/MODULE_VERSION.json
- MODEL/modules/Sizing/V2/MODULE_VERSION.json
- RESULTS/JOB2_BLOCK_E_PIT_SAFE_ALLOCATION_CANDIDATES_20260921.md
- RESULTS/JOB2_BLOCK_F_PIT_SAFE_SIZING_CANDIDATES_20260921.md
- DATA/derived/job3_attribution/integrated_baseline_20260921_v1/job3_run_one_to_run_two_semantic_bridge.csv
- D79 lineage/recovery evidence and Run1 state ledgers only where needed to determine intended I/M semantics.

Produce an explicit semantic matrix:
source/era, I definition, M definition, availability, whether canonical/promotable, and exact fallback.

Do not invent a missing Run1 score. If canonical frozen M=1 and an intended I is unavailable, state the exact baseline semantics that can be lawfully reconstructed and run both:
- strict currently-canonical target-weight baseline;
- any recoverable Run1-intent target-weight comparator that is source/PIT valid and explicitly research-only.

## B. Implement a separate target-weight engine

Do not overwrite the old engine or old evidence.

Create a separately versioned research engine with:
- full active-cohort target recomputation;
- code-level aggregation of overlapping lots/signals before target comparison where semantics require;
- target deltas at observable rebalance boundaries;
- sells/reductions and buys/adds in deterministic event order;
- no leverage;
- total gross <= executable G cap except explicitly accounted untradable locked exposure;
- first-tradable-open treatment for untradable reductions;
- fractional zero-cost research execution initially, matching existing baseline assumptions;
- YEARLY_RESET accounting;
- immutable 2026 seal.

Important: distinguish lifecycle validity from portfolio target. A code whose frozen Profit/Exit rule says the position is no longer valid cannot be kept merely because its I×M score is positive. Conversely, an already-valid active code and a newly valid code compete in the same target allocation pool.

## C. Mandatory semantic tests

RED -> GREEN tests must prove:

1. Full deployment: with valid positive-score names and G=0.8, target gross converges to 0.8×NAV when executable.
2. New stronger candidate at full G: if a new name enters while gross already equals G×NAV, the engine reduces existing targets and funds the new target; it does not require residual cash.
3. Score change: if A score falls and B rises, A is reduced and B is increased while total target gross remains G×NAV.
4. Equal scores: N valid names receive equal target exposure under equal I×M.
5. G change: 0.8 -> 0.5 reduces aggregate targets proportionally; 0.5 -> 0.8 expands them.
6. Code overlap: multiple identities for one code do not grant duplicate full target capital.
7. Exit invalidation: a lifecycle-invalid code gets target zero and capital is redistributed.
8. Untradable reduction: impossible sell remains locked and reduces deployable residual without fabricated proceeds.
9. No same-day lookahead: decision at t executes no earlier than the approved observable execution boundary.
10. Permutation invariance: candidate input ordering cannot change targets.
11. Conservation: target notionals sum to executable G×NAV subject only to documented locked/untradable constraints.
12. No 2026 data path.

Also create a regression test demonstrating that the OLD residual-capital engine fails test #2. Preserve it as diagnostic evidence; do not alter historical results.

## D. 2017-2025 clean replay

First run with the SAME frozen upstream stack:
- same universe/Select;
- same Entry;
- same Profit/Exit;
- same G COMPOSITION_027 / LIGHT_SWITCH_015;
- same OBS10 / first-tradable semantics;
- same lawful I/M inputs identified in A;
- ONLY portfolio rebalance semantics change.

Run 2017-2025 YEARLY_RESET.

Compare:
- old residual-capacity engine;
- corrected target-weight engine;
- formal 0050 total return (qualified where accounting parity differs).

Required yearly metrics:
return, effect vs old engine, 0050 gap, MDD, utilization, idle cash, turnover, action count, gross/G utilization, cap/locked exposure, number of target increases/decreases, capital redistributed from existing to new/stronger codes.

For 2019/2024/2025 additionally report:
- leader code ever signaled;
- leader code ever held;
- daily leader exposure share;
- average/peak leader portfolio weight;
- capital-days in leaders vs non-leaders;
- new leader funded while already at G-cap;
- amount reallocated from weaker holdings;
- entry timing;
- hold coverage;
- exit reason and post-exit continuation diagnostic.

Do NOT use identity-level funded_rate as a proxy for “leader was not bought.”

## E. Re-evaluate prior conclusions

After the corrected replay, classify prior Job2/3/4 findings:

- UNAFFECTED: upstream signal/Select/Entry/Profit/Exit evidence not dependent on portfolio routing.
- NEEDS_REPLAY: Allocation, Sizing, Add/Reduce, Replacement, capital routing, leader funded/notional conversion, G-cap opportunity-cost conclusions, integrated NAV.
- INVALIDATED: any conclusion whose causal interpretation relied on residual-capacity behavior.

Specifically explain why earlier audits missed the mismatch:
- E/F proxy ownership handoff;
- Block G acceptance tests focused on executable cash/cap/timing rather than full target-weight semantics;
- Run1 independent-trade accounting lacked portfolio allocation semantics;
- later Replacement/Add-Reduce research treated symptoms as candidate features instead of testing the base rebalance contract.

## F. Inventory evidence for NEXT add/reduce algorithm — no tuning yet

After the clean target-weight replay, inventory existing decision-time data that could support a smarter rebalance-priority/turnover algorithm.

At minimum assess availability/PIT of:
- I×M score delta;
- ret10/ret20 and trend deterioration;
- volatility/trend quality;
- volume acceleration;
- revenue confirmation;
- repeat-signal/strengthening;
- current unrealized P&L using only current observable price and cost basis;
- profit relative to portfolio/holding cohort average;
- holding age;
- distance from target;
- exit/warning state;
- liquidity/turnover cost proxy.

Do not yet optimize “sell worst chart first” or “trim above-average profit first.” Produce hypotheses and interaction matrix for the next task:
- target-weight delta × trend deterioration;
- target-weight delta × profit state;
- target-weight delta × conviction change;
- turnover penalty / no-trade band;
- priority of reductions when sells are constrained;
- priority of adds when cash/execution is constrained.

This next algorithm must be an execution/turnover optimizer around the target-weight objective, not a replacement for G×I×M target semantics.

## Outputs

RESULTS/JOB4_TARGET_WEIGHT_SEMANTIC_REPAIR_20260926.md
DATA/derived/job4_target_weight_repair_20260926/

Include:
- semantic ownership matrix;
- old-vs-intended engine diff;
- RED/GREEN tests;
- 2017-2025 yearly comparison;
- 2019/2024/2025 code/episode/daily-exposure leader audit;
- prior-conclusion impact matrix;
- next add/reduce algorithm evidence inventory and interaction matrix;
- exact code/evidence lineage.

Terminal:
JOB4_TARGET_WEIGHT_BASELINE_REBUILT__AWAITING_ALGORITHM_TUNE
or
JOB4_TARGET_WEIGHT_SEMANTICS_BLOCKED__EXACT_MISSING_AUTHORITY

Do not Freeze the prior Job4 finalist in this task.
Do not start Job5/Job6.
Do not read 2026.
