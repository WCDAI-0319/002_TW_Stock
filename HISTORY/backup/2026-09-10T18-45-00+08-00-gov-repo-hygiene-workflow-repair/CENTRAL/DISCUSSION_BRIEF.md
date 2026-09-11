# Discussion Brief

Status: ACTIVE — GPT PREWORK, NO CODEX TASK

## 1. Current Job 1 boundary

Job 1 remains open. The user has authorized autonomous redesign inside each alpha branch, but explicitly requires GPT to complete all feasible prework before any new Codex dispatch.

Current Codex state is `IDLE_GPT_PREWORK`. Do not execute a prior READY task.

Hard boundaries remain:
- development/evaluation data: 2017-2025 only;
- 2026 outcome remains sealed until Job 5;
- Run One root is read only;
- no Job 2 allocation, sizing, compounding, add/reduce, G/TW-G/Crash/Recovery execution;
- no calendar-year identity as a live rule;
- no future MFE/first-hit/accepted membership as decision-time input.

## 2. Branch isolation is mandatory

Every alpha branch is an independent engine and must be tuned independently.

- `Monster50`: independent Select -> Entry -> Profit -> Exit -> trade ledger -> regime response surface.
- `Rapid20`: independent Select -> Entry -> Profit -> Exit -> trade ledger -> regime response surface.
- Future branches follow the same rule.

Do not merge Monster50 and Rapid20 during Job 1 and do not transfer parameters merely because another branch performs well. Shared evaluation tooling/metrics is allowed; shared parameter authority is not.

Final cross-branch allocation and regime-weighting belong to Job 2.

## 3. Monster50 corrected executable baseline

The old independent ledger counted same-code retriggers as independent hypothetical trades. The corrected authoritative research semantics are `ONE_ACTIVE_POSITION_PER_CODE` while retaining every trigger separately.

- total trigger signals: 9,410
- old independent trades: 9,345
- executable non-overlapping trades: 3,073
- suppressed active-position retriggers: 6,282
- insufficient horizon triggers: 55
- suppression vs old independent count: 67.22%

Corrected baseline:
- mean realized return: +1.51%
- median: -2.08%
- win rate: 41.72%
- PF: 1.27
- >=+20% share: 13.67%
- >=+50% share: 3.12%

All 6,282 suppressed triggers remain research evidence for future Job 2 add/reduce analysis and must not become Job 1 adds.

## 4. Existing bounded tuning result

Existing non-frozen selection challengers:

- `RET60_Q20`: 2,585 trades; mean +1.97%; win 42.71%; PF 1.36; 7/8 positive years; retains ~81.67% of baseline >=+20 opportunities and 75.00% of >=+50 opportunities.
- `RET60_Q40`: 2,046 trades; mean +2.50%; win 43.60%; PF 1.46; 6/8 positive years; retains ~59.29% of >=+20 and 53.13% of >=+50 opportunities.
- `RET60_Q60`: diagnostic boundary only; aggregate mean +2.12%, win 44.13%, PF 1.37; substantially lower high-upside retention.

Important semantic detail: these RET60 filters are daily cross-sectional gates among the already generated Monster50 candidates, not a replacement for the missing upstream high-quality pool.

Simple D3/D5 early exits reduced loser damage but lowered the joint objective and are not incumbents.

## 5. Run One forensic teacher evidence

Verified Run One realized replay results:
- D47 + D44/D42: 59 trades; mean +17.76%; median +11.11%; win 59.32%; PF 3.60.
- D50-BALANCED + D44/D42: 83 trades; mean +15.32%; median +8.33%; win 54.22%; PF 3.39.
- D50-QUALITY + D44/D42: 67 trades; mean +15.98%; median +8.33%; win 55.22%; PF 3.23.

These are real realized-return replays and are not explained by same-code overlap, but the upstream cohorts are outcome-selected/future-informed and therefore diagnostic teacher sets only.

Exact Run One membership or thresholds may never be promoted into Run Two live rules.

## 6. Critical GPT prework finding — the missing D23 replacement layer

The current Run Two `M50-R2-D31STYLE-V1` should not be treated as merely an under-tuned D31 model.

Run One D31 did NOT start from the full market. It consumed two preselected D23 pools. D23 itself was selected/ranked using future hit-rate/outcome evidence and cannot be reused.

