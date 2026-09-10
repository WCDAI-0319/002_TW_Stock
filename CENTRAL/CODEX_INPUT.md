status: COMPLETED
watcher_execution: MANUAL
task_id: JOB1-PERFORMANCE-TUNE-AND-AUTONOMOUS-RESEARCH-20260910-09
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input

## Job 1 — performance tune, winner capture, loser pruning, then bounded autonomous research

### Current authoritative baseline
Use the one-active-position-per-code Monster50 semantics now merged to main.

Monster50 current research baseline:
- trigger signals: 9,410
- executable non-overlapping trades: 3,073
- suppressed active-position triggers: 6,282
- average realized return/trade: ~+1.51%
- median: ~-2.08%
- win rate: ~41.72%
- Profit Factor: ~1.27
- +10/+20/+30/+50 realized-return shares: ~20.31% / 13.67% / 8.23% / 3.12%
- negative-average years under current baseline: 2018 and 2022

The full trigger ledger must remain preserved for future Job 2 add/reduce-position research. Job 1 must NOT convert repeated triggers into adds/reductions.

Rapid20 remains a separate independent lane. Do not merge, replace, or use it as a substitute for Monster50. This task primarily tunes Monster50, but final reporting should retain Rapid20 as a separate comparison lane where existing comparable metrics are available.

### Objective
Improve Job 1 stock-selection and trade-management quality before Job 2.

Primary goals, jointly optimized rather than one metric at a time:
1. capture more of the upside already present in selected winners;
2. identify decision-time features shared by strong winners / large-upside trades;
3. identify early decision-time/path features shared by losers and exit bad trades earlier where robust;
4. improve win rate, mean net return/trade and Profit Factor without destroying +20%/+50% winner capture or collapsing trade density;
5. after the above structured work, allow bounded autonomous idea generation for additional Select/Entry/Profit/Exit improvements;
6. preserve strong-year performance while separately diagnosing weak years; do NOT use known weak-year labels as a fitting input or hide weak years with hindsight regime filters.

### Hard boundaries
- 2017-2025 research/development only; 2026 outcomes remain sealed.
- No Job 2 allocation, sizing, compounding, add/reduce-position logic, portfolio capacity, G/TW-G/Crash/Recovery overlays.
- Crash/regime may be discussed only as a later hypothesis for weak-year handling; it must not be used to retrospectively exclude 2018/2022 or other weak years in this Job.
- Keep all 9,410 trigger signals. Suppressed active-position triggers are evidence for Job 2, not executable Job 1 trades.
- Use 3,073 one-active-position-per-code trades as the executable Monster50 baseline unless a discovered implementation defect requires a clearly documented correction.
- No year-specific exceptions.
- No outcome leakage into decision-time features.
- Do not optimize against exact-point maxima. Require neighborhood/stability evidence.

## Work structure
This is one coordinated Job. Logical analysis can be split into three research workstreams plus one coordinator, but avoid concurrent edits to the same files. Coordinator owns final integration and candidate selection.

### Workstream A — Profit / Exit efficiency
For every executable Monster50 trade compute path-level diagnostics where source data permits:
- MFE from entry until actual exit
- MAE from entry until actual exit
- realized return
- upside capture efficiency; define carefully for positive MFE, e.g. realized_return / MFE
- peak-to-exit giveback = MFE - realized_return
- time to MFE
- MFE at D2/D3/D5/D10/D20 where horizon permits
- realized-return versus MFE buckets
- exit reason × MFE × realized-return matrix

Answer:
- Are selected winners actually good opportunities but current exits give back too much?
- Which exit types leave the most unrealized upside?
- Can robust alternative exit logic raise realized/MFE capture without sacrificing tail winners?

Test alternative Profit/Exit ideas only if they use information available at that point in time. Include parameter neighborhoods and yearly stability.

### Workstream B — Winner vs loser feature / interaction analysis
Create outcome groups for diagnostics only, never as signal inputs:
- losers (<0)
- small winners 0 to +10%
- +10% to +20%
- +20% to +30%
- +30% to +50%
- >=+50%

Using only entry/signal-time features already available or newly derived from PIT-safe historical data, compare distributions and interactions across:
- entry tier: STRONG_CORE / STRONG_BROAD / WEAK_CORE / WEAK_BROAD
- current candidate rank / ret20 rank
- industry_rs20
- stock_vs_ind20
- vol20
- ret60
- vol5_20
- ret20
- relevant price/volume/trend/relative-strength features that can be computed PIT-safely
- industry and market-relative context where already available

Required interaction analysis:
`Outcome bucket × Entry tier × Rank bucket × Feature bucket × Year`

Also evaluate:
- Top1 / Top2 / Top3 / Top5 daily candidate quality
- each entry tier standalone and combinations of tiers
- whether any current lane is clearly negative or dilutive
- whether any feature direction in the current D31 reconstruction appears counterintuitive or incorrectly inherited; do not silently flip a sign—show evidence and compare both directions only as research candidates

Goal: identify robust filters/rankers that remove low-quality entries while preserving large winners.

