# JOB47 — TW-G Red-Line Predictive Tuning Design

Status: DESIGN_FOR_USER_REVIEW
Date: 2026-09-13
Main base: `4cd3ed7c13b9c59fb507c2141dba35b45ab25186`
Design owner lane: `gpt-dispatch/DATA/Download/`

## 1. Purpose

JOB47 first solves one narrower problem: make the TW-G `RED` boundary a reliable, PIT-safe, predictive full-exit line for major Taiwan-market downside risk.

The original four-state architecture is preserved:

`GREEN -> YELLOW -> ORANGE -> RED`

The original operational meanings remain authoritative:

- `GREEN`: normal market-risk state; G cap `1.00`.
- `YELLOW`: early warning / accumulating risk; G cap `0.80`.
- `ORANGE`: material defensive state / meaningful de-risking; G cap `0.50`.
- `RED`: severe / systemic risk state; G cap `0.00`, meaning major market exposure should be exited or not initiated.

JOB47 does **not** redefine RED as “the market has already fallen X%.” Historical future drawdowns are supervised labels used to tune and validate whether the RED boundary fires early enough and accurately enough to serve its original full-exit purpose.

Yellow, Orange, and Recovery remain part of the state engine and are reported, but JOB47 does not separately optimize their final meanings or recovery re-entry rules. Those can be tuned later around a validated RED anchor.

## 2. Canonical Starting Point

The current TW-G3 remains the frozen champion baseline.

The existing RED routes remain the semantic starting point:

### Pressure Red
Require all:
- Orange active;
- `Pressure >= 20`;
- at least 2 non-P7 active Weak/NG pools;
- P1/P2/P3 participation.

### Cross-Pool Fast Red
Route A:
- >=3 independent pools velocity >=95th percentile;
- >=2 pools Acceleration ON;
- P1/P2/P3 participation.

Route B:
- >=2 independent pools velocity >=99th percentile;
- P1/P2/P3 participation.

### Single-Pool Collapse Red
Eligible pools: P1/P2/P3/P4.

Normal path:
- >=3 independent internal sensors >=95th deterioration percentile;
- pool aggregate velocity >=99th percentile;
- >=1 internal sensor Acceleration ON;
- next effective observation does not materially mean-revert.

Catastrophic exception:
- >=3 independent same-pool sensors approximately >=99.5th deterioration percentile;
- clear market-function/liquidity/execution dysfunction;
- persistence may be skipped.

These routes define what RED means structurally. JOB47 may tune their thresholds, persistence, weighting, aggregation, or interaction logic only if the same economic meaning is preserved and the change wins under walk-forward validation.

## 3. What RED Must Accomplish

RED is the final withdrawal line. It should be:

- early enough to avoid a meaningful portion of a subsequent major drawdown;
- rare enough that normal corrections do not cause constant full exits;
- persistent enough to avoid one-day noise;
- sensitive to genuinely fast systemic deterioration;
- monotonic with market danger;
- reproducible from only information available at the decision time.

There is deliberately **no fixed `-10%` or “within 5 trading days” hard success rule in JOB47**. Those are useful diagnostics but are too restrictive to define RED correctly before the evidence is seen.

Instead, the evaluation must report how early RED occurred relative to each historical peak and how much drawdown had already occurred when RED first fired. The user will use that evidence to decide the eventual operational timing standard.

## 4. Objective Historical Event Registry

Build a deterministic, non-overlapping 2017-2025 Taiwan-market drawdown registry from the canonical broad-market benchmark before tuning.

The registry must freeze:

- local peak identification;
- peak-to-trough episode boundaries;
- reset / minimum-separation rule;
- trough identification;
- event severity;
- the ex-post event label date used only for scoring.

Report severity buckets at minimum:

- `10% <= drawdown < 15%`: correction / near-miss diagnostic;
- `15% <= drawdown < 20%`: major drawdown;
- `drawdown >= 20%`: severe crash.

These percentages define **historical outcome severity**, not the RED trigger itself.

The 15%+ and 20%+ groups are the primary positive-event challenge set for RED. The 10-15% group is important for false-positive discrimination: a good RED should not automatically fire on every ordinary correction.

Do not hard-code named years as optimization targets. Any event meeting the frozen objective rule is included. Known historical episodes may be shown in the final report for interpretability, but no year-specific rule or threshold is allowed.

## 5. Supervised Labels

Historical future market outcomes may now be used as labels for G tuning.

For each decision date, construct PIT-safe future-risk labels over multiple horizons:

- 5 trading days: immediate deterioration / shock risk;
- 20 trading days: primary near-term crash-risk horizon;
- 60 trading days: medium-term regime risk.