Run Two removed the contaminated D23 membership, then applied D31-style shapes directly to a broad source-generated universe using expanding quantile substitutions. This changes the architecture, not just parameter values.

Observed consequence:
- 2,998 of the 3,073 executable Monster50 trades are `STRONG_BROAD` (~97.6%);
- `STRONG_CORE` contributes only 74 trades and `WEAK_BROAD` 1 trade;
- the intended tier architecture has effectively collapsed into one broad scanner.

Therefore the main Job 1 hypothesis is now:

> the primary missing component is a PIT-safe upstream quality/cohort generator replacing contaminated D23; D31/D36 should become lineage/challenger evidence rather than the center of the new Select architecture.

### Industry-RS semantic warning

Current proxy defines:
`industry_rs20 = industry_ret20 - market_ret20`.

Current `STRONG_BROAD` uses `industry_rs20 <= expanding 50th percentile` plus high volume ratio. That biases the pool toward industries lagging the broad market.

The recovered Run One D31 clause was an absolute permissive cap (`industry_rs20 <= 0.103831...`) inside an already selected D23 pool, not a median-underperformer selector on the full universe. The quantile substitution must therefore NOT be assumed semantically equivalent.

Feature direction and tier meaning must be rediscovered from PIT-safe evidence.

## 7. Profit/Exit prework finding

Current baseline downstream mechanics:
- next-open entry;
- D10 observed proof check: MFE >=15% and drawdown >-15% to continue; otherwise next-open D44 proof-failure exit;
- after proof pass, D42 activates after +30%; uses warning/breakdown logic; currently exits after a +50% continuation target rather than indefinitely running the winner; terminal horizon ~40 sessions.

Path evidence shows the main dilution occurs before/at ignition, not mainly in already activated winners:
- 2,272 / 3,073 trades (~73.9%) are D44 proof failures;
- 1,445 trades are eventual losers with MFE <10% in the D44 proof-failure bucket;
- existing D3/D5 blanket early exits cut too many later winners and reduce aggregate mean/PF;
- D42 `>=+50%` continuation outcomes show high realized/MFE capture in the existing diagnostics.

Implication:
1. priority 1 = better Select / ignition probability;
2. priority 2 = better quality ranking;
3. priority 3 = Entry confirmation / invalidation before committing capital;
4. priority 4 = extend Profit/Exit for true runners after selection quality improves.

Do not keep inventing stop-loss rules before fixing the upstream pool.

## 8. Calendar/regime research structure

### 2017
Under the current source and warm-up contract, 2017 is warm-up rather than a scored execution year.

Reasons:
- current feature/candidate protocol requires 252 prior sessions;
- Run Two and recovered legacy OHLCV currently cover 2017-2025 only;
- the current research snapshot explicitly rejects pre-2017 input.

To make 2017 a full scored year, a new 2016-or-earlier OHLCV warm-up source and an explicit warm-up-only data contract would be required. Do not lower the 252-session requirement merely to manufacture 2017 trades.

### Ex-post research partitions
Current evidence supports using the following as diagnostic/teacher partitions:

- `ALPHA_DISCOVERY / HIGH_OPPORTUNITY`: 2020, 2021, 2023, 2024, 2025
- `BRIDGE / NEUTRAL`: 2019
- `STRESS`: 2018, 2022
- `WARMUP`: 2017

These labels are research-only. Calendar year may never choose a live parameter set.

### Why these partitions are useful
Monster50 weighted baseline diagnostics:
- strong 5 years: 1,978 trades; mean ~+2.47%; win ~43.83%; MFE ~16.11%; proof-failure ~70.68%; >=+20 ~15.93%; >=+50 ~3.89%.
- 2019 bridge: mean +0.33%; win 39.13%; MFE 10.84%; proof-failure 81.59%; >=+20 9.21%; >=+50 1.28%.
- 2018+2022 stress: 704 trades; mean ~-0.53%; win ~37.22%; MFE ~11.73%; proof-failure ~78.84%; >=+20 ~9.80%; >=+50 ~1.99%.

