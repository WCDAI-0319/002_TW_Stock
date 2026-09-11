# Job 1 GPT Prework Architecture

Status: `GPT_PREWORK_DESIGN_COMPLETE__EXECUTION_NOT_AUTHORIZED`

## 1. Purpose

This document records the Job 1 design work completed by GPT before any further Codex execution. It does not authorize execution. The user has explicitly required GPT to complete all feasible reasoning, architecture, sequencing, and acceptance-gate work before a Codex dispatch is created.

The objective remains to find robust relative-optimal alpha/trade-quality candidates for each Job 1 branch independently. Monster50, Rapid20, and any future alpha branch must not be merged during branch development. Job 2 later owns allocation, sizing, add/reduce behavior, and G/TW-G/Crash-driven capital/regime control.

2026 remains sealed.

---

## 2. Branch boundary

Each branch owns its own:

`Universe -> Select -> Entry -> Profit -> Exit -> executable trade ledger -> regime sensitivity`

Required branch separation:

- Monster50: independent primary/core alpha branch.
- Rapid20: independent challenger branch.
- No parameter, threshold, ranking score, or exit rule may be copied across branches merely because it works in the other branch.
- A common evaluation vocabulary is allowed, but not a common fitted model.
- Cross-branch allocation is Job 2 only.

Every branch must first have position-semantic correctness (`ONE_ACTIVE_POSITION_PER_CODE`) before its trade-return statistics are compared with another branch.

---

## 3. Calendar research protocol

### 3.1 Current data boundary

Current research source coverage begins in 2017. Monster50 requires 252 prior sessions, so 2017 is currently a warm-up year rather than a scored executable year. Do not lower the history requirement simply to manufacture 2017 trades. Full 2017 scoring requires 2016-or-earlier warm-up data.

### 3.2 Research-only opportunity partitions

Calendar labels are diagnostic proxies only; they may never be live model inputs.

- `GOOD_PROXY`: 2020, 2021, 2023, 2024, 2025
- `BRIDGE_PROXY`: 2019
- `STRESS_PROXY`: 2018, 2022
- `WARMUP`: 2017

The current Monster50 baseline already shows the economic separation: GOOD_PROXY years have materially higher mean return, MFE and large-winner frequency than 2018/2022, while 2019 behaves more like a low-opportunity bridge environment.

### 3.3 Development order

The research sequence is deliberately asymmetric to avoid flattening good-environment alpha into one mediocre all-weather parameter set.

1. **GOOD alpha discovery**
   - Descriptive winner/loser discovery may inspect all five GOOD_PROXY years.
   - Architecture creation must not claim this descriptive pass as out-of-sample evidence.
   - Initial architecture development should use 2020/2021, with 2023 as first architecture validation and 2024/2025 as increasingly strict strong-environment checks.
   - Once 2025 is exposed as a validation result, do not keep redesigning the architecture against 2025 without downgrading its holdout status.

2. **Architecture lock**
   - Lock feature families, score/state-machine meaning, execution timing, and model family before using BRIDGE/STRESS years to repair behavior.
   - Later weak-year work may alter approved parameter surfaces, not invent year-specific features/rules.

3. **STRESS surface development**
   - Use 2018 first as a stress-development proxy.
   - Use 2022 as the preferred independent stress check.
   - If a change is made after observing 2022, explicitly mark stress validation as consumed; do not claim 2022 remains a holdout.

4. **NEUTRAL / bridge behavior**
   - Do not fit a fully independent parameter bundle to 2019 alone.
   - Prefer monotonic interpolation / a stable shared neighborhood between GOOD and STRESS endpoints.
   - Use 2019 as a bridge sanity check against that interpolation.

5. **Final 2018-2025 replay**
   - Show every year.
   - Do not present an oracle result that switches parameter sets by calendar-year identity.
   - Until Job 2/G supplies a decision-time regime mapper, regime-surface combined returns are diagnostic only.

