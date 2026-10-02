# Roadmap

Status: ACTIVE

## Mainline Rule

Run Two mainline consists of six sequential jobs. No parallel core-model jobs are allowed unless explicitly approved.

Every cross-job transition requires a coordinator/review package and explicit user decision. The coordinator may recommend but may not substitute for user approval.

## Job 0 - Planning / Reboot Intake

Purpose: understand Run One, recover validated contracts, audit data, audit skills, propose Run Two architecture, establish job contracts, expose decisions/blockers, and do no model optimization.

Job 0 must not tune models, run formal strategy backtests, use 2026 strategy outcome, mutate Run One, or mutate governance unless bootstrap/governance setup explicitly requires it.

Required work:

- Contract Inheritance Sweep across Data sanity/PIT, Universe, Select, Entry, Profit, Exit, G/Market Safety, Crash State, Crash Permission, Recovery, Allocation/M, Information/I, Sizing, Execution, Benchmark, and version/module ownership.
- Data Meaningfulness Audit using the classifications in `DATA/DATA_CATALOG.md`.
- Skill Inheritance Audit for Run One skill candidates: backup, cleanup-research-artifacts, data, optimize, performance, profit_sum, release, research, rule_audit, workspace-hygiene.
- Architecture Proposal for Run Two module/repo operation.

Conclusion package: Recommended Final, up to 3 meaningful architecture alternatives only if genuine alternatives exist, concise comparison, unresolved user decisions, blockers, and exact next gate.

Stop at `JOB_0_AWAITING_USER_DECISION`.

## Job 1 - Core Trade Model

Fresh source-generated pipeline:

`Universe -> Select -> Entry -> Profit -> Exit -> Independent Trade Ledger`

Do not start from accepted trades.

User-approved Job 1 lane:

- Monster50 is the primary/core Run Two lane.
- Rapid20 is preserved as a secondary lane, challenger, and later combine candidate.
- Job 1 starts with the current rebuilt Monster50 direct-dependency path before formal forward scanner use.

Monster50 Job 1 prerequisites are versioned in `MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json`: raw market/0050 provenance, dated industry membership, monthly-revenue as-of availability, corporate-action price convention, and fresh source-generated Select/Entry logic. D20 Type1/taxonomy/multiplier lineage is legacy-only and not a current prerequisite.

Corporate-action holding-path accounting is governed by `MODEL/Monster50/MONSTER50_CA_PATH_CONVENTION.md`. The contract is defined, but source materialization/replay must pass before crossing PnL is treated as CA-safe.

Use Job 0 inheritance:

- `MUST_PRESERVE_CONTRACT` fixed
- `STRONG_PRIOR_REBUILD` rebuilt from trusted sources
- `CHALLENGEABLE_INCUMBENT` mandatory champion
- genuinely unresolved areas open to new research

### User-approved Job 1 G-conditioning delta

The durable `Job 1 Exogenous G Conditioning` section in `MODEL/MODULE_CONTRACTS.md` owns the user-approved research mechanism. Its dated decision record is archived at `HISTORY/decisions/JOB1_G_CONDITIONING_DELTA_20260910.md`:

- calendar-year partitions are robustness/attribution only and may not select live parameters;
- after the historical G ledger/source/coverage gate passes, Job 1 may consume frozen decision-time TW-G outputs as exogenous branch conditions;
- Monster50, Rapid20, and later alpha branches remain independent and may respond differently to the same G state;
- Job 1 may condition branch-local Select/Entry/Profit/Exit behavior on frozen G;
- G itself may not be redefined or tuned from alpha outcomes;
- Job 1 still does not own allocation, sizing, add/reduce, portfolio exposure, or NAV.

No portfolio compounding, allocation, GIM optimization, or NAV optimization in Job 1.

### Current Job 1 data gates

