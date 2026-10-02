# Model Architecture And Module Contracts

Status: ACTIVE
Architecture Version: `ARCH-V1-RECOVERED-20260918`

This is the single active Model Architecture and Module Contracts authority. Architecture Version changes only for topology, functional-module boundary, or interaction changes—not Module Version, Candidate, Freeze, parameters, or research-state progress.

## Functional Module Topology

The functional version units are `Select`, `Entry`, `Profit`, `Exit`, `G / Market Safety`, `Crash`, `Recovery`, `Allocation / M`, `Sizing`, and `Portfolio / Execution`. Monster50 and Rapid20 are lanes/submodels inside Select, Entry, Profit, and Exit; they are never top-level version units.

Required snapshot lanes are: `Select`, `Entry`, `Profit`, and `Exit` each require exactly `Monster50` and `Rapid20`; `G / Market Safety` requires `TW-G`; `Crash`, `Recovery`, `Allocation / M`, `Sizing`, and `Portfolio / Execution` each require `Core`. Missing a required lane fails validation even when all present lanes are otherwise valid.

<!-- FUNCTIONAL_MODULE_LANES: {"Select":["Monster50","Rapid20"],"Entry":["Monster50","Rapid20"],"Profit":["Monster50","Rapid20"],"Exit":["Monster50","Rapid20"],"G / Market Safety":["TW-G"],"Crash":["Core"],"Recovery":["Core"],"Allocation / M":["Core"],"Sizing":["Core"],"Portfolio / Execution":["Core"]} -->

`Universe → Select → Entry → Profit/Exit → Portfolio/Execution` is the alpha/execution flow. `G / Market Safety → Crash → Recovery → Allocation / M → Sizing → Portfolio/Execution` is the safety/capital flow. Downstream outputs, future labels, realized PnL/NAV, allocation, and calendar identity may not feed upstream selection, entry, ranking, or parameter choice.

## Inheritance Classes

Every material Run One rule, module, or data artifact should be classified as `MUST_PRESERVE_CONTRACT`, `STRONG_PRIOR_REBUILD`, `CHALLENGEABLE_INCUMBENT`, `DIAGNOSTIC_ONLY`, or `SUPERSEDED_BY_USER`.

Run One artifacts are evidence, not authority. Explicit validated contracts, user-approved invariants, and proven data-sanity rules are inherited by default unless superseded by later user decision, invalidated by source/PIT audit, or explicitly reopened.

## Module Version Lifecycle And Current CUTOVER

Module is the version-management unit. A Module Version is a complete canonical research-state snapshot for one module: it includes every applicable lane/submodel state, Freeze, still-valid Candidates, reference dependencies, and a completed Validation transaction. Unchanged lanes are copied forward into the next snapshot; a reader must never need a long inheritance chain to reconstruct current module truth.

`CANDIDATE` and `FROZEN/current` are the only lifecycle levels. `RETAINED`, `REJECTED`, `SUPERSEDED`, `DIAGNOSTIC_ONLY`, and `HISTORICAL_ONLY` are disposition/history labels, never promotion levels. Candidate formation may create a Module Version before it wins or freezes.

`MODEL/LATEST_MODEL.md` is the composition pointer from Module to exact latest Version. Job/phase freeze records may pin Version identities but must not copy module parameters/rules or substitute for module Version truth. After CUTOVER, legacy files are compatible history/detail/pins, not competing current Version owners.

### Legacy migration inputs (non-authoritative)

The following table is only a migration/compatibility map. After cutover, a complete functional Module Version is the sole target authority; these files may be evidence/history or job/phase pins only.

| Legacy input | Legacy role | Current/frozen truth | Candidate truth and disposition |
| --- | --- | --- | --- |
| Job1 Monster50 + Rapid20 package | `MODEL/JOB1_RESEARCH_FREEZE.yaml` | The exact JOB80-derived selectors, exits, labels, and independent-trade semantics are the one frozen research package. | No active Candidate survives. `M50-R2-D31STYLE-V1`, `M50-R2-D31D36-RESEARCH-PROTOCOL-V1`, and pre-freeze Rapid20 alternatives are retained research/diagnostic artifacts, not parallel selectable versions. |
| Monster50 recovered detail | `MODEL/Monster50/MONSTER50_CURRENT_DEFINITION.md` for explanatory/source detail; it cannot override the Job1 freeze | Its D31/D36 archived implementation is diagnostic-only; the outcome-safe rebuild is not promoted. | The local Lifecycle Record names every retained/rejected research artifact and points to its exact protocol/evidence when one exists. |
| Rapid20 recovered detail | `MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md` for explanatory/source detail; it cannot override the Job1 freeze | `D46-MAX-T40-20BD` is already the frozen Job1 research exit component. | The previous D46 candidate wording is superseded by the freeze; D62 is rejected and D56/D58/D63/Filler20 remain historical-only. |
| TW-G state engine | `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md` | Frozen Job1 research state-engine semantics; Job2 G gate remains blocked. | Sensor-source candidates are governed by `TW_G3_SOURCE_ACCEPTANCE_POLICY.md` and the integrity manifest, not a competing model-version candidate. |
| Job2 cross-lane stacking | `MODEL/JOB2_ENTRY_OWNERSHIP_CONTRACT.yaml` | No formal Job2 model version is current while the G gate is blocked. | The retained M50/Rapid family is research evidence only, lacks a formal deterministic rule, and is not an active Candidate. |

`MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml` and `MODEL/RUN1_FINAL_SELF_CONTAINED_SPEC.yaml` are recovered operational detail/history. Their pre-freeze maturity or candidate wording is superseded wherever `JOB1_RESEARCH_FREEZE.yaml` says so and must not be read as active lifecycle truth.

### Candidate reminder, disposition, and freeze rules

A research executor preserves any alternative with a clear purpose or concrete benefit as traceable Candidate/Job evidence before it is discarded or the phase closes. Within an active Job Contract, Candidate creation, modification, validation, comparison, combination, retention, replacement, and rejection are autonomous. “Not final,” “not the winner,” or “research ongoing” never suppresses the evidence record. Freeze, an irreducible material trade-off, and cross-Job transition remain user-owned.

A Candidate requiring a Module Version record is recorded in the next complete snapshot, with one identity, purpose/benefit, reproducible definition/parameters, evidence, complete effective canonical dependency identities, source/PIT state, blockers, and disposition. A bounded protocol, source probe, diagnostic rebuild, legacy clause, or evidence family without that complete owner record is retained/rejected/historical evidence, not an implicit Candidate.

A Candidate becomes Freeze only through a new complete Module Version snapshot that identifies the final contract, validation/reconciliation evidence, complete effective dependency identities, and prior lineage/disposition. `LATEST_MODEL` is updated in the same transaction. A pointer summarizes truth; it never creates, promotes, or overrides a Version owner. Any conflict fails closed and requires reconciliation before use.

Every Candidate and Freeze declares its complete effective Reference Data dependency set using identities from `DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv`. MODEL does not duplicate provider URLs, hashes, provenance, or mutable trust facts: DATA remains authoritative for those facts.

## G / Market Safety

Run Two G taxonomy is exactly:

`GREEN`, `YELLOW`, `ORANGE`, `RED`

This four-state taxonomy supersedes conflicting older Run One taxonomy.

G owns market/system safety state, outer exposure permission/cap, and risk tightening. G does not own candidate ranking.

Run One TW-G v0.2 is the formal strong-prior direction for Market Safety: P1-P7 pools/sensors, Taiwan target semantics, CoverageFactor-adjusted StressBreadth, fail-closed unresolved sensors, and source/PIT-gated external indicators.

Do not redesign G from zero merely because source certification is incomplete.

### Job ownership for G interaction

Job 1 is a pure core alpha baseline and may not consume G as an active Select/Entry/Profit/Exit input or tune alpha rules by G state. Calendar years remain post-hoc robustness and attribution dimensions only; they may not select live parameters. F1 remains frozen/provisional only as a compatibility interface for future work and may not be retuned in Job 1.

Job 2 owns formal Market Safety/G, Crash, Recovery, capital allocation, sizing, portfolio exposure implementation, add/reduce logic, cross-branch capital allocation, NAV, and compounding. Under the current Roadmap, completed Job 3 supplies the year-agnostic general solution; Job 4 owns pre-execution alpha/exposure integration, residual benchmark-capture attribution, and adversarial robustness; Job 4.5 owns execution optimization, Add/Reduce, action burden, and cost policy. No alpha branch may redefine or tune G from alpha outcomes.

#### Approved downstream G research interface

An active Job 3 or Job 4 Contract may create research-only downstream interfaces that
consume the most recent decision-time G state. Entry actions use the prior
observable decision and execute no earlier than the next observable tradable
open. Held-position lifecycle may respond to later observable G, but cannot
rewrite an earlier decision. Missing/unknown G is explicit and conservative.
Each G-conditioned successor has a same-module GLOBAL and no-op comparator;
G-conditioned parameters cannot redefine G, relax zero-cap RED permission, or
expand risk as G worsens. These interfaces are Candidate/research evidence only
until an explicit user Freeze updates a complete Module Version.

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

Before formal Job 2 Market Safety/G use or downstream Job 3/Job 4 G-conditioned interaction work, materialize a PIT-safe 2017-2025 daily ledger with date, G state/value, P1-P7 risk/state/coverage, StressBreadth, Pressure, pool velocity/acceleration summaries, Orange/Red route flags, Recovery Wave 2, global coverage/confidence, and PIT/source status. Alpha outcomes, trade PnL, MFE/MAE, future labels, branch results, and calendar-year identity are prohibited inputs. Missing source coverage must remain an explicit gap, never a favorable state or zero.

`MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md` owns the exact approved state-transition, source, PIT, coverage, and replay contract for this gate. It preserves the current `0.70/0.30` PoolRisk aggregation and exact `0.65` Recovery Wave 2 cap; superseded median/max aggregation and variable Recovery Wave 2 ranges remain prohibited.