---

## 4. Regime-parameter surface contract

Job 1 may output one common branch architecture with regime-dependent parameter values.

Preferred representation:

- `GOOD` endpoint parameters
- `STRESS` endpoint parameters
- `NEUTRAL` produced by interpolation or a deliberately constrained middle neighborhood

Where practical, expose a continuous severity input `s in [0,1]`:

- `s=0`: GOOD surface
- `s=1`: STRESS surface

Job 1 owns the mapping from `s` to branch parameters. Job 2/G later owns the decision-time estimate of `s`.

Parameters that may vary with regime must be predeclared and preferably monotonic, for example:

- Select quality threshold: same or stricter as stress rises
- maximum candidate density: same or lower as stress rises
- Entry confirmation requirement: same or stricter as stress rises
- proof/failure tolerance: may tighten with stress only if data supports it
- runner giveback tolerance: may tighten with stress only if large-winner retention remains acceptable

Architecture, feature definitions, state ordering, and execution semantics must remain common. A different rule invented specifically for 2018 or 2022 is prohibited.

---

## 5. Monster50 baseline defects that must be resolved before model search

### 5.1 Corporate-action feature-sequence defect

The current Monster50 research snapshot attaches dated industry membership, removes `ca_quarantine60=True` rows, and only then computes rolling stock features. This compresses the per-code timeline.

Because the quarantine marks the event session and following 60 sessions, the first clean session is `t+61`. Under the current compressed sequence, `pct_change(60)` at `t+61` can reference a pre-event clean row rather than `t+1`, defeating the quarantine.

This is a deterministic semantic defect in the current pipeline, not merely a tuning concern.

### 5.2 Correct Monster50 CA-safe feature order

The required sequence is:

1. preserve all chronological rows;
2. attach the dated industry interval;
3. compute stock-only rolling features on the full chronological sequence using no implicit fill;
4. retain the corporate-action unsafe flag throughout feature construction;
5. after stock features are created, remove unsafe/invalid signal rows;
6. construct same-date industry and broad-market aggregates from clean, feature-valid constituents only;
7. derive industry-relative and stock-vs-industry features;
8. emit only clean decision-time feature rows.

Off-by-one contract:

- event session `t0` through `t+60`: ineligible;
- `t+61`: first potentially eligible session;
- its 60-session stock return must reference `t+1`, so the entire return window is post-event.

Old Monster50 baseline/tuning artifacts must be preserved but classified as `PRE_CA_SAFE_DIAGNOSTIC` after a corrected replay exists.

### 5.3 Required CA regression evidence before further Monster50 tuning

The eventual implementation task must prove, with tests before behavioral code changes:

- event through +60 sessions cannot emit eligible feature rows;
- first clean post-event ret60 does not bridge to pre-event price;
- no quarantined constituent feeds same-date industry/market aggregates;
- a clean no-event sequence retains correct stock-return/volatility behavior;
- 2026 remains rejected;
- corrected baseline is versioned, never overwrites old evidence.

---

## 6. Monster50 architectural diagnosis: missing D23 replacement

Run One D31 did not operate on the full market. It received sparse, preselected D23 pools. Run Two correctly removed the contaminated D23 membership, but then applied D31-style shapes directly to a broad source-generated universe with expanding-quantile substitutions.

That is not a semantic reconstruction of the old architecture. It removes an entire upstream quality-selection layer.

Evidence from the current corrected execution ledger:

- 3,073 executable trades;
- approximately 97.6% are `STRONG_BROAD`;
- current four-tier semantics have therefore effectively collapsed into one broad scanner.

Run One's 59/67/83-entry high-return cohorts are not deployable, but they demonstrate that sparse cohort quality can dominate downstream performance. The next Monster50 architecture therefore needs a fresh PIT-safe upstream quality/ignition layer serving the role that D23 once served. D31/D36 should remain lineage/challenger evidence rather than the mandatory architectural center.

