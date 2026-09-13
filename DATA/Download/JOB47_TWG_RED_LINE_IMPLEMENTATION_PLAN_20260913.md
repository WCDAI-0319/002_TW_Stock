# JOB47 TW-G Red-Line Predictive Tuning Implementation Plan

> **For agentic workers:** Execute task-by-task using the repo-local research → optimize → performance workflow. Keep TW-G3 immutable as champion; JOB47 produces challengers and a recommendation only.

**Goal:** Build and validate a PIT-safe RED-line tuning framework for TW-G over 2017-2025, compare the incumbent RED logic against three challengers, and stop at a user decision without canonical promotion.

**Architecture:** Keep `CODE/tw_g/engine.py` as the untouched champion implementation. Add isolated JOB47 research modules for objective drawdown-event construction, supervised labels, walk-forward splits, RED challenger evaluation, and final comparison. All candidate logic lives outside the incumbent engine until a later user-approved promotion task.

**Tech Stack:** Existing Python stack in the repository; no new paid data and no new package dependency unless already present in the environment. Use deterministic code paths and existing PIT-certified TW-G derived data.

**Spec:** `gpt-dispatch/DATA/Download/JOB47_TWG_PREDICTIVE_EARLY_RISK_DESIGN_20260913.md`

## Global Constraints

- Development/evaluation period is exactly `2017-01-01` through `2025-12-31`.
- `2026-01-01+` is sealed and must not be read for tuning, diagnostics, threshold selection, or candidate comparison.
- TW-G3 champion code/logic remains unchanged during JOB47.
- G remains market safety / outer permission; RED remains severe/systemic risk with `G cap = 0.00`.
- Green/Yellow/Orange/Recovery retain incumbent semantics; JOB47 does not separately optimize them.
- Future Taiwan-market outcomes are labels only, never features.
- Monster50/Rapid20 alpha, PnL, allocation, sizing, NAV, and portfolio outcomes are prohibited from G tuning.
- Missing/fail-closed sensors remain missing; no silent proxy, future-fill, revised-history backfill, or favorable imputation.
- No canonical MODEL promotion in JOB47. End at user gate.

---

### Task 1: Freeze objective drawdown events and supervised labels

**Files:**
- Create: `CODE/tw_g/red_event_registry.py`
- Create: `CODE/tw_g/tests/test_red_event_registry.py`
- Create: `DATA/derived/tw_g_job47/red_event_registry_2017_2025.csv`
- Create: `DATA/derived/tw_g_job47/red_forward_labels_2017_2025.csv`

**Interfaces:**
- `build_drawdown_events(dates, closes, correction_threshold=0.10, major_threshold=0.15, severe_threshold=0.20) -> list[DrawdownEvent]`
- `build_forward_labels(dates, closes, horizons=(5, 20, 60), major_threshold=0.15, severe_threshold=0.20) -> pandas.DataFrame`
- `DrawdownEvent` fields: `event_id, peak_date, peak_close, threshold10_date, trough_date, trough_close, recovery_date, max_drawdown, severity`.

**Event algorithm:**
1. Sort benchmark closes by Taiwan trading date and reject duplicate/non-monotonic dates.
2. Track the highest close since the previous fully recovered episode.
3. Start an event when drawdown from that peak first reaches `10%`.
4. Keep the event open until close recovers to the original peak; multiple lower lows before recovery remain one episode.
5. The event trough is the minimum close while open; severity is `CORRECTION_10_15`, `MAJOR_15_20`, or `SEVERE_20_PLUS` from peak-to-trough drawdown.
6. If the sample ends before full recovery, close the episode at `2025-12-31` with `recovery_date = NA`.
7. No named year may alter segmentation.

- [ ] **Step 1: Write failing tests** for a synthetic 12% correction, 17% major drawdown, 25% severe crash, double-dip before recovery, and unrecovered year-end episode.

```python

def test_double_dip_is_one_episode():
    closes = [100, 101, 95, 89, 92, 80, 91, 101]
    events = build_drawdown_events(range(len(closes)), closes)
    assert len(events) == 1
    assert round(events[0].max_drawdown, 4) == round(1 - 80 / 101, 4)
```