Existing RET60 diagnostic surfaces also show parameter-regime interaction:
- across the five strong years, Q40 has the best simple average yearly return (~+3.86%) versus baseline ~+2.41%, Q20 ~+3.09%, Q60 ~+3.01%;
- 2019 bridge does not favor Q40;
- across 2018/2022, Q60 is the best of this narrow RET60-only probe, though this does NOT make Q60 a final stress parameter.

This supports regime-conditioned parameter surfaces, not a single universal parameter set.

## 9. Regime-dependent parameter-surface contract

Within each alpha branch, Job 1 may develop ONE architecture with up to three parameter surfaces:

- `GOOD / AGGRESSIVE`
- `NEUTRAL / BRIDGE`
- `STRESS / DEFENSIVE`

Rules:
1. architecture, feature definitions and state-machine semantics remain common across surfaces;
2. parameter values may differ by surface;
3. no surface may contain a calendar-year-specific exception;
4. Job 1 may evaluate surfaces conditionally by research regime but may NOT claim a hindsight-switched combined strategy return;
5. live surface selection/interpolation is a later Job 2 / G responsibility using decision-time observable regime state;
6. where economically sensible, worsening regime should not loosen Select/Entry quality (e.g. candidate cap/quality threshold/confirmation should be monotonic or explicitly justified if not);
7. avoid many discrete regimes; three surfaces is the default maximum to control overfit.

Job 1 output therefore becomes, per branch:
`architecture + GOOD params + NEUTRAL params + STRESS params + response diagnostics`, not one forced universal parameter vector.

## 10. Strong-year-first development rhythm

For each branch separately:

### Stage A — alpha architecture discovery
Focus discovery on 2020/2021/2023/2024/2025 to answer what a genuinely good trade looks like when the opportunity set exists.

Use outcome groups only as labels/diagnostics. Do not use future values as live features.

Required robustness:
- leave-one-strong-year-out sensitivity for architecture/rule stability;
- parameter-neighborhood checks;
- outlier/top-code/industry dependence;
- any learned model must still use chronological walk-forward predictions with label-maturity lag.

### Stage B — bridge
Add 2019 after a small architecture shortlist exists.

Do not redesign the whole model to fit 2019. Determine which parameter changes within the same architecture improve bridge behavior without destroying strong-year alpha.

### Stage C — stress
Add 2018 and 2022.

Stress surfaces may be stricter but must remain the same architecture. Do not create 2018-only or 2022-only rules. Track whether improvement comes from fewer bad entries, stronger confirmation, loser containment, or merely tiny sample size.

### Stage D — full diagnostic recombination
After each surface is defined, cross-test every surface across every 2018-2025 year. This reveals sensitivity and prevents a surface from being meaningful only in its teacher years.

Do NOT create an oracle year-switched total return. Combined live performance waits for Job 2/G regime selection.

## 11. Monster50 next architecture — GPT pre-Codex design

The main new Select should start from the full eligible ordinary-equity daily universe after source/warm-up/quarantine rules, NOT only the current D31-generated 9,410 triggers.

### Layer M1 — PIT-safe upstream quality / ignition pool (D23 replacement)
Build a decision-time feature table. Existing safe features remain available:
- ret20, ret60, vol20, vol5_20;
- industry_ret20 / market_ret20 context;
- industry_rs20;
- stock_vs_ind20.

Candidate additional OHLCV-derived features to predeclare before large search:
- ret5 / ret10 / ret20 / ret60 / optional ret120;
- momentum acceleration / persistence measures;
- distance to 20/60-day high and drawdown from rolling high;
- short/medium volatility ratio and range expansion;
- volume 1/5/20-day participation ratios or ranks;
- close location / gap / intraday range features observable at signal close;
- price-path efficiency / trend persistence;
- stock-vs-industry and industry-vs-market strength at multiple horizons;
- cross-sectional percentile/rank versions to reduce scale/regime drift.

Broad-market state features should be retained primarily for later regime-response diagnostics/G handoff rather than silently embedding a Job 2 regime gate inside Job 1.

### Layer M2 — quality score / rank
Test two transparent families before escalating complexity:
1. interpretable multivariate score/rule list;
2. constrained chronological classifier/ranker challenger.

A learned challenger may use past completed future-path labels as TRAINING TARGETS only if label maturity is respected. For example, an MFE-40 target for a decision date may be trained only on observations whose full 40-session outcome was already known before that decision date.