---

## 7. Monster50 D23-replacement mother set

The new mother set should begin from all ordinary-equity decision dates that pass source, dated-industry, corporate-action, feature-maturity, and basic data-validity gates. Do not begin from Run One accepted membership.

No future outcome may be a live feature. Research labels may be used to train/evaluate models only under the maturity rules in Section 9.

The initial mother set should not force a small trade count. Sparsity should emerge from quality separation and later candidate ranking/gating.

---

## 8. PIT-safe feature families to make available

All features are computed at or before the signal-date close; earliest ordinary execution is the next tradable open unless a later confirmation rule explicitly delays entry.

### 8.1 Price momentum and persistence

- returns over 5/10/20/60/120 sessions where history permits;
- per-session log-momentum rates to compare horizons on a common scale;
- momentum acceleration such as 20-session rate minus 60-session rate;
- persistence: fraction of positive daily/weekly subperiod returns;
- current close relative to prior 20/60/120-session high.

### 8.2 Trend structure

- close/SMA20, close/SMA60, close/SMA120;
- SMA20/SMA60 and SMA60/SMA120 spreads;
- short-window slopes of moving averages / log price;
- higher-high / higher-low proxies from strictly historical windows;
- drawdown from prior rolling high.

### 8.3 Relative strength

- stock vs industry over 20/60 sessions;
- stock vs broad market / 0050 research proxy over 20/60 sessions where source semantics permit;
- industry vs broad market over 20/60 sessions;
- relative-strength acceleration / persistence.

The current interaction evidence makes `stock_vs_ind20` and `ret60` high-priority interaction variables, but neither is sufficiently clean as a standalone gate. Large winners occur across multiple volume and industry-RS buckets, reinforcing the need for multivariate interactions rather than another single threshold.

### 8.4 Volume / liquidity / participation

- volume 5/20 and 10/60 ratios;
- volume percentile or robust z-score using prior history;
- rolling traded-value proxy `close * volume` where appropriate;
- breakout-volume interaction;
- volume persistence rather than one-session spikes.

### 8.5 Volatility / efficiency

- realized volatility 10/20/60;
- ATR-like range percentage from OHLC;
- price efficiency ratio: net move divided by cumulative absolute move;
- momentum divided by volatility;
- drawdown velocity / recovery efficiency.

### 8.6 Daily candle / gap state

- next-open cannot be used at signal time, but current-day OHLC is available after close;
- close location within daily range;
- day return and intraday range;
- open-to-close move;
- gap from prior close;
- large-range reversal / expansion flags.

### 8.7 Industry and market breadth context

Using only clean constituents on each date:

- industry fraction with positive ret20 / ret60;
- industry fraction above relevant trend measures;
- dispersion of industry constituent returns;
- broad-market breadth analogues;
- industry leadership persistence.

These may inform branch quality/ranking. They do not replace G/TW-G, which remains Job 2.

---

## 9. Research-label and maturity contract

Using future outcomes as supervised research labels is allowed; using them as contemporaneous decision features or evaluating on the same labels used to select the exact rule is not.

This distinction is the core repair relative to Run One.

### 9.1 Proposed label family

Keep labels separate rather than forcing one arbitrary utility scalar:

- next-open anchored MFE over 20 and 40 sessions;
- next-open anchored MAE over 10/20/40 sessions;
- `hit20_40bd`;
- `hit50_40bd`;
- 20/40-session terminal return;
- early proof/failure labels for diagnostic model training;
- realized return under a fixed downstream reference exit may be used as a secondary target, but not as the only Select target because it couples Select to one Exit implementation.

Primary Select discovery should emphasize probability/ranking of high-opportunity outcomes and failure risk separately.

### 9.2 Label maturity

A training row is not eligible until its entire future label horizon is complete.