- [ ] **Step 2: Run** `pytest CODE/tw_g/tests/test_red_event_registry.py -q` and verify the new tests fail before implementation.
- [ ] **Step 3: Implement** the registry and forward-label functions with no future data in feature columns.
- [ ] **Step 4: Materialize** the 2017-2025 event registry and 5/20/60-day forward-risk labels from the canonical Taiwan broad-market benchmark already used by TW-G; record source path/hash and benchmark convention in the result metadata.
- [ ] **Step 5: Run tests** and verify deterministic hashes across two materializations.
- [ ] **Step 6: Commit** the event/label unit as an independently testable change.

---

### Task 2: Freeze chronological validation splits and leakage gates

**Files:**
- Create: `CODE/tw_g/red_validation.py`
- Create: `CODE/tw_g/tests/test_red_validation.py`
- Create: `DATA/derived/tw_g_job47/red_walk_forward_splits.json`

**Interfaces:**
- `build_expanding_year_folds(dates, first_test_year=2020, last_test_year=2025) -> list[YearFold]`
- `build_event_exclusion_sets(events) -> list[EventExclusionFold]`
- `assert_no_future_feature_leakage(feature_frame, label_frame, split) -> None`

**Required split contract:**
- Primary model selection is expanding chronological: train `< test_year`, test exactly that calendar year, for test years `2020..2025`.
- `2017..2019` are warm-up / descriptive champion history, not primary model-selection OOS folds.
- Leave-one-event-out is secondary structural robustness only; if it trains on later dates than the held-out event, label it `EVENT_EXCLUSION_NOT_CHRONO_OOS` and never use it alone to pick a winner.

- [ ] **Step 1: Write failing tests** proving test-year rows never appear in training and 2026 rows are rejected.
- [ ] **Step 2: Run** `pytest CODE/tw_g/tests/test_red_validation.py -q` and verify failure.
- [ ] **Step 3: Implement** split builders and leakage assertions.
- [ ] **Step 4: Freeze** `red_walk_forward_splits.json` with train/test date ranges and event membership.
- [ ] **Step 5: Run tests** plus an explicit assertion that max date is `<= 2025-12-31`.
- [ ] **Step 6: Commit**.

---

### Task 3: Build immutable champion evaluator and RED metrics

**Files:**
- Create: `CODE/tw_g/red_evaluation.py`
- Create: `CODE/tw_g/tests/test_red_evaluation.py`
- Read-only champion: `CODE/tw_g/engine.py`
- Read-only ledger: `DATA/derived/tw_g_job1/historical_daily_foundation_twg3_20260913/`

**Interfaces:**
- `evaluate_red_series(red_dates, benchmark, events) -> RedEvaluation`
- `score_event_timing(event, first_red_date, benchmark) -> EventTiming`
- `false_red_windows(red_mask, events) -> list[FalseRedWindow]`

**Required metrics:** first RED date; trading days peak→RED; drawdown at first RED; fraction of eventual drawdown already suffered; remaining drawdown after RED; RED persistence; 15%+ recall; 20%+ recall; missed events; false RED count/days; 10-15% corrections escalated to RED; missed-upside during false RED; 5/20/60-day RED-vs-non-RED outcome separation.

- [ ] **Step 1: Write failing tests** for RED before peak, RED after trough, no-RED missed event, and false-RED window accounting.
- [ ] **Step 2: Run** the focused test and confirm failure.
- [ ] **Step 3: Implement** metrics with explicit NA when an event has no RED.
- [ ] **Step 4: Evaluate TW-G3 champion** without modifying `engine.py`; store champion metrics under `DATA/derived/tw_g_job47/champion/`.
- [ ] **Step 5: Verify** replay/metric determinism with hash equality on a second run.
- [ ] **Step 6: Commit**.

---

### Task 4: Challenger A — tuned rule RED

**Files:**
- Create: `CODE/tw_g/red_rule_challenger.py`
- Create: `CODE/tw_g/tests/test_red_rule_challenger.py`
- Create: `DATA/derived/tw_g_job47/challenger_a/`

