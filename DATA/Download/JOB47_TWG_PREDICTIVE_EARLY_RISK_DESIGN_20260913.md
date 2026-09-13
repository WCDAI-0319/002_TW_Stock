# JOB47 — TW-G Predictive Early-Risk Tuning Design

Status: DESIGN_FOR_USER_REVIEW
Date: 2026-09-13
Main base: `4cd3ed7c13b9c59fb507c2141dba35b45ab25186`
Design owner lane: `gpt-dispatch/DATA/Download/`

## 1. Purpose

Tune TW-G so its primary operational purpose is early detection of material Taiwan-market downside risk while the market is still close enough to the preceding local high to reduce exposure before the main drawdown.

The four-state output remains:

`GREEN -> YELLOW -> ORANGE -> RED`

The objective is not generic next-day direction prediction and not alpha ranking. G remains a market-safety / outer-permission state. The user-approved change is that historical Taiwan-market future outcomes may now be used as supervised labels to tune and validate G itself. Strategy alpha outcomes, Monster50/Rapid20 trade results, PnL, allocation results, and 2026 outcomes remain prohibited inputs for G tuning.

## 2. Operational Meaning of the Four States

- `GREEN`: normal risk; no material evidence requiring defensive action.
- `YELLOW`: accumulating risk / early warning; risk is elevated enough to tighten behavior but not yet demand full defensive exit.
- `ORANGE`: actionable exit/de-risk state. This is the primary early-warning target and the main timing gate.
- `RED`: severe / confirmed market-risk state; major exposure should already have been reduced by Orange rather than waiting for Red.

State progression should be stable and economically ordered. Jitter such as repeated `GREEN <-> RED` flips is explicitly penalized. Hysteresis or persistence rules are allowed if they are fit and validated without future leakage.

## 3. Core Early-Exit Success Gate

For each objectively detected historical market-drawdown episode, define the episode's local pre-drawdown peak and the first date on which drawdown from that peak reaches `-10%`.

The core Orange timing target is:

> Orange should be reached by the earlier of:
> 1. the fifth Taiwan trading day after the local pre-drawdown peak; or
> 2. the first date the market reaches `-10%` drawdown from that peak.

This is the hard early-risk gate. Earlier Yellow is desirable and rewarded, but Orange is the actionable withdrawal signal.

A model that identifies a crash only after the market is already materially beyond the `-10%` threshold fails the primary purpose even if later classification accuracy is high.

## 4. Objective Historical Event Set

Do not hard-code or hand-pick specific years as optimization targets. Build the 2017-2025 event set mechanically from the market benchmark so that known and unknown episodes are treated by the same rule.

Primary benchmark: Taiwan broad-market index used by the existing TW-G market-safety contract, with source/PIT lineage documented before tuning. `0050` may be used only as a secondary robustness cross-check, not as the label owner unless the canonical broad-market series is unavailable and the substitution is explicitly approved.

Event segmentation must be deterministic and non-overlapping. The implementation must define and freeze, before tuning, all of:

- local peak identification rule;
- peak-to-trough episode boundaries;
- correction / major-drawdown / crash severity bands;
- minimum separation or reset rule between episodes;
- the date the event becomes knowable ex post for scoring purposes.

At minimum, every episode reaching `-10%` peak-to-trough drawdown is included in evaluation. More severe bands such as `-15%` and `-20%` are reported separately. The thresholding logic must not be adjusted to include or exclude a particular named year.

## 5. Prediction Targets

G is tuned to future market risk, not just future sign. For every decision date, construct PIT-safe labels from future benchmark outcomes at multiple horizons:

- 5 trading days: near-term deterioration / shock risk;
- 20 trading days: primary horizon for actionable market-safety risk;
- 60 trading days: medium-term regime risk.

Required outcome labels/metrics include:

- forward return;
- forward maximum drawdown;
- probability of crossing material drawdown thresholds;
- time-to-threshold / event imminence;
- recovery / de-escalation outcome for post-event state evaluation.