Useful research targets may include:
- D10 proof pass / fail;
- MFE >=20/30/50 within a declared horizon;
- realized positive return under a fixed downstream exit.

Targets are never live inputs.

### Layer M3 — Entry
After the upstream pool is improved, compare:
- immediate next-open entry;
- bounded 1-3 session confirmation;
- breakout/continuation confirmation;
- reclaim/pullback confirmation;
- signal invalidation before entry.

Every confirmation decision executes no earlier than the next executable open after the observation and must report missed large winners.

### Layer M4 — Profit/Exit
Keep current D44/D42 as a baseline comparator, but test a common-state-machine runner architecture after selection quality is improved:
- proof/failure state;
- activation state around a material move;
- warning/trend-deterioration state;
- continuation/runner state instead of automatically capping all strong winners near +50%;
- next-open execution after any close-observed state;
- coarse max-hold / peak-giveback / trend-warning neighborhoods only.

Do not add/reduce position size.

## 12. Monster50 candidate roles to seek

At most three non-dominated final candidates:
- `BALANCED`: best joint mean/median/win/PF/year stability/high-upside capture;
- `HIGH_PRECISION`: sparse, materially higher-quality cohort; must prove it is not tiny-sample/outlier luck;
- `HIGH_CAPTURE`: preserves a large fraction of >=+20/>=+50 opportunities while improving baseline quality.

Current Q20/Q40 remain comparison anchors, not architecture constraints.

## 13. Rapid20 prework and blocker

Rapid20 remains independent.

Current D46 Max research proxy:
- 9,599 independent replay trades;
- mean +0.97%; median -3.00%; win ~41.84%; PF 1.13; 5/8 positive years;
- positive years are 2020/2021/2023/2024/2025;
- 2019 is near zero/negative; 2018 and 2022 are negative, broadly matching the same market opportunity partition seen in Monster50.

However the current Rapid20 D46 replay loops over every entry independently and contains no same-code active-position suppression. Therefore the 9,599 count and all derived performance metrics are NOT yet position-semantically comparable to corrected Monster50.

Before any substantive Rapid20 tuning:
1. preserve all Rapid20 trigger signals;
2. add one-active-position-per-code audit semantics analogous to Monster50;
3. compute actual suppressed-trigger count and corrected executable ledger;
4. recompute yearly/overall metrics;
5. only then begin Rapid20-specific Select/Entry/Profit/Exit/regime-surface research.

Do not assume the magnitude of Rapid20 overlap until the ledger audit is executed.

## 14. Optimization / validation contract

Do not optimize one scalar metric.

For every serious architecture/surface report:
- executable trade count and yearly density;
- mean and median realized return;
- win rate;
- PF;
- average winner/loser and payoff ratio;
- >=+10/+20/+30/+50 share and absolute count;
- retention of baseline >=+20/>=+50 opportunities where traceable;
- MFE, MAE, realized/MFE capture and peak giveback;
- yearly results;
- positive-year count and worst year;
- leave-one-year-out / strong-year exclusion sensitivity;
- chronological walk-forward result for learned models;
- parameter neighborhood stability;
- top-trade, top-code and industry concentration dependence;
- execution/PIT sanity.

Keep an experiment registry and prune dominated candidates early. Do not create hundreds of permanent intermediate artifacts.

## 15. What GPT can finish before Codex

GPT prework owns and should finish:
- branch isolation contract;
- year/regime research partitions and anti-hindsight boundary;
- regime-surface interface for future G;
- identification of the missing D23 replacement layer;
- feature-family allowlist and target-label timing rules;
- Select -> Entry -> Exit experiment ordering;
- Monster50 candidate architecture families;
- Rapid20 semantic blocker definition;
- final experiment acceptance/robustness contract.

Codex should be dispatched only when work requires local execution over full ledgers/raw OHLCV, specifically:
- counting/fixing Rapid20 active-position overlap;
- materializing full-universe enriched Monster50 features;
- chronological model/rule fitting and large-scale replay;
- Entry/Exit state-machine replay;
- candidate Pareto and robustness computation.

Until a new explicit READY dispatch is published, Codex remains unauthorized.