### Workstream C — Early loser detection / failure exits
For trades that eventually lose, examine the path after entry at D1/D2/D3/D5/D10 and compare with eventual +20% and +50% winners.

Candidate diagnostics should include, where PIT-safe and source-supported:
- cumulative return
- drawdown from entry
- drawdown velocity / acceleration
- distance from post-entry peak
- relative strength deterioration
- volume expansion/decay
- trend/MA break behavior
- gap/disorder behavior
- inability to make new highs
- proof/MFE progression

Search for early failure states that separate losers from future big winners.

Any proposed early-exit rule must report:
- how many losing trades exit earlier
- average loser improvement
- winners prematurely exited
- +20/+50 capture retention
- mean/median return
- win rate
- PF
- yearly impact
- parameter-neighborhood robustness

Avoid rules that improve PF only by cutting away future large winners.

## Weak-year decomposition
Before tuning conclusions, explicitly separate yearly results.

At minimum analyze 2018 and 2022 versus stronger years, but do NOT assume the year label itself is causal.

For each weak year report whether underperformance comes mainly from:
- worse Select quality
- worse Entry conversion/quality
- lower MFE opportunity set
- higher loser frequency
- deeper/faster failure paths
- worse exit giveback
- particular tier/industry/rank concentration
- broad market/regime context

The goal is to preserve alpha in good years and identify whether weak-year losses appear plausibly addressable later by TW-G/Crash/regime overlays. Do not apply such overlays in this Job.

## Structured tuning stage
After A/B/C diagnostics, tune only evidence-supported dimensions.

Evaluate a Pareto frontier rather than one scalar optimum. Every serious candidate should include:
- executable trade count
- trades/year distribution
- mean net return/trade
- median net return/trade
- win rate
- Profit Factor
- average winner / average loser / payoff ratio
- +10/+20/+30/+50 realized-return shares
- retention of baseline >=+20 and >=+50 opportunities when meaningfully traceable
- yearly expectancy 2018-2025
- positive-year count
- worst-year expectancy
- concentration / top-winner dependence
- leave-one-year-out or equivalent year-exclusion sensitivity

Preferred direction:
- lower low-quality trade density
- higher win rate
- materially higher mean return/trade and PF
- preserve most high-upside capture

Do NOT impose an arbitrary win-rate target such as 60% if evidence does not support it.

## Bounded autonomous research stage
Only after structured A/B/C tuning is completed, Codex may autonomously propose and test additional Job 1 ideas.

Allowed autonomous idea classes:
- new PIT-safe ranking features
- new interactions among existing PIT-safe features
- alternate candidate cap/rank selection
- robust tier gating
- confirmation logic at Entry
- adaptive but PIT-safe Profit/Exit logic based on price/volume/trend/failure state
- alternative outcome-safe reconstructions inspired by Run One evidence but not copied from outcome-selected accepted paths

Not allowed:
- Job 2 position sizing/add/reduce logic
- Crash/TW-G regime gating
- 2026 exposure
- year-specific rules
- unlimited brute-force exact-point search

Use progressive funnel:
Stage A cheap screen -> Stage B yearly/interactions/stability -> Stage C leave-one-year-out / parameter-neighborhood / robustness.

Keep at most 3 serious finalists per lane after pruning dominated candidates.

## Final deliverables
Create a decision-grade Job 1 tune package in canonical RESULTS/MODEL/DATA derived locations, not Download.

At minimum deliver:
1. baseline vs tuned Monster50 summary table
2. yearly 2018-2025 table
3. Entry-tier performance table
4. Top1/2/3/5 rank-quality table
5. MFE/MAE/upside-capture/peak-giveback table
6. winner-vs-loser feature/interactions summary
7. early-exit candidate comparison
8. weak-year decomposition for 2018/2022 and comparison to strong years
9. autonomous research candidates and why they passed/failed
10. final Pareto table with baseline + up to 3 meaningful finalists
11. recommendation: which Monster50 candidate(s) to retain for continued Job 1 research/freeze consideration
12. Rapid20 shown separately, not merged, using existing comparable evidence

Preserve:
- `trigger_signal_ledger_2017_2025.csv`
- `active_suppressed_trade_ledger_2017_2025.csv`
- old independent trade ledger as diagnostic historical evidence

If a new tuned executable ledger is produced, give it a new explicit versioned path and never overwrite the baseline silently.

### Success standard
Do not stop merely because a candidate beats baseline on one aggregate metric.

A candidate is meaningful only if the evidence shows a robust tradeoff across return/trade, win rate, PF, high-upside retention, yearly stability and density.

End with exactly one state:
- `JOB_1_TUNING_READY_FOR_USER_DECISION`
- `JOB_1_TUNING_BLOCKED`

Do not authorize or start Job 2.

## Completion

Final state: `JOB_1_TUNING_READY_FOR_USER_DECISION`.

The completed package is `RESULTS/JOB_1_TUNING_CONCLUSION_PACKAGE_20260910.md`. It retains `RET60_Q20` and `RET60_Q40` as non-frozen selection finalists and retains `EARLY_D5_MFE5_DD10` only as a defensive exit comparison. Job 2 is not authorized.