Future outcomes are labels only. They are never permitted as model inputs or feature-engineering information available at decision time.

## 6. Candidate Architecture

The current TW-G3 remains the frozen champion baseline. JOB47 builds challengers without deleting the champion.

### Challenger A — Tuned Rule G

Preserve the interpretable P1-P7 structure but allow evidence-driven tuning of:

- sensor/pool weights;
- PoolRisk aggregation parameters;
- StressBreadth / Pressure / velocity-acceleration combination;
- Green/Yellow/Orange/Red thresholds;
- persistence / hysteresis rules;
- missingness / coverage handling where the change is explicitly modeled and PIT-safe.

This candidate is closest to the incumbent and provides the cleanest economic interpretability.

### Challenger B — Meta-G

Use PIT-safe pool-level outputs as model features, including where available:

- P1-P7 risk/state/coverage;
- StressBreadth;
- Pressure;
- velocity / acceleration summaries;
- route flags;
- explicit missingness / confidence indicators.

Fit a supervised market-risk model that outputs a continuous risk score and calibrated probabilities, then map that output to the four-state G taxonomy.

This is the recommended primary challenger because it can learn interactions while retaining pool-level interpretability and reducing sensor-level overfit risk.

### Challenger C — Sensor-Level G

Use the certified/materialized PIT-safe sensor set directly, together with explicit availability/coverage features. No future-filled values and no silent imputation of unavailable sensors.

This candidate tests the attainable predictive ceiling but carries the highest overfit and instability risk. It cannot win merely because of in-sample fit.

## 7. Missing Data and the 34/69 Reality

JOB47 begins from the JOB45/JOB46 truth: 34 PIT-certified materialized slots, 10 semantic-fail-closed slots, and 25 acquisition/materialization gaps.

The 35 unavailable/fail-closed slots remain unavailable unless a separate evidence-backed recovery occurs. Predictive tuning may not fabricate them, backfill them with future-revised information, or silently replace them with near proxies.

Candidate models may use explicit missingness and coverage as decision-time information. Coverage itself may be predictive, but only if its construction is PIT-safe and no later data availability leaks backward.

## 8. Validation Architecture

No candidate may be selected from one full-sample 2017-2025 fit.

Required validation:

1. expanding or rolling walk-forward evaluation;
2. blocked out-of-sample folds that preserve chronology;
3. event-level robustness so a single crash does not dominate model selection;
4. leave-one-event-out or equivalent event-exclusion challenge for major episodes where sample size permits;
5. sensitivity analysis around thresholds / weights / model complexity;
6. stability across calendar periods and risk regimes;
7. full 2017-2025 replay only after candidate definitions are frozen for that comparison stage.

`2026-01-01+` remains sealed throughout JOB47 and is not used for feature selection, hyperparameter choice, threshold choice, model selection, or diagnostics that feed back into the model.

## 9. Primary Evaluation Metrics

### Event timing

For every qualifying drawdown episode report:

- `Peak_to_Yellow_days`;
- `Peak_to_Orange_days`;
- `Peak_to_Red_days`;
- drawdown at first Yellow / Orange / Red;
- whether Orange satisfied the core early-exit gate;
- warning persistence before the main drawdown;
- state at the eventual trough;
- time to safe de-escalation after recovery.

### Event detection

Report:

- event capture rate;
- severe-event recall;
- missed events;
- false Orange events;
- false Red events;
- warning lead-time distribution.

### Opportunity-cost control

Report:

- days spent Orange/Red outside true material-risk windows;
- market upside missed during false defensive periods;
- premature-warning duration;
- whipsaw count and state-transition frequency.

### Predictive separation / calibration

Report by Green/Yellow/Orange/Red:

- subsequent 5/20/60-day return distributions;
- subsequent 5/20/60-day maximum-drawdown distributions;
- monotonic deterioration across states;
- calibration / Brier score for risk probabilities where applicable;
- AUROC / PR-AUC as secondary diagnostics, not the primary winner criterion.

## 10. Winner Logic

Do not optimize to one opaque scalar score. Use a gated / Pareto-style selection.