Monster50's dated-industry reconstruction hard gap is closed. Rapid20 official PIT source certification remains blocked pending complete official OHLCV, independent lifecycle/transfer, discontinuity-event, and 0050 continuity inventories. TW-G's engine and source contracts are frozen, but the remaining 46 sensors require materially populated historical PIT panels before G can be treated as a data-complete historical conditioning ledger. Formal Monster50/Rapid20 rebuild follows its required source/data gates; Job 2 remains subject to explicit user approval.

Primary objective: maximize net expectancy/trade subject to sufficient density, stability, downside control, concentration sanity, execution feasibility, and PIT/source integrity.

End with user gate.

## Job 2 - Portfolio / Market Safety / Allocation / Sizing

Start from selected Job 1 core freeze.

Before formal Job 2 work, close TW-G source/PIT/freeze questions needed for certified Market Safety / G use.

Add:

`Market Safety / G -> Crash -> Recovery -> Allocation / M -> Sizing -> Portfolio / daily NAV`

Job 2 owns portfolio exposure implementation, cross-branch allocation, sizing, add/reduce, and compounding. Job 1's use of frozen G as an exogenous alpha-conditioning input does not transfer those responsibilities into Job 1.

Each calendar year independently starts January 1 with NT$1,000,000 and ends at year-end mark-to-market for 2017-2025.

Measure yearly return, CAGR reference, MDD, capital utilization, idle cash, opportunity loss, turnover, exposure, crash behavior, losing-year behavior, G regime exposure, crash false positives, recovery delay, and missed upside.

End with user gate.

## Job 3 - 0050 Relative Attribution + Integrated Repair

Job 3A is analysis only. Freeze the model and compare Strategy vs formal `0050` Total Return yearly. Attribute root causes across Select, Entry, Profit, Exit, G, Crash, Recovery, Allocation, Sizing, capital utilization, Data/PIT, regime, and module interactions. Do not repair during 3A.

Job 3B permits multi-module changes after 3A attribution where justified by explicit interaction hypothesis.

Requirements: before/after, ablation/contribution where practical, annual impact, PIT sanity, no year-specific exception, no 2026, no hidden G redefinition, and explicit cross-module hypothesis.

Output `INTEGRATED_BASELINE_V1`, then user gate.

## Job 4 - G-Conditioned Recursive Block Optimization

Start from selected `INTEGRATED_BASELINE_V1`.

Global G definition is frozen as `GREEN`, `YELLOW`, `ORANGE`, `RED`.

Job 4 is the later integrated recursive optimization stage across the frozen full stack. It does not supersede the narrower Job 1 permission to use frozen G as an exogenous branch-conditioning state.

G is conditioning state, not optimization target. Downstream parameters may depend on G for Select, Entry, Profit, Exit, Crash behavior, Recovery, Allocation, Sizing, and Execution.

Risk posture should tighten monotonically `GREEN -> YELLOW -> ORANGE -> RED` unless strong evidence justifies a non-monotonic exception.

Within each round:

1. optimize one block at a time with other blocks frozen
2. freeze block winner
3. move to next block
4. full-stack replay
5. compare Round N vs Round N-1
6. independent adversarial review for serious finalist
7. coordinator conclusion
8. user decision

State at each gate:

`JOB_4_ROUND_N_AWAITING_USER_DECISION`

Do not auto-stop. Coordinator should recommend stopping when marginal information/value becomes low.

When return improves with materially worse MDD, robustness, stability, or execution, label:

`TRADEOFF / NOT_CLEAR_WINNER`

## Job 5 - 2026 Sealed Forward Check

Use frozen Job 4 final only.

Open 2026 once for forward/OOS evaluation:

`2026-01-01` through `2026-09-01`

Evaluate return, `0050` relative performance, MDD, capital utilization, action count, execution, regime behavior, and failure attribution.

Do not refit Jobs 1-4 after seeing Job 5 result. If poor, analyze, document, and propose Run 3/future-version hypotheses without retroactively repairing Run Two using 2026.

## Job Gate Standard

Each job should end with Recommended Final, up to 3 meaningful candidates only when real alternatives exist, KPI comparison, robustness, PIT/source status, risk, and next-step implication.

The user explicitly chooses final, candidate, revision, stop, or additional evidence.
