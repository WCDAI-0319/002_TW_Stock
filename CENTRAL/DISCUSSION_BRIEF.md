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

## User direction for remaining Job 1

User conclusion is to retain Monster50 and Rapid20 as separate lanes, but tune them. Current priority is not portfolio, sizing, add/reduce, G, Crash or Recovery execution. Job 1 must improve signal/trade quality first.

Required research questions, in order:

### Gate A — Profit capture / exit efficiency

For the 3,073 executable Monster50 trades, determine whether selected winners are already good opportunities but current exits fail to capture enough of their available move.

Compute at minimum:
- MFE and MAE over the trade path
- realized return
- realized/MFE upside-capture ratio, with sane handling when MFE <= 0
- peak-to-exit giveback
- holding time
- exit reason
- yearly and entry-tier breakdowns

Distinguish clearly between:
1. poor stock selection (low MFE from the start)
2. good selection but poor profit capture (high MFE, low realized return / high giveback)

### Gate B — Winner and loser characteristics

Find decision-time characteristics shared by strong winners and by poor trades.

Analyze at least:
- entry tier: STRONG_CORE / STRONG_BROAD / WEAK_CORE / WEAK_BROAD
- candidate rank / daily Top1-Top5 position where reconstructible
- existing decision-time features such as industry_rs20, stock_vs_ind20, vol20, ret60, vol5_20, ret20
- industry / market context that is available point-in-time without using future outcomes as an input
- interaction effects rather than isolated one-factor conclusions

Compare groups such as:
- losers
- ordinary winners
- >=+10%
- >=+20%
- >=+30%
- >=+50%

The objective is to identify filters/rankers that remove low-quality entries while preserving a high share of large-winner opportunities.

### Gate C — Early loser exit

Determine whether eventual poor trades become distinguishable early enough to exit before large losses while not destroying future big winners.

Study path behavior at practical early checkpoints, such as Day 2/3/5/10 where data allows, including:
- return path
- drawdown / MAE velocity
- momentum deterioration
- price/volume behavior
- relative-strength deterioration
- existing D44/D42 state where relevant

Any early-exit candidate must be evaluated for false exits on later >=+20% and >=+50% winners.

### Gate D — Autonomous idea exploration

Only after A-C are understood, open a bounded autonomous research phase for additional outcome-safe ideas. Candidate ideas may include new decision-time interactions, ranking structures, quality filters, or exit logic, but must follow the validation funnel and anti-overfit constraints in SPEC.

Do not brute-force hundreds of exact points and select the maximum. Prefer stable neighborhoods and interpretable interactions.

## Year/regime interpretation

User wants poor calendar years examined separately because some weakness may be caused by broad market conditions. Current corrected Monster50 weak years include 2018 and 2022.

Important boundary:
- Job 1 must still show the underlying lane performance in those years and diagnose why it weakens.
- Do not retrospectively remove bad years or use future-known year labels.
- Crash / TW-G / regime overlay can later reduce exposure if the bad environment is identifiable point-in-time, but that is a later overlay and must not be used to hide a weak Job 1 selector.
- Preserve the alpha characteristics of stronger years while identifying what is structurally different in weak years.

## Job 1 optimization objective

Do not optimize trade count alone or mean return alone.

Use a Pareto view across:
- mean realized return
- median realized return
- win rate
- Profit Factor
- trade density
- >=+20% and >=+50% opportunity retention/capture
- yearly stability
- outlier/concentration dependence
- robustness across neighboring parameters / leave-one-year-out where appropriate

A candidate that achieves high mean return only by collapsing to a tiny sample is not automatically better.

## Current architectural constraints

- Monster50 = primary/core lane.
- Rapid20 = independent secondary lane; preserve and tune separately.
- They do not replace each other and should not be merged during Job 1.
- one active position per code defines executable-trade counting for current Job 1 performance evaluation.
- all trigger signals remain preserved for later Job 2 sizing/add-reduce research.
- 2026 remains sealed.
- no accepted-trade replay as upstream source generation.
- no year-specific hindsight exceptions.
- no Job 2 portfolio/sizing/add-reduce work in this phase.