**Interfaces:**
- `RedRuleConfig` with fields for `pressure_threshold`, `fast_a_velocity`, `fast_a_pool_count`, `fast_a_accel_count`, `fast_b_velocity`, `fast_b_pool_count`, `single_sensor_percentile`, `single_sensor_count`, `single_pool_velocity`, `persistence_sessions`, `catastrophic_percentile`, `catastrophic_sensor_count`.
- `replay_rule_red(features, config) -> pandas.Series[bool]`
- `tune_rule_red(train_features, train_labels, train_events, search_space) -> RedRuleConfig`

**Frozen bounded search space before final OOS read:**
- `pressure_threshold`: `{15, 20, 25}`
- `fast_a_velocity`: `{92.5, 95.0, 97.5}`
- `fast_a_pool_count`: `{2, 3}`
- `fast_a_accel_count`: `{1, 2}`
- `fast_b_velocity`: `{97.5, 99.0}`
- `fast_b_pool_count`: `{2, 3}`
- `single_sensor_percentile`: `{92.5, 95.0, 97.5}`
- `single_sensor_count`: `{2, 3}`
- `single_pool_velocity`: `{97.5, 99.0}`
- `persistence_sessions`: `{0, 1, 2}`
- `catastrophic_percentile`: `{99.0, 99.5}`
- `catastrophic_sensor_count`: `{2, 3}`

Use coordinate/block search, not one giant combinatorial grid. Start from the incumbent values; optimize one route block at a time on training data, freeze the block winner, then move to the next block. Do not alter Green/Yellow/Orange semantics except where the incumbent Orange gate is read as a prerequisite to Pressure RED.

- [ ] **Step 1: Write failing tests** showing the incumbent config reproduces incumbent RED outputs on fixture rows.
- [ ] **Step 2: Run** and confirm failure before implementation.
- [ ] **Step 3: Implement** isolated rule replay/configuration without changing `engine.py`.
- [ ] **Step 4: Tune inside each chronological training fold only**, save fold-specific chosen config, then evaluate its untouched test year.
- [ ] **Step 5: Freeze one aggregate finalist config** using only training-fold evidence and sensitivity stability; then run the full 2017-2025 diagnostic replay.
- [ ] **Step 6: Commit**.

---

### Task 5: Challenger B and C — deterministic supervised RED models

**Files:**
- Create: `CODE/tw_g/red_supervised.py`
- Create: `CODE/tw_g/tests/test_red_supervised.py`
- Create: `DATA/derived/tw_g_job47/challenger_b/`
- Create: `DATA/derived/tw_g_job47/challenger_c/`

**Interfaces:**
- `fit_logistic_risk(X, y, l2, max_iter=500, learning_rate=0.05) -> LogisticRiskModel`
- `predict_risk(model, X) -> numpy.ndarray`
- `select_red_threshold(train_probability, train_labels, train_events, candidate_thresholds) -> float`
- `build_pool_feature_frame(twg_ledger) -> pandas.DataFrame`
- `build_sensor_feature_frame(sensor_panel) -> pandas.DataFrame`

Use a deterministic NumPy implementation of L2-regularized logistic regression so JOB47 introduces no dependency requirement. Standardize using training-fold statistics only. Missing values remain explicit: numeric features use a training-only neutral standardization fill of zero **after** adding a paired missingness indicator; never use future values to fill them.

**Target:** primary binary label is whether a 15%+ drawdown event is entered within the next 20 trading days. Report 20%+ severe label, 5-day and 60-day labels as secondary diagnostics.

**Frozen hyperparameters:**
- `l2`: `{0.1, 1.0, 10.0}`
- RED probability threshold candidates: `{0.30, 0.40, 0.50, 0.60, 0.70}`
- no hidden layers, trees, or additional model families in JOB47.

Challenger B features: P1-P7 risk/state/coverage, StressBreadth, Pressure, velocity/acceleration summaries, incumbent route flags, PIT/confidence/missingness indicators.

