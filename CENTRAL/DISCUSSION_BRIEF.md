# Discussion Brief

Status: ACTIVE

## Context

Job 1 Monster50 currently has a fresh research-proxy pipeline and a corrected one-active-position-per-code trade interpretation. Rapid20 remains an independent secondary lane and is not a replacement for Monster50.

## Critical correction from direct GPT audit

The prior Monster50 `independent_trade_ledger_2017_2025.csv` counted every qualifying signal as an independent hypothetical trade, even when the same code already had an active position. That inflated apparent trade density.

The corrected audit preserves all signals while separating executable trades from overlapping triggers:

- total trigger signals: 9,410
- prior independent trades: 9,345
- executable one-active-position-per-code trades: 3,073
- suppressed same-code active-position triggers: 6,282
- insufficient-exit-horizon signals: 55
- overlap suppression rate vs prior independent trades: 67.22%

Corrected executable-trade research metrics:

- mean realized return: +1.51%
- median realized return: -2.08%
- positive rate / win rate: 41.72%
- Profit Factor: 1.27
- >=+10%: 20.31%
- >=+20%: 13.67%
- >=+30%: 8.23%
- >=+50%: 3.12%

Yearly executable trades / mean return:

- 2018: 298 / -0.21%
- 2019: 391 / +0.33%
- 2020: 437 / +4.56%
- 2021: 380 / +1.48%
- 2022: 406 / -0.76%
- 2023: 384 / +1.77%
- 2024: 411 / +2.31%
- 2025: 366 / +1.91%

Canonical audit artifacts now exist under:
`DATA/derived/monster50_job1/research_proxy_replay_20260910/`

- `active_suppressed_trade_ledger_2017_2025.csv`
- `trigger_signal_ledger_2017_2025.csv`
- `active_suppression_metrics.json`

The trigger ledger intentionally preserves repeated signals during an active holding and records active entry/exit plus repeated-trigger index. These repeated triggers are reserved for future Job 2 add/reduce sizing research. Job 1 must not use them as new entries or optimize add/reduce behavior.

## Completed Job 1 tuning checkpoint

`RESULTS/JOB_1_TUNING_CONCLUSION_PACKAGE_20260910.md` tested the corrected 3,073-trade baseline.

Main non-frozen finalists:

- `RET60_Q20`: 2,585 trades; mean +1.97%; win rate 42.71%; PF 1.36; 7/8 positive years; retains 81.67% of baseline >=+20 opportunities and 75.00% of >=+50 opportunities.
- `RET60_Q40`: 2,046 trades; mean +2.50%; win rate 43.60%; PF 1.46; 6/8 positive years; retains 59.29% of >=+20 opportunities and 53.13% of >=+50 opportunities.

Simple D3/D5 early exits did not improve the overall objective. The best tested defensive D5 exit reduced loser damage but lowered aggregate mean return, win rate and PF, so it was not promoted.

Interpretation: current tuning proved that selection quality can be improved, but the gain is still modest and remains far below the remembered Run One sparse high-quality cohorts. Job 1 is not frozen.

## Run One forensic finding

`RESULTS/JOB_1_RUN1_FORENSIC_PERFORMANCE_COMPARISON_20260910.md` was completed using Run One as STRICTLY READ ONLY and an authority-first search order.

Best verified Run One realized replay results:

- D47 + D44/D42: 59 trades; mean +17.76%; median +11.11%; win rate 59.32%; PF 3.60.
- D50-BALANCED + D44/D42: 83 trades; mean +15.32%; median +8.33%; win rate 54.22%; PF 3.39.
- D50-QUALITY + D44/D42: 67 trades; mean +15.98%; median +8.33%; win rate 55.22%; PF 3.23.

These high numbers are real realized replay returns, not merely MFE, and same-code overlap does not explain the gap. However they are NOT apples-to-apples with Run Two because the Run One cohorts were sparse and were produced/evaluated using outcome-selected upstream pools and future +50% / MFE / first-hit labels. Those memberships and exact thresholds are diagnostic-only and cannot be imported as live rules.

Main lessons that remain valid for Job 1 research:

1. The dominant gap is likely Select/Entry cohort quality, not only Exit.
2. Sparse high-quality cohorts can produce far higher realized return/trade than the current 2,000-3,000-trade stream.
3. Run One can be used as a teacher/diagnostic cohort to discover decision-time characteristics, but its future-informed membership cannot be copied.
4. Run One exit semantics also differ from current Run Two next-open replay and may contribute materially to profit-capture differences.
5. The old large aggregate `Profit_Sum` values are equal-unit sums, not portfolio NAV returns.

## User directive — autonomous Job 1 relative-optimum search