Required labels/metrics include:

- forward return;
- forward maximum drawdown;
- probability of entering the 15%+ and 20%+ event classes;
- time-to-material-drawdown threshold;
- event imminence.

Future outcomes are labels only. They may never become model inputs or feature-engineering information available at decision time.

Strategy alpha outcomes, Monster50/Rapid20 PnL, allocation, sizing, NAV, and 2026 outcomes remain prohibited from G tuning.

## 6. Candidate Architecture

TW-G3 is the champion. JOB47 builds three RED-line challengers.

### Challenger A — Tuned Rule RED

Preserve the existing P1-P7 and explicit RED-route architecture. Allow evidence-driven tuning of:

- sensor/pool weights;
- PoolRisk aggregation parameters;
- StressBreadth / Pressure / velocity-acceleration interaction;
- RED route thresholds;
- persistence / hysteresis;
- coverage/missingness handling when PIT-safe.

Yellow and Orange definitions remain supporting state context unless a change is mathematically required to evaluate a RED route; any such dependency change must be isolated and reported.

### Challenger B — Meta-G RED

Use PIT-safe pool-level state as features:

- P1-P7 risk/state/coverage;
- StressBreadth;
- Pressure;
- velocity / acceleration summaries;
- route flags;
- explicit missingness / confidence indicators.

Fit a supervised severe-risk model that outputs a continuous RED risk probability. Map the final RED boundary to the existing `G=0` meaning. Green/Yellow/Orange remain the incumbent state engine around that boundary during JOB47.

This is the recommended primary challenger because it can learn cross-pool interactions while retaining interpretability and reducing sensor-level overfit risk.

### Challenger C — Sensor-Level RED

Use the certified/materialized PIT-safe sensor set directly, with explicit availability/coverage features.

This tests the predictive ceiling but carries the highest overfit risk. It cannot win merely through better in-sample fit.

## 7. Missing Data Reality

JOB47 starts from the JOB45/JOB46 truth:

- 34 PIT-certified materialized slots;
- 10 semantic-fail-closed slots;
- 25 acquisition/materialization gaps.

Unavailable/fail-closed slots stay unavailable unless separately recovered through the existing semantic/source/PIT gate.

No future-filled values, silent proxies, current-data historical backfill, or favorable missing-value imputation are permitted.

Coverage and missingness may be used as decision-time features only when their construction is PIT-safe.

## 8. Validation Architecture

No candidate may be selected from one full-sample 2017-2025 fit.

Required validation:

1. expanding or rolling walk-forward evaluation;
2. blocked chronological out-of-sample folds;
3. event-level robustness so one crash cannot dominate selection;
4. leave-one-event-out or equivalent event-exclusion challenge where sample size permits;
5. threshold / weight / model-complexity sensitivity analysis;
6. stability across calendar periods and regimes;
7. final full 2017-2025 replay only after the candidate definition is frozen for that comparison stage.

`2026-01-01+` remains sealed throughout JOB47.

## 9. RED Evaluation Metrics

### Timing and protection

For every qualifying event report:

- first RED date;
- trading days from local peak to RED;
- drawdown from peak at first RED;
- percentage of eventual peak-to-trough drawdown already suffered when RED fired;
- remaining drawdown after RED;
- whether RED occurred before the main acceleration leg;
- persistence of RED through the dangerous interval.

The earlier `5 trading days` and `-10% from peak` concepts remain reported as reference diagnostics only, not pass/fail rules.

### Event detection

Report separately for 15%+ and 20%+ events:

- recall / capture rate;
- missed events;
- lead-time distribution;
- false RED count;
- false RED duration;
- precision / positive predictive value where statistically meaningful.

### Opportunity-cost control

Report:

- days spent RED outside true major-risk windows;
- market upside missed during false RED periods;
- premature-exit duration;
- whipsaw count;
- number of 10-15% corrections incorrectly escalated to RED.

### Risk separation

Report subsequent 5/20/60-day outcomes conditioned on RED versus non-RED:

- return distributions;
- maximum-drawdown distributions;
- 15%+/20%+ event incidence;
- calibration / Brier score where applicable;
- AUROC / PR-AUC as secondary diagnostics.

## 10. Winner Logic

Use gated / Pareto-style selection, not one opaque scalar score.

A challenger may replace TW-G3's RED boundary only if it passes all hard gates:

1. PIT/source integrity and deterministic replay;
2. no 2026 or strategy-PnL leakage;
3. meaningful capture of multiple objectively defined 15%+ / 20%+ historical events;
4. materially useful RED timing and remaining-drawdown protection;
5. no catastrophic false-RED / opportunity-cost burden;
6. robustness across walk-forward folds and event exclusions;
7. stable behavior under nearby thresholds / hyperparameters;
8. same economic meaning: RED remains severe/systemic market-risk full-exit state.

Among passing candidates, prefer earlier and more stable RED protection, lower false-RED burden, stronger severe-event recall, and simpler/more interpretable structure.

A more complex model must show a clear robust gain over a simpler challenger.

## 11. Anti-Overfit Rules

- No year-specific exception rules.
- No named-event-specific threshold tuning.
- No formulas chosen because they visually fit a particular crash.
- No future benchmark data in features.
- No 2026 inspection.
- No Monster50/Rapid20 PnL, alpha, allocation, sizing, or NAV as G labels.
- Freeze the hyperparameter search space and event definition before reading final holdout/event-challenge results.
- Require ablation showing whether performance depends on one fragile feature family or one historical event.

## 12. Yellow / Orange / Recovery Boundary

JOB47 does not discard the other states. It deliberately postpones separate optimization of them until RED is validated.

During JOB47:

- Green/Yellow/Orange retain their original operational meanings and current champion logic unless a candidate requires a narrowly documented dependency change;
- their trajectories into RED are reported for every event;
- Recovery Wave 2 remains the existing frozen contract and `0.65` cap;
- no new recovery-entry light or recovery-speed optimizer is introduced.

After a RED winner is selected and user-approved, a later design may tune:

- Yellow as the earliest warning layer;
- Orange as the practical de-risk layer before full exit;
- recovery re-entry timing after the crash.

This sequencing prevents JOB47 from simultaneously changing entry, exit, warning, and recovery semantics.

## 13. Source / Model Separation

JOB47 may tune only from data certified for its valid PIT interval.

New free source recovery is not the main purpose of JOB47. If a missing feature has no actionable recovery path, continue without it. Any newly recovered source must first pass the existing semantic/source/PIT certification gate.

## 14. Deliverables

JOB47 must produce:

- frozen 2017-2025 drawdown-event registry with 10-15%, 15-20%, and 20%+ bands;
- market-label / target-generation contract;
- reproducible walk-forward splits;
- TW-G3 RED champion replay under the new evaluation suite;
- Challenger A/B/C RED definitions and frozen configurations;
- per-event RED timing/protection table;
- false-RED / missed-upside analysis;
- 5/20/60-day RED-vs-non-RED risk-separation analysis;
- calibration/discrimination diagnostics where applicable;
- ablation and event-exclusion robustness results;
- deterministic replay evidence;
- final champion-vs-challenger comparison;
- Recommended Final or `NO_CLEAR_WINNER`;
- exact old-vs-new RED contract delta if a new RED boundary is recommended;
- no 2026 result.

## 15. Parallel Work Structure

When executor support permits, use three independent domains plus coordinator:

- Domain A: benchmark/event registry, target definitions, walk-forward and leakage audit.
- Domain B: Challenger A and Challenger B implementation/tuning.
- Domain C: Challenger C, ablation, robustness, false-RED and opportunity-cost analysis.
- Coordinator: owns frozen definitions, prevents leakage, compares candidates, enforces hard gates, and is the only role allowed to recommend canonical promotion.

## 16. Contract Delta

This design supersedes only the prior prohibition on using future Taiwan-market outcomes to tune G itself and permits evidence-driven tuning of the RED boundary.

The following remain invariant unless separately approved:

- G remains market safety / outer permission, not stock ranking;
- state taxonomy remains `GREEN/YELLOW/ORANGE/RED`;
- Green/Yellow/Orange retain their original meanings during this RED-focused job;
- RED remains the severe/systemic full-exit state with `G cap = 0`;
- 2026 remains sealed;
- market future outcomes may be used only as supervised labels;
- alpha/trade/PnL/portfolio outcomes remain prohibited from G tuning;
- Job2 still owns allocation, sizing, NAV and compounding.

If JOB47 recommends a new RED boundary, preserve TW-G3 as prior champion and require explicit user approval before canonical replacement.

## 17. Terminal Decision Gate

JOB47 ends at a user decision. It must not automatically replace G, tune Yellow/Orange/Recovery, or start downstream Job1/Job2 work.

Terminal recommendation must be one of:

- `CLEAR_ROBUST_WIN`: recommend a specific RED challenger and show why it passes every hard gate;
- `TRADEOFF_NOT_CLEAR_WINNER`: show trade-offs and retain TW-G3 pending user choice;
- `NO_CLEAR_WINNER`: retain TW-G3 and document the most informative next hypothesis.