A challenger is eligible to replace TW-G3 only if it first passes all hard gates:

1. PIT/source integrity and deterministic replay;
2. no 2026 or strategy-PnL leakage;
3. meaningful capture of multiple objectively defined historical drawdown episodes;
4. acceptable Orange timing relative to the core early-exit gate;
5. no catastrophic false-alarm / whipsaw burden;
6. stable risk ordering from Green through Red;
7. robustness across walk-forward folds and event exclusions.

Among passing models, prefer the candidate with the best combination of earlier Orange timing, higher crash recall, lower false Orange/Red burden, lower missed-upside cost, and simpler/more stable structure.

A more complex model must show a clear robust gain over a simpler challenger to win.

## 11. Anti-Overfit Rules

- No year-specific exception rules.
- No named-event-specific threshold tuning.
- No choosing formulas because they fit a particular crash chart.
- No use of future benchmark data in features.
- No 2026 inspection.
- No Monster50/Rapid20 PnL, hit rate, alpha, allocation, or NAV as G labels.
- Hyperparameter search space and event definition must be frozen before reading the candidate's final holdout/event-challenge results.
- Feature ablation must identify whether performance depends on one fragile source or one historical event.

## 12. Source / Model Separation

JOB47 may tune only from data that is certified for its valid PIT interval. If a feature has partial valid history, it participates only on dates where it was legitimately available, with explicit coverage accounting.

New free source recovery is not the main purpose of JOB47. If a missing feature has no currently actionable recovery path, continue model work without it. A new source may enter only through the existing semantic/source/PIT certification gate.

## 13. Deliverables

JOB47 should produce, at minimum:

- a frozen objective historical drawdown-event registry for 2017-2025;
- a market-label / target-generation contract;
- reproducible walk-forward splits;
- TW-G3 champion replay under the new evaluation suite;
- Challenger A/B/C definitions and frozen candidate configurations;
- per-event warning-timing table;
- false-alarm / missed-upside analysis;
- 5/20/60-day state-separation analysis;
- calibration / discrimination diagnostics where applicable;
- ablation and event-exclusion robustness results;
- deterministic replay evidence;
- final champion-vs-challenger comparison;
- Recommended Final or `NO_CLEAR_WINNER`;
- exact contract delta if a new G is recommended;
- no 2026 result.

## 14. Parallel Work Structure

When executor support permits, use three independent domains plus coordinator:

- Domain A: benchmark/event registry, target definitions, walk-forward and leakage audit.
- Domain B: Challenger A and Challenger B implementation/tuning.
- Domain C: Challenger C, ablation, robustness, false-alarm and opportunity-cost analysis.
- Coordinator: owns frozen definitions, prevents leakage, compares candidates, enforces hard gates, and is the only role allowed to recommend canonical promotion.

## 15. Contract Delta

This design explicitly supersedes only the parts of the current G fingerprint that freeze weights/aggregation/threshold behavior against market-outcome tuning.

The following remain invariant unless separately approved:

- G is market safety / outer permission, not stock ranking;
- output taxonomy is `GREEN/YELLOW/ORANGE/RED`;
- 2026 remains sealed;
- market future outcomes may be used only as G supervised labels;
- alpha/trade/PnL/portfolio outcomes remain prohibited from G tuning;
- Job2 still owns allocation, sizing, NAV and compounding.

If JOB47 recommends a new G, the repository must record an explicit old-vs-new contract mapping, preserve TW-G3 as the prior champion, and require user approval before canonical replacement.

## 16. Terminal Decision Gate

JOB47 ends at a user decision. It must not automatically replace G or start downstream Job1/Job2 work.

Terminal recommendation must be one of:

- `CLEAR_ROBUST_WIN`: recommend a specific challenger and show why it passes every hard gate;
- `TRADEOFF_NOT_CLEAR_WINNER`: show the trade-offs and keep TW-G3 champion pending user choice;
- `NO_CLEAR_WINNER`: retain TW-G3 and document the most informative next hypothesis.