The user has now explicitly authorized autonomous redesign within Job 1. Direction, methods and objectives are considered sufficiently specified; do not ask the user to choose parameters or architectures during the search unless a genuine non-reconstructable external dependency blocks progress.

The search is NOT limited to:

- current D31 shape
- current RET60 thresholds
- current four entry tiers
- current daily ranking method
- current Entry confirmation design
- current D44/D42 exact structure
- existing parameter ranges

Codex may redesign or add PIT-safe Job 1 Select / Entry / Profit / Exit logic and may create new candidate architectures, provided the validation and leakage boundaries below are preserved.

### Desired result

Find a relative-optimal Job 1 frontier and return 2-3 serious candidates rather than forcing one scalar winner.

Preferred candidate roles:

1. `BALANCED`: best overall tradeoff across realized return/trade, win rate, PF, median, yearly robustness and large-winner capture.
2. `HIGH_PRECISION`: substantially fewer, materially higher-quality trades, explicitly testing whether a PIT-safe Run Two cohort can approach the sparse quality seen in Run One without importing contaminated membership.
3. `HIGH_CAPTURE`: preserve a large fraction of >=+20% / >=+50% opportunities while still materially improving the baseline quality metrics.

These are role labels, not fixed numerical targets. Do not force an arbitrary trade count, win rate or return threshold.

### Search principles

- Use the 3,073 one-active-position-per-code trades as the current executable baseline.
- Preserve all 9,410 trigger signals as a separate signal ledger for Job 2; repeated active-position triggers must not become adds/reductions in Job 1.
- Explore Select, Entry, Profit and Exit jointly where evidence supports interaction; do not assume each can be optimized independently.
- Use Run One final-authority sparse cohorts only as diagnostic/teacher sets: inspect what was knowable at signal time, then test those concepts on the full Run Two development universe under PIT-safe rules.
- Allow new PIT-safe features from price, volume, trend, volatility, relative strength, industry context, market context and failure/proof paths where sources permit.
- Transparent scoring/rule systems are preferred, but simple statistical/ML challengers may be used for interaction discovery if they are strictly walk-forward / out-of-sample within 2017-2025, do not consume future labels at decision time, and produce interpretable/stable evidence. A black-box full-period fit is not acceptable.
- Do not brute-force huge exact grids and select the maximum. Use coarse discovery, prune dominated regions, then test neighborhoods and leave-one-year-out / walk-forward stability.
- Explicitly measure whether gains come from genuine quality separation versus tiny-sample luck or top-winner dependence.

### Weak-year boundary

2018 and 2022 should remain visible and diagnostically separated. The user expects broad-market Crash/TW-G logic may later defend weak environments, but Job 1 must not use known calendar-year identity or future regime knowledge to hide them. Preserve strong-year alpha while reporting whether weak-year damage appears selector-driven, exit-driven or opportunity-set/regime-driven.

### Non-negotiable boundaries

- 2017-2025 development/evaluation only.
- 2026 remains sealed until Job 5.
- Run One root remains READ ONLY.
- No Job 2 allocation, sizing, compounding, portfolio capacity, add/reduce logic, G/TW-G/Crash/Recovery overlay execution.
- No year-specific hindsight exceptions.
- No accepted/winner membership or future MFE/first50 labels as live upstream inputs.
- No silent overwrite of baseline or prior finalists; every new candidate must be versioned and reproducible.

## Job 1 optimization objective

Do not optimize trade count alone, win rate alone or mean return alone.

Use a Pareto view across at minimum:

- mean realized return/trade
- median realized return/trade
- win rate
- Profit Factor
- average winner / average loser / payoff ratio
- executable trade density and yearly density
- >=+10/+20/+30/+50 shares
- absolute and relative retention of baseline >=+20 / >=+50 opportunities where traceable
- yearly expectancy and positive-year count
- worst-year expectancy
- leave-one-year-out / walk-forward stability
- parameter/architecture neighborhood robustness
- top-trade / top-code / industry concentration dependence
- profit-capture efficiency versus MFE / peak giveback

A high-return candidate that depends on a tiny sample, one exact parameter point, a handful of outliers, or severe destruction of large-winner coverage is not automatically superior.

## Current architectural constraints

- Monster50 = primary/core lane.
- Rapid20 = independent secondary lane and should remain separate; it may be revisited only if useful after Monster50 relative-optimum work, but must not be merged into Monster50.
- one active position per code defines executable-trade counting for current Job 1 performance evaluation.
- all trigger signals remain preserved for later Job 2 sizing/add-reduce research.
- 2026 remains sealed.
- no Job 2 portfolio/sizing/add-reduce work in this phase.