Challenger C features: only currently PIT-certified/materialized sensor values plus their availability/missingness indicators; no fail-closed/near-proxy slot is fabricated.

- [ ] **Step 1: Write failing tests** for deterministic fit, train-only scaling, missingness indicators, and 2026 rejection.
- [ ] **Step 2: Run** and verify failure.
- [ ] **Step 3: Implement** deterministic regularized logistic model and feature builders.
- [ ] **Step 4: Tune l2 and RED threshold only inside each training fold**, evaluate untouched test year.
- [ ] **Step 5: Freeze one B finalist and one C finalist** from cross-fold evidence, then run full-period diagnostic replay.
- [ ] **Step 6: Commit**.

---

### Task 6: Ablation, event exclusion, champion-vs-challenger decision

**Files:**
- Create: `CODE/tw_g/run_job47_red_tuning.py`
- Create: `CODE/tw_g/tests/test_job47_red_tuning.py`
- Create: `RESULTS/JOB47_TWG_RED_LINE_PREDICTIVE_TUNING_20260913.md`
- Create: `RESULTS/JOB47_TWG_RED_LINE_COMPARISON_20260913.json`
- Create: `RESULTS/JOB47_TWG_RED_EVENT_TIMING_20260913.csv`
- Create: `RESULTS/JOB47_TWG_RED_ABLATION_20260913.json`

**Interfaces:**
- `run_job47(root: Path) -> Job47Result`
- terminal recommendation enum: `CLEAR_ROBUST_WIN`, `TRADEOFF_NOT_CLEAR_WINNER`, `NO_CLEAR_WINNER`.

**Required ablations:** remove one pool family at a time for B; remove one sensor family/pool at a time for C; remove each RED route block for A. Report whether performance collapses because of one event or one fragile source family.

**CLEAR_ROBUST_WIN rule:** a challenger may receive this label only when all are true relative to TW-G3 champion:
1. 15%+ and 20%+ event recall are not worse on the primary chronological folds;
2. median drawdown already suffered at first RED is lower (earlier) on captured major/severe events;
3. false-RED days outside 10%+ event windows do not increase by more than 25% relative to champion;
4. at least 4 of the 6 `2020..2025` chronological test folds are non-inferior on the joint recall/timing/false-RED comparison;
5. no single event exclusion causes the candidate to lose all major-event detection ability;
6. nearby hyperparameter values show the same qualitative result;
7. PIT, source, replay, and 2026-seal checks pass.

If any requirement is mixed, return `TRADEOFF_NOT_CLEAR_WINNER`; if no challenger is materially better, return `NO_CLEAR_WINNER`.

- [ ] **Step 1: Write failing end-to-end test** using synthetic fixtures that verifies the runner produces all required files and refuses a dataset containing a 2026 date.
- [ ] **Step 2: Run** focused and full TW-G test suites; verify the new test initially fails.
- [ ] **Step 3: Implement** coordinator runner and deterministic output serialization.
- [ ] **Step 4: Execute JOB47 end-to-end** over 2017-2025.
- [ ] **Step 5: Run performance validation** on frozen finalists without changing their rules.
- [ ] **Step 6: Run focused rule audit/workspace hygiene** only for actual governance/ownership changes; ordinary research/code does not trigger broad backup. Perform Temporary Sweep before terminal checkpoint; do not delete/move research artifacts without separate cleanup approval.
- [ ] **Step 7: Verify** all tests, output hashes, 2026 exclusion, champion immutability (`git diff` shows no intentional `CODE/tw_g/engine.py` change), and deliverable completeness.
- [ ] **Step 8: Commit terminal research checkpoint**, update `CENTRAL/CURRENT_STATUS.md` only to record JOB47 terminal recommendation/gate, push main, and publish matching dispatch ACK.

## Terminal Boundary

JOB47 must stop after producing the comparison and recommendation. It must not replace the canonical RED boundary, tune Yellow/Orange/Recovery, start Job2, or open 2026. A `CLEAR_ROBUST_WIN` is a recommendation requiring explicit user approval for a later promotion task.
