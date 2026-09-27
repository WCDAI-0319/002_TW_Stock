# Roadmap

Status: ACTIVE

## Mainline Rule

Run Two mainline consists of Jobs 0–6. Job 4.5 is a bounded substage between Job 4 and Job 5. No parallel core-model jobs are allowed unless explicitly approved.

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

F1 remains frozen and provisional solely as a future downstream compatibility interface. It is not an active Job 1 alpha input and may not be retuned here. Monster50, Rapid20, and future alpha branches remain independently governed. Formal G/Market Safety, Crash, Recovery, allocation, sizing, exposure, and NAV begin in Job 2. The current Roadmap assigns bounded, year-agnostic downstream G participation and G x I/M/lifecycle research to Job 3, with final integration and adversarial robustness in Job 4; no downstream research may redefine or tune G from alpha outcomes.

No portfolio compounding, allocation, GIM optimization, or NAV optimization in Job 1.

### Job 1 closure and data gates

Job1 research is closed at `MODEL/JOB1_RESEARCH_FREEZE.yaml` with status `JOB1_RESEARCH_COMPLETE_FROZEN__RESEARCH_ONLY__NOT_PIT_CERTIFIED__2026_SEALED`. Its selectors, thresholds, tiers, exits, labels, and independent-trade accounting must not be reopened by source/PIT blockers.

Rapid20 formal source certification remains blocked pending complete official OHLCV, independent lifecycle/transfer, discontinuity-event, and 0050 continuity inventories. TW-G source/PIT truth is the JOB2A4 reconciliation: 69 conceptual sensors, 34 deterministic/replay-backed `HISTORICAL_VERIFIED_RECONSTRUCTION`, 1 `PARTIAL`, and 34 `PENDING`. The Balanced Engine-Aligned formal predicate is selected, but P5/P7 complete-year breadth fails; the Job2 G gate therefore remains `JOB2_G_GATE_BLOCKED`.

## Job 2 - Portfolio / Market Safety / Allocation / Sizing

Start from `MODEL/LATEST_MODEL.md` as the current Module Version composition. `MODEL/JOB1_RESEARCH_FREEZE.yaml` and `MODEL/JOB2_ENTRY_OWNERSHIP_CONTRACT.yaml` remain frozen boundary/pin evidence; they do not substitute for current Version ownership.

Before formal Job 2 work, close TW-G source/PIT/freeze questions needed for certified Market Safety / G use.

`Market Safety / G -> causal stacking / cross-lane confirmation -> Crash -> Recovery -> Allocation / M -> Sizing -> Portfolio / daily NAV`

Job 2 owns causal stacking/confirmation, portfolio exposure implementation, cross-branch allocation, sizing, add/reduce, and compounding. Frozen Job1 identities may support causal stacking only; no base selector or exit retune is permitted. Job 1 has no G-conditioned alpha-rule permission. Under the current rephase, completed Job 3 owns bounded downstream G participation and interaction research for the general solution; Job 4 owns pre-execution alpha/exposure integration, residual benchmark-capture attribution, and robustness; Job 4.5 owns execution and Add/Reduce optimization. None may redefine frozen G.

Current entry state is `JOB2_G_GATE_BLOCKED`; only Block A may proceed after an explicit task authorization. Blocks B-G cannot start merely because a deterministic research ledger exists.

Each calendar year independently starts January 1 with NT$1,000,000 and ends at year-end mark-to-market for 2017-2025.

Measure yearly return, CAGR reference, MDD, capital utilization, idle cash, opportunity loss, turnover, exposure, crash behavior, losing-year behavior, G regime exposure, crash false positives, recovery delay, and missed upside.

End with user gate.

## Job 3 - General Solution / Alpha + Exposure Architecture

Job 3 owns the search for a **year-agnostic general solution** before execution
fine-tuning. The purpose is to determine what the portfolio should own and how much
total/cross-sectional exposure it should target. It does not optimize action count.

The canonical executable baseline is the corrected full-cohort target-weight contract:

`NAV X -> G × X total exposure -> normalized positive I × M cross-sectional targets`.

