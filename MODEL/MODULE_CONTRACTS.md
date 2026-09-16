# Module Contracts

Status: ACTIVE

## Current Job1 Freeze Authority

Job1 research is frozen by `MODEL/JOB1_RESEARCH_FREEZE.yaml` with status `JOB1_RESEARCH_COMPLETE_FROZEN__RESEARCH_ONLY__NOT_PIT_CERTIFIED__2026_SEALED`. Older Run One recovery, incumbent, candidate, or challengeable-research wording below is historical design context only where it conflicts with that freeze. Job2 may consume frozen Job1 event/tier identity but may not retune the Job1 base.

## Inheritance Classes

Every material Run One rule, module, or data artifact should be classified as `MUST_PRESERVE_CONTRACT`, `STRONG_PRIOR_REBUILD`, `CHALLENGEABLE_INCUMBENT`, `DIAGNOSTIC_ONLY`, or `SUPERSEDED_BY_USER`.

Run One artifacts are evidence, not authority. Explicit validated contracts, user-approved invariants, and proven data-sanity rules are inherited by default unless superseded by later user decision, invalidated by source/PIT audit, or explicitly reopened.

## G / Market Safety

Run Two G taxonomy is exactly:

`GREEN`, `YELLOW`, `ORANGE`, `RED`

This four-state taxonomy supersedes conflicting older Run One taxonomy.

G owns market/system safety state, outer exposure permission/cap, and risk tightening. G does not own candidate ranking.

Run One TW-G v0.2 is the formal strong-prior direction for Market Safety: P1-P7 pools/sensors, Taiwan target semantics, CoverageFactor-adjusted StressBreadth, fail-closed unresolved sensors, and source/PIT-gated external indicators.

Do not redesign G from zero merely because source certification is incomplete.

### Job ownership for G interaction

Job 1 is a pure core alpha baseline and may not consume G as an active Select/Entry/Profit/Exit input or tune alpha rules by G state. Calendar years remain post-hoc robustness and attribution dimensions only; they may not select live parameters. F1 remains frozen/provisional only as a compatibility interface for future work and may not be retuned in Job 1.

Job 2 owns formal Market Safety/G, Crash, Recovery, capital allocation, sizing, portfolio exposure implementation, add/reduce logic, cross-branch capital allocation, NAV, and compounding. Job2 also owns causal cross-lane stacking/confirmation using frozen Job1 identities. Job 4 exclusively owns approved G-conditioned cross-module interaction optimization, including any Select/Entry/Profit/Exit sensitivity to frozen G outputs. No alpha branch may redefine or tune G from alpha outcomes.

#### Latest Approved TW-G Fingerprint

- Pool budgets P1-P7 are `25/15/20/12/12/8/8`.
- `PoolRisk = 0.70 * WeightedMean + 0.30 * Top2Tail`; Top2Tail is risk-ranked and weight-aware, with explicit one-valid-sensor fallback.
- The older `0.60 * median + 0.40 * max` aggregation is superseded and prohibited.
- Pool states are `Healthy <70`, `Weak 70-<90`, `NG >=90` unless later explicit authority supersedes them.
- CoverageFactor is `1.0` at coverage >=60%, `0.5` at 40-59%, and `0` below 40%. Confidence is High >=80%, Medium 60-79%, Low 40-59%, informational below 40%. Coverage below 60% cannot alone support Red or single-pool collapse.
- StateScore is Healthy=0, Weak=0.5, NG=1. StressBreadth is P1-P6 `StateScore * CoverageFactor` plus half-weighted P7.
- Conditioning values are Green `1.00`, Yellow `0.80`, Orange `0.50`, Red `0.00`, Recovery Wave 2 `0.65`.
- PIT percentile windows are daily 1260/min252, weekly 260/min52, monthly 60/min24, quarterly 20/min16, using expanding PIT warm-up before a full rolling window.
- Level, V5, V20, and slow-release distributions remain separate. Missing is `NA`, not zero; no winsorization; percentile ties use mid-rank. A 99%+ extreme requires long-history confirmation, and catastrophic state cannot be percentile-only.
- P1/P5/P6/P7 are primarily Taiwan-internal; P4 is US-rate/policy-led; P3 is US/global-to-Taiwan transmission; P2 is Taiwan liquidity plus US/global credit/funding.
- G is market safety/outer permission only and does not rank alpha candidates.

If recovered latest-generation authority conflicts with this fingerprint, preserve the conflict and fail closed for GPT review. Known recovery names include `DATA/TW_G_V01_MARKET_SAFETY_SPEC.md`, `DATA/TW_G_V02_P2_P7_CONTRACT.md`, `TW_G_REGION_SCOPE_CONTRACT.md`, and `MARKET_SAFETY_CRASH_RECOVERY_FRAMEWORK.md`; exact targeted recovery from Run One is read only.

#### Historical Daily Ledger Gate