Use a conservative common embargo of at least 42 trading sessions for supervised 40-session labels / downstream ordering unless a narrower target explicitly proves a smaller maturity need. Near-end-of-sample incomplete labels stay excluded from training and are marked incomplete for evaluation.

No 2026 observation may mature a 2025 training label.

---

## 10. Candidate model families for Monster50 Select

Do not start with a huge architecture grid. Use three deliberately different, low-complexity families.

### Family A — Transparent multivariate rank score

- cross-sectional or prior-distribution normalized features;
- small number of monotonic components;
- explicit weights or rank aggregation;
- quality gate followed by rank;
- interpretable contribution table.

Purpose: robust BALANCED/HIGH_CAPTURE baseline.

### Family B — Staged Gate -> Rank -> Entry confirmation

- coarse hygiene/quality gate;
- multivariate rank inside eligible set;
- optional bounded price/volume/RS confirmation before next-open or later executable entry;
- candidate expires if confirmation never occurs inside the declared window.

Purpose: reproduce Run One-like sparsity without importing Run One membership.

### Family C — Constrained chronological learner

Allowed discovery models:

- regularized logistic/ordinal model;
- shallow tree / rule list;
- similarly interpretable low-complexity ranker.

Targets may include `hit20`, `hit50`, and early-failure probability. Predictions for any evaluation period must be generated from matured historical training rows only. No full-period train-and-score result may be promoted.

Purpose: discover stable interactions, then either retain as a challenger or distill into transparent rules if possible.

Do not escalate to complex black-box models unless these families fail and there is explicit evidence that complexity is justified.

---

## 11. Entry architecture contract

Entry is evaluated only after Select quality is credible.

Predeclared challenger types:

1. next-open immediate entry;
2. bounded continuation confirmation;
3. bounded pullback/reclaim confirmation;
4. relative-strength persistence confirmation;
5. invalidation-before-entry / candidate expiry.

Every delayed-entry design must report both avoided losers and missed/delayed large winners. Same-bar hindsight is prohibited.

---

## 12. Profit / Exit architecture contract

Current evidence shows blanket D3/D5 failure exits reduce overall mean/PF, while activated +50% winners are captured relatively efficiently. Therefore Exit is not the first optimization target.

Retain a common state-machine concept:

`NEW -> PROOF -> ACTIVATED -> RUNNER -> WARNING/EXIT`

Research priorities after Select/Entry:

- proof adequacy at bounded checkpoints;
- activation on a meaningful move;
- runner continuation using trend/RS/volatility state;
- warning / peak-giveback exits;
- no hard assumption that +30/+50 target is the final exit.

Any exit improvement must report false cuts of future +20/+50 winners and realized/MFE capture.

---

## 13. Monster50 experiment funnel

After CA-safe baseline regeneration, execute in this order:

### M0 — Baseline sanitation

- fix/verify CA-safe feature semantics;
- regenerate fixed existing M50 baseline;
- recheck only old RET60 Q20/Q40/Q60 as continuity diagnostics;
- all older metrics become PRE_CA_SAFE comparison evidence.

### M1 — Full mother-feature materialization

- create one versioned PIT-safe feature matrix from the allowlisted families;
- create isolated research labels with maturity metadata;
- feature table and label table remain logically separable.

### M2 — GOOD alpha discovery

- descriptive winner/loser separation;
- small Family A/B/C search;
- prioritize Select quality and rank separation;
- keep Entry/Exit reference behavior fixed initially.

### M3 — GOOD architecture validation

- test 2023, then 2024/2025 without uncontrolled redesign;
- prune unstable/tiny-sample candidates;
- retain at most three architecture finalists.

### M4 — Entry refinement

- test bounded confirmations only for surviving Select architectures.

### M5 — Profit/Exit refinement

- tune proof/activation/runner/warning state only after Select/Entry is fixed enough to prevent exit rules compensating for poor cohort quality.

### M6 — Stress parameter surface