The dated approval record is preserved at `HISTORY/decisions/JOB1_G_CONDITIONING_DELTA_20260910.md` for provenance, not parallel authority.

## M / Allocation

M owns candidate quality/allocation ranking and distribution of capital within allowed exposure.

Run One invariant:

`candidate_score = M`

under neutral I.

G constrains total exposure but does not rank candidates. M10/Crash does not rank candidates.

## I / Information

`I` owns company information: revenue availability/confirmation, revenue YoY/acceleration, fundamentals, earnings/financial quality, company announcements/orders/Capex, and independently timed events/news where a verified feed exists. `M` owns pure price/market momentum: ret10/ret20, relative strength, volume, trend, ignition and persistence. `G` remains the outer market-risk/deployable-capital budget and does not rank stocks.

An information subcomponent with no verified feed is neutral. In the current scored carrier, independent event/news information is exactly `I_event_news = 1.00`; this does not make the revenue/fundamental component or `I_total` neutral.

### Job4 Capital Rotation ownership restore (representation only)

The authorized Job4 reopen restores the component names through `CODE/research/job4_capital_rotation_score.py`. The historical bridge's `m_fundamental_first_revenue`, `m_fundamental_repeat_revenue`, and `m_fundamental` map to I revenue layer 1, I revenue layer 2, and `I_fundamental`; `m_momentum` maps to `M_total`. `I_total = I_fundamental × I_event_news`. Strategy priors, repeat-confirmation interactions, G exposure, and stock-specific Exit remain separately attributed.

This is a lossless ownership/name transaction within the existing functional Module topology. It preserves the exact legacy engine `m_score`, row identity and order; fixed V4, complete Module snapshots, all historical Candidates/Freezes and their measured behavior remain unchanged. The original 2026-09-30 neutral-I/fundamentals-under-M proposal is historical trial interpretation. Its exact trial evidence remains at `DATA/derived/job45_integrated_reopen_20260930/w2_evidence_lineage.json` and its score/rank/target/order/NAV parity remains at `w2_bridge_row_rank_target_order_parity.json`. The Job4 restore and replay-trigger evidence is `RESULTS/JOB4-CAPITAL-ROTATION-REOPEN-20261002/w1-semantic-parity.json`.

Any later formula, ranking, eligibility, sizing, capital-routing, activation, replacement or Exit change requires affected-chain replay and material model lifecycle records where applicable. Ownership aliases do not adopt a new baseline, Freeze or production rule.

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

## Select / Entry Strong Priors

Run Two must not treat Select/Entry as blank slate. Run One contains Monster50 formulas/generation logic, Rapid20 formulas/generator lineage, lane-specific Entry policies, timing contracts, strong/weak tier concepts, and source/PIT blockers.

Required behavior:

1. preserve defined formula/hypothesis as strong prior where verified
2. rebuild trusted source/PIT chain
3. fresh-regenerate
4. reproduce/compare
5. challenge only when justified

Accepted D65/D73-style ledgers are regression/history, not the fresh generation starting point.

## Monster50 Strong Prior

Current Monster50 Version selection is composed through the Module snapshots named by `MODEL/LATEST_MODEL.md`. `MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json` preserves explanatory dependency detail for D31/D36 Select/Entry plus D42/D43, D44, D69, and D72; it is not a current Version owner. The direct source requirements retained by that detail are raw market/0050 provenance, dated industry membership, monthly-revenue as-of availability, corporate-action price convention, and a fresh source-generated D31/D36 attachment. D20 Type1/taxonomy/semiconductor split/multiplier lineage is `LEGACY_ONLY`; it cannot become a current blocker without direct latest-generation evidence.

## Rapid20 Strong Prior

`MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md` preserves historical/recovered Rapid20 lineage as explanatory detail, including raw-OHLCV scanner, D32/D36 Select/Entry, D46 Fast profit/exit, unresolved D56/D58 quick-exit ownership, prior-year threshold discipline, and decision-time-only inputs. It does not direct current Version selection: that selection is composed through `MODEL/LATEST_MODEL.md`; source/PIT recovery may occur only under an explicitly authorized task.

Treat unresolved ownership as unresolved, not as permission to silently choose.

## Profit / Exit Research

Profit and Exit remain challengeable research areas.

Preserve current Run One behaviors as incumbents/evidence: Monster50 D42/D43, Monster50 D44, D69, D72, Rapid20 D46 Fast, and D56/D58 unresolved semantics.

Profit research may compare fast-turnover/compound, max-profit, and balanced styles where useful. Do not require exactly three candidates when fewer genuine alternatives exist.

Exit research should distinguish bad-stock early failure, main-move end, post-profit continuation/hold, capital release, overlay exit, and market-driven risk exit.

## Project-wide Data Trust Gate

All current model modules defer their shared forward-PIT and historical-reconstruction vocabulary to `DATA/PROJECT_DATA_TRUST_POLICY.md`. A module's existing formal-source requirement is never weakened by this shared gate.