Before formal Job 2 Market Safety/G use or Job 4 G-conditioned interaction work, materialize a PIT-safe 2017-2025 daily ledger with date, G state/value, P1-P7 risk/state/coverage, StressBreadth, Pressure, pool velocity/acceleration summaries, Orange/Red route flags, Recovery Wave 2, global coverage/confidence, and PIT/source status. Alpha outcomes, trade PnL, MFE/MAE, future labels, branch results, and calendar-year identity are prohibited inputs. Missing source coverage must remain an explicit gap, never a favorable state or zero.

`MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md` owns the exact approved state-transition, source, PIT, coverage, and replay contract for this gate. It preserves the current `0.70/0.30` PoolRisk aggregation and exact `0.65` Recovery Wave 2 cap; superseded median/max aggregation and variable Recovery Wave 2 ranges remain prohibited.

The current Job2 entry classification is `JOB2_G_GATE_BLOCKED`; `RESULTS/JOB83R_JOB1_FREEZE_AND_JOB2_ENTRY_GATE_20260916.md` and `DATA/derived/job2_entry/job83r_twg_gate_20260916/` own the evidence. The dated approval record at `HISTORY/decisions/JOB1_G_CONDITIONING_DELTA_20260910.md` remains provenance, not parallel authority.

## M / Allocation

M owns candidate quality/allocation ranking and distribution of capital within allowed exposure.

Run One invariant:

`candidate_score = M`

under neutral I.

G constrains total exposure but does not rank candidates. M10/Crash does not rank candidates.

## I / Information

Default:

`I = 1.00`

Run One did not validate a sufficient PIT-safe non-neutral information feed. I remains neutral until a new PIT-safe implementation exists, passes validation, and user approves reopening/adoption where required.

## Sizing

Sizing applies after candidate eligibility/ranking and market controls.

Core contract:

`sized_exposure <= G / Market_Safety cap`

M allocates within G cap. Crash Permission may reduce eligibility/exposure but may not expand exposure beyond G cap.

## Execution

Execution is downstream of sizing. It may produce order plans, fills, trade ledgers, NAV, and evaluation artifacts.

Downstream outputs must not feed upstream Select, Entry, or ranking.

## Crash / Recovery

Crash State strong-prior architecture:

`raw market inputs -> D5-style features -> D7-style candidate stage / permission / regime`

Finite historical lookup schedules are `DIAGNOSTIC_ONLY`. A forward engine must generate state from current data rather than replay a finite table.

Historical Run One Crash Permission behavior is evidence/strong prior where compatible. Any old taxonomy conflicting with the four-state G framework is `SUPERSEDED_BY_USER`.

Recovery is distinct and must measure first meaningful recovery wave participation, second-wave participation, delay, missed upside, and false recovery cost.

## Job1 Frozen Select / Entry

Job1 no longer treats Select/Entry as an open research area. The frozen tier identities and retained policies are owned by `MODEL/JOB1_RESEARCH_FREEZE.yaml`; `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml` and lane-local recovery files remain detailed recovered/formula references only.

Frozen tiers:

- Monster50 Radar `B_PARENT_REFERENCE`; Core `B_SOFT_W0.5_S3.50`; High-Precision `NOT_ASSIGNED`; retained policy `M50_TERMINAL_40BD`.
- Rapid20 Radar `D93_8_PARENT_UNCAPPED`; Core `REFINE_S_R0.450_V2.500_D36_ON`; High-Precision `W_V2.100_R0.750_D36_ON`; retained policy `D46-MAX-T40-20BD`.

The frozen research package remains `RESEARCH_ONLY__NOT_PIT_CERTIFIED__2026_SEALED`. Source/PIT/release blockers remain explicit data gates; they do not reopen alpha selection or exit research.

## Monster50 Recovered Dependency Detail

`MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json` remains the detailed recovered source/dependency map for D31/D36 plus D42/D43, D44, D69, and D72. Its source requirements remain relevant to formal certification, but it does not supersede the later frozen tier identities in `MODEL/JOB1_RESEARCH_FREEZE.yaml`. D20 Type1/taxonomy/semiconductor split/multiplier lineage remains `LEGACY_ONLY`.

## Rapid20 Recovered Dependency Detail

`MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md` records the recovered D93-8/D32/D36/D46 lineage and formal source blockers. The current frozen Rapid20 tier identities are fixed by `MODEL/JOB1_RESEARCH_FREEZE.yaml`; D56/D58/D63/Filler20 historical paths do not reopen Job1.

## Job1 Frozen Profit / Exit

Job1 Profit/Hold/Exit is frozen at the retained policies above. Historical D42/D43, D44, D69, D72, D46 and related alternatives remain evidence/provenance. Job2 may apply downstream market-safety, crash, recovery, allocation, and sizing constraints without rewriting those frozen base exit identities; G-conditioned alpha/exit interaction remains Job4 ownership.

## Project-wide Data Trust Gate

All current model modules defer their shared forward-PIT and historical-reconstruction vocabulary to `DATA/PROJECT_DATA_TRUST_POLICY.md`. A module's existing formal-source requirement is never weakened by this shared gate.

The current model/reference-data closure map is `DATA/FOUNDATION_REFERENCE_MANIFEST.csv`; it is an integrity index, not a competing semantic authority.