Existing holdings and new candidates compete in the same target allocation pool.
Residual-capacity execution is historical evidence only.

### Job 3 research questions

1. **G participation:** how much of the bull-market gap is caused by the outer G exposure
   level rather than stock selection? Use matched diagnostics and bounded, year-agnostic
   G-cap challengers only after attribution; preserve downside controls.
2. **I / M discrimination:** how well can decision-time information and allocation scores
   separate strong from weak holdings?
3. **Loser dilution / concentration:** are weak names consuming excessive capital, and can
   they be excluded or down-weighted using only contemporaneously observable evidence?
4. **Select breadth × M concentration:** distinguish upstream exclusion from downstream
   weighting. Do not use hindsight Top-N membership as a live rule.
5. **Lifecycle:** keep winner participation long enough without turning future return,
   MFE/MAE, or post-exit continuation into live inputs.
6. **Interactions:** test `G total exposure × I/M concentration × lifecycle` only after
   standalone effects are understood.

### Job 3 required research order

A. Reproduce the corrected target-weight baseline and the latest research I×M/lifecycle
reference.

B. Build a non-double-counted attribution for every invested year, with 2019/2024/2025
as diagnostics rather than fitting keys:
- total exposure allowed by G and actual G utilization;
- cross-sectional I/M target distribution;
- leader and non-leader capital-day exposure;
- bottom-half P&L drag;
- concentration and effective number of holdings;
- lifecycle participation.

C. Run a two-dimensional causal matrix:
- **G exposure / participation axis**
- **I/M concentration / weak-stock dilution axis**

Use the same rule across 2017–2025. Include 2022 and other control years explicitly so
a bull-market gain cannot silently trade away downside protection.

D. Test bounded general-solution families supported by the attribution:
- decision-time I/M score improvements;
- weak-stock down-weight/exclusion;
- continuous concentration transforms and bounded concentration curves;
- G-cap mapping challengers if G participation is proven material;
- lifecycle refinements only when independently supported.

E. Integrate only supported components and run 2017–2025 YEARLY_RESET validation,
strongest-year exclusion, adjacent-parameter checks, chronology/reuse-aware robustness,
MDD, utilization, concentration, turnover diagnostics, and PIT/source audit.

### Job 3 exclusions

- No Add/Reduce action-count optimization or no-trade scheduling. That belongs to Job 4.5.
- No annual special case or calendar-year feature.
- No future winner labels, future returns, MFE/MAE, perfect exits, or benchmark hindsight
  in executable rules.
- No 2026 strategy outcomes.
- Do not call a finite search an impossibility proof.

### Job 3 output

Produce a research-pinned **GENERAL_SOLUTION_V1** (or up to three material trade-off
candidates) with exact attribution showing how G, I/M concentration, loser dilution and
lifecycle contribute. This is not yet the final production model and is not a Job 5
fine-tune.

End with user gate before Job 4.

## Job 4 - Final Alpha/Exposure Architecture Integration and Robustness

Job 4 starts from the user-accepted Job 3 general-solution candidate. It owns the
final architecture-level integration of alpha, G participation, cross-sectional
exposure, concentration, and lifecycle before execution-policy optimization.

Job 4 does not own Add/Reduce policy, hysteresis/no-trade bands, batching or
scheduling, action budgets, minimum target-delta or minimum-notional triggers,
turnover-penalty execution policy, or liquidity-aware execution priority. Those
families belong to Job 4.5.

### Mandatory residual benchmark-capture root-cause block

Before Job 4 may choose a pre-execution finalist, it must explain the residual
benchmark-capture deficits using matched, decision-time, year-agnostic evidence. The
required diagnostic anchors are:

- 2019: BASE 17.63% -> FMB 18.71% (+1.08 pp), 0050 36.13%, residual -17.42 pp;
- 2024: BASE 15.31% -> FMB 16.34% (+1.03 pp), 0050 49.28%, residual -32.94 pp;
- 2025: BASE 5.72% -> FMB 7.72% (+2.00 pp), 0050 38.05%, residual -30.33 pp;
- gross utilization is 76.3%, 76.5%, and 81.1% respectively while the G cap is near
  the allowed level.

