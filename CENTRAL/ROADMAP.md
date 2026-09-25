# Roadmap

Status: ACTIVE

## Mainline Rule

Run Two mainline consists of six sequential jobs. No parallel core-model jobs are allowed unless explicitly approved.

Every cross-job transition requires a coordinator/review package and explicit user decision. The coordinator may recommend but may not substitute for user approval.

Roadmap Job, execution task, and user gate are distinct: the six Jobs are mainline units, tasks are traceable bounded work inside the active Job Contract, and only a cross-Job transition or a decision reserved outside that Contract is a normal user gate. A completed Job may receive a bounded evidence-only drill-down; it cannot alter a frozen conclusion, current authority, or Roadmap progression without an explicit user-authorized revision/reopen.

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

### Job 1 core baseline and later G interface

Job 1 owns only the pure core baseline: `Universe -> Select -> Entry -> Profit -> Exit -> Independent Trade Ledger`. It must not optimize, select, or tune alpha rules as a function of G. Calendar-year partitions are robustness/attribution only and may not select live parameters.

F1 remains frozen and provisional solely as a future Job 2/Job 4 compatibility interface. It is not an active Job 1 alpha input and may not be retuned here. Monster50, Rapid20, and future alpha branches remain independently governed. Formal G/Market Safety, Crash, Recovery, allocation, sizing, exposure, and NAV begin in Job 2; G-conditioned alpha-rule interaction and Green/Yellow/Orange/Red sensitivity belong exclusively to Job 4.

No portfolio compounding, allocation, GIM optimization, or NAV optimization in Job 1.

### Job 1 closure and data gates

Job1 research is closed at `MODEL/JOB1_RESEARCH_FREEZE.yaml` with status `JOB1_RESEARCH_COMPLETE_FROZEN__RESEARCH_ONLY__NOT_PIT_CERTIFIED__2026_SEALED`. Its selectors, thresholds, tiers, exits, labels, and independent-trade accounting must not be reopened by source/PIT blockers.

Rapid20 formal source certification remains blocked pending complete official OHLCV, independent lifecycle/transfer, discontinuity-event, and 0050 continuity inventories. TW-G source/PIT truth is the JOB2A4 reconciliation: 69 conceptual sensors, 34 deterministic/replay-backed `HISTORICAL_VERIFIED_RECONSTRUCTION`, 1 `PARTIAL`, and 34 `PENDING`. The Balanced Engine-Aligned formal predicate is selected, but P5/P7 complete-year breadth fails; the Job2 G gate therefore remains `JOB2_G_GATE_BLOCKED`.

## Job 2 - Portfolio / Market Safety / Allocation / Sizing

Start from `MODEL/LATEST_MODEL.md` as the current Module Version composition. `MODEL/JOB1_RESEARCH_FREEZE.yaml` and `MODEL/JOB2_ENTRY_OWNERSHIP_CONTRACT.yaml` remain frozen boundary/pin evidence; they do not substitute for current Version ownership.

Before formal Job 2 work, close TW-G source/PIT/freeze questions needed for certified Market Safety / G use.

`Market Safety / G -> causal stacking / cross-lane confirmation -> Crash -> Recovery -> Allocation / M -> Sizing -> Portfolio / daily NAV`

Job 2 owns causal stacking/confirmation, portfolio exposure implementation, cross-branch allocation, sizing, add/reduce, and compounding. Frozen Job1 identities may support causal stacking only; no base selector or exit retune is permitted. Job 1 has no G-conditioned alpha-rule permission; G-conditioned interaction remains Job4 ownership.

Current entry state is `JOB2_G_GATE_BLOCKED`; only Block A may proceed after an explicit task authorization. Blocks B-G cannot start merely because a deterministic research ledger exists.

Each calendar year independently starts January 1 with NT$1,000,000 and ends at year-end mark-to-market for 2017-2025.

Measure yearly return, CAGR reference, MDD, capital utilization, idle cash, opportunity loss, turnover, exposure, crash behavior, losing-year behavior, G regime exposure, crash false positives, recovery delay, and missed upside.

End with user gate.

## Job 3 - 0050 Relative Attribution + Integrated Repair

Job 3A is analysis only. Freeze the model and compare Strategy vs formal `0050` Total Return yearly. Attribute root causes across Select, Entry, Profit, Exit, G, Crash, Recovery, Allocation, Sizing, capital utilization, Data/PIT, regime, and module interactions. Do not repair during 3A.

Job 3B permits multi-module changes after 3A attribution where justified by explicit interaction hypothesis.

Requirements: before/after, ablation/contribution where practical, annual impact, PIT sanity, no year-specific exception, no 2026, no hidden G redefinition, and explicit cross-module hypothesis.

Output `INTEGRATED_BASELINE_V1`, then user gate.

## Job 4 - G-Conditioned Recursive Block Optimization

### Authorized one-shot execution — 2026-09-25

User authorization is recorded in `CENTRAL/MAINLINE_AUTHORIZATION.json` and the
sole operative envelope is `CENTRAL/ACTIVE_JOB_CONTRACT.json`. This activation
supersedes the ordinary per-round user wait only for the bounded one-shot plan at
`docs/superpowers/plans/2026-09-25-job4-execution-plan.md`: one ROADMAP_JOB lock
executes FOUNDATION, ROUND1_MODULES, ROUND2_INTERACTIONS, ROUND3_VALIDATION and
FINAL_PACKAGE continuously. Internal round checkpoints are evidence, not gates.
Freeze/adoption and Job5/2026 remain explicit user decisions.

Start from selected `INTEGRATED_BASELINE_V1`.

Global G definition is frozen as `GREEN`, `YELLOW`, `ORANGE`, `RED`.

Job 4 is the later integrated recursive optimization stage across the frozen full stack. It exclusively owns approved G-conditioned cross-module interactions, including Green/Yellow/Orange/Red sensitivity for Select, Entry, Profit, Exit, Crash, Recovery, Allocation, Sizing, and Execution.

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