- architecture frozen;
- calibrate a constrained STRESS endpoint using 2018;
- evaluate 2022;
- derive/check a neutral interpolation against 2019.

### M7 — Final all-year branch package

Return at most:

- `BALANCED`
- `HIGH_PRECISION`
- `HIGH_CAPTURE`

Do not force all three if evidence supports fewer.

---

## 14. Candidate acceptance / rejection logic

Use a Pareto decision, not one scalar score.

Required metrics:

- executable trades and yearly density;
- mean / median realized return;
- win rate;
- Profit Factor;
- average winner / loser / payoff ratio;
- >=+10/+20/+30/+50 share and absolute counts;
- retention of baseline large-winner opportunities where traceable;
- yearly expectancy;
- strong-year and stress-year behavior separately;
- MFE / MAE / capture efficiency / giveback;
- concentration by code, industry and top winning trades;
- parameter-neighborhood stability;
- chronological / holdout evidence;
- source/PIT status.

Reject or downgrade candidates that improve only because of:

- tiny sample size;
- a few outlier winners;
- one exact threshold point;
- destruction of most +20/+50 opportunities;
- year-specific switching;
- outcome leakage;
- execution assumptions that cannot occur live.

A sparse HIGH_PRECISION candidate may remain valid with lower coverage, but must prove quality across multiple years rather than mimic Run One's 59-row cohort by forcing density.

---

## 15. Rapid20 independent prerequisite contract

Rapid20 tuning does not begin until its own baseline is semantically corrected.

### 15.1 Active-position overlap

Current D46 replay evaluates every entry independently and does not suppress a new same-code trade while a prior same-code position remains active. Therefore current ~9,599 trade statistics are not directly comparable to corrected Monster50.

Required semantics:

- preserve every Rapid20 trigger;
- one active executable position per code;
- trigger before active exit date -> `SUPPRESSED_ACTIVE_POSITION`;
- trigger on the active exit date may be eligible for next-session re-entry under the same ordering used for Monster50;
- suppressed triggers remain research observations, not Job 1 adds/reductions;
- recompute yearly and aggregate baseline before any Rapid20 tuning.

### 15.2 Rapid20 benchmark CA risk

Rapid20 computes stock rolling features on the full chronological sequence, which avoids Monster50's compressed-time defect. However `rs20` currently merges the benchmark's `ret20` without requiring that the 0050 benchmark row itself is CA-clean.

The corrected Rapid20 contract must fail closed for RS features whenever the benchmark return on that date is not clean/valid under the same raw-price corporate-action convention. Do not allow a benchmark dividend discontinuity to contaminate every stock's relative-strength value.

### 15.3 Rapid20 tuning later

Only after overlap and benchmark-CA sanitation does Rapid20 receive its own independent GOOD/BRIDGE/STRESS analysis and its own parameter surfaces. Do not inherit Monster50 features or parameters automatically.

---

## 16. Formal source boundary

All current performance research remains proxy-only. Formal freeze still requires resolution/certification of raw market / 0050 provenance and corporate-action / adjusted-price convention. Dated industry intervals are available but do not close those remaining source gates.

Research can proceed under explicit proxy status, but no candidate may be called formally frozen while these blockers remain.

---

## 17. What is now genuinely execution-dependent

GPT has completed the feasible architecture and semantic prework for the next phase. The next unresolved facts require full local execution rather than additional reasoning:

1. exact numerical impact of the Monster50 CA feature-sequence correction on the candidate stream and 3,073-trade baseline;
2. regenerated CA-safe Monster50 feature/ledger artifacts;
3. only after that, large-scale full-universe feature materialization and candidate search;
4. Rapid20 exact same-code overlap count and corrected performance;
5. Rapid20 empirical impact of benchmark CA sanitation.

No Codex task is authorized by this document. The current job state should remain `IDLE_GPT_PREWORK` until the user separately authorizes execution after reviewing this prework boundary.