The block must decompose and quantify:

1. outer G participation and actual utilization;
2. selection/benchmark capture, separating universe miss, selector miss, and
   target-allocation miss;
3. concentration and capital routing;
4. lifecycle participation;
5. interactions: G × selection, G × concentration, selection × concentration,
   concentration × lifecycle, and G × concentration × lifecycle;
6. cost/execution sensitivity as a diagnostic only, without optimizing execution.

The named years are diagnostic cohorts, never fitting keys, live features, or
year-specific branches. Missing portfolio-level joins remain explicit unknowns rather
than inferred causal stages.

Job 4 then performs complete 2017–2025 YEARLY_RESET replay, module and interaction
ablation, strongest-year and target-year exclusion diagnostics, adjacent-parameter
stability, MDD, G utilization, concentration, leader exposure, turnover/cost
diagnostics, PIT/source audit, exact lineage, and independent/adversarial review where
available.

Job 4 ends with one recommended **PRE-EXECUTION FINALIST** / alpha-exposure
architecture candidate, or up to three material trade-off candidates requiring user
choice. It does not produce a Final Integrated Model, Freeze candidate, or production
promotion. A bounded failed block does not retroactively alter completed Job 3
evidence.

## Job 4.5 - Add/Reduce, Action Burden, Execution and Cost Optimization

Job 4.5 starts only after Job 4 selects its pre-execution alpha/exposure architecture.
That architecture remains fixed unless an implementation defect is proven.

### Track A — execution efficiency

Build a Pareto frontier across annual return, tracking error to the Job 4 target,
action count, turnover, estimated costs/slippage, liquidity feasibility, and
operational burden. Permitted families include no-trade/hysteresis bands, minimum
notional and minimum target-delta triggers, batching and scheduled rebalance, action
budgets, turnover penalties, and liquidity-aware execution priority.

### Track B — opportunistic Add/Reduce

Test only as a labeled alpha/execution overlay, never as a silent rewrite of target
weights. Permitted decision-time inputs include target delta × conviction or trend
change, current observable profit state, repeat-signal strength, holding age/warning
state, and constrained sell/add priority. High unrealized profit alone is not a forced
sell rule; future return, MFE/MAE, and post-exit outcomes remain diagnostic only.

Every Track B candidate must be compared with exact-target execution, a matched
efficiency-only control, and its realized reduction in action count/turnover.

Job 4.5 ends with a selected execution/rebalance/Add-Reduce policy or a Pareto finalist
set, and then one **Final Integrated Model** ready for explicit user Freeze. It does not
redesign G, Select, I/M, or the major lifecycle architecture.

## Job 5 - Frozen Final Module Fine-Tuning

Job 5 starts only after the user selects/freezes the Job 4.5 Final Integrated Model.

The major architecture, G/I/M ownership, target-weight semantics and execution policy
are fixed. Job 5 performs bounded local parameter fine-tuning of existing modules,
not architecture redesign.

Fine-tuning may include local Select/Entry/Profit/Exit, Allocation/M, Sizing,
Crash/Recovery downstream parameters and execution thresholds already owned by the
frozen architecture. Use one shared rule across years, bounded neighbourhoods,
before/after evidence and robustness checks.

Job 5 ends with a single frozen **Fine-Tuned Final Model** and user gate.
2026 remains sealed throughout Job 5.

## Job 6 - 2026 Sealed Forward Check

Use the frozen Job 5 final only.

Open 2026 once for forward/OOS evaluation over the approved sealed interval.

Evaluate return, `0050` relative performance, MDD, capital utilization, action count,
execution, regime behavior and failure attribution.

Do not refit Jobs 1-5 after seeing Job 6 results. If poor, analyze and document future
Run hypotheses without retroactively repairing the evaluated model using 2026.

## Job Gate Standard

Each job should end with Recommended Final, up to 3 meaningful candidates only when real alternatives exist, KPI comparison, robustness, PIT/source status, risk, and next-step implication.

The user explicitly chooses final, candidate, revision, stop, or additional evidence.
