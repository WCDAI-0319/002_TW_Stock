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

## Job 4 - Final Integrated Model Search

Job 4 owns the search for the **ultimate integrated model**. A completed bounded
research block inside Job 4 does not terminalize the whole Job unless the user
explicitly accepts a final integrated model or explicitly stops the search.

The completed 2026-09-25 `JOB4-G-CONDITIONED-RECURSIVE-OPTIMIZATION-20260925`
transaction is retained as one negative/diagnostic Job4 research block:
G-conditioned Select, Allocation, Exit, Re-entry and Add/Reduce did not produce a
robust replacement for the Job2 frozen baseline. Its terminal report remains immutable
evidence, but `JOB4_COMPLETE__NO_ROBUST_IMPROVEMENT` applies to that bounded block,
not to the entire ultimate-model search.

### Current Job4 search objective

Start from the canonical frozen incumbent and diagnose where portfolio return leaks
between:

`selection -> entry -> funded capital -> hold/winner participation -> exit -> capital recycle`.

Use the formal 0050 yearly comparison as attribution context only where accounting
basis is comparable. The primary target is a robust integrated architecture, not a
year-specific repair and not a forced 0050 win.

Job4 may:
1. perform return-leakage attribution and counterfactual diagnostics;
2. identify evidence-backed bottlenecks;
3. construct bounded architecture/module interaction repairs;
4. test GLOBAL, G-conditioned, and cross-module mechanisms where causally justified;
5. integrate only supported components into a Final Integrated Candidate;
6. iterate through bounded research waves until either a robust candidate is found or
   the authorized evidence-backed search paths are exhausted.

Job4 must not:
- use calendar-year identity as a live feature;
- use future returns, MFE/MAE, perfect exits, benchmark leaders or other hindsight in
  executable rules;
- create annual special cases;
- reopen frozen G thresholds/sensors/caps without a new user decision;
- read 2026 strategy outcomes;
- perform final module fine-tuning that belongs to Job5.

A serious Job4 finalist must be evaluated across 2017-2025 with yearly-reset NAV,
capital utilization, funded leader exposure, holding/recycling behavior, MDD,
turnover/execution feasibility, PIT/source sanity, robustness to adjacent parameters,
and controls that were helped or harmed.

Job4 ends only at a user gate with one of:
- a recommended **Final Integrated Model** ready to Freeze and hand to Job5;
- up to three material trade-off finalists requiring user selection;
- a documented search-boundary decision if productive authorized paths are exhausted.

## Job 5 - Frozen Final Module Fine-Tuning

Job 5 starts **only after the user selects/freezes the Job4 Final Integrated Model**.

The architecture and major cross-module design are fixed. Job5 performs bounded local
fine-tuning of the frozen final stack, including where applicable:

- Select / ranking thresholds and local transforms
- Entry confirmation/timing
- Profit and Exit local parameters
- Allocation / M
- Sizing and add/reduce local parameters
- Crash / Recovery downstream parameters within already approved source/G semantics
- Portfolio / Execution parameters

Fine-tuning must use one shared rule across years, bounded neighbourhoods, explicit
before/after and robustness evidence, and may not redesign the architecture simply
because a local parameter underperforms.

Job5 ends with a single frozen **Fine-Tuned Final Model** and user gate. 2026 remains
sealed throughout Job5.

## Job 6 - 2026 Sealed Forward Check

Use the frozen Job5 final only.

Open 2026 once for forward/OOS evaluation:

`2026-01-01` through the approved sealed cutoff.

Evaluate return, `0050` relative performance, MDD, capital utilization, action count,
execution, regime behavior, and failure attribution.

Do not refit Jobs 1-5 after seeing Job6 results. If poor, analyze and document future
Run hypotheses without retroactively repairing the evaluated model using 2026.

## Job Gate Standard

Each job should end with Recommended Final, up to 3 meaningful candidates only when real alternatives exist, KPI comparison, robustness, PIT/source status, risk, and next-step implication.

The user explicitly chooses final, candidate, revision, stop, or additional evidence.
