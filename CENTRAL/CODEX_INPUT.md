status: COMPLETED
watcher_execution: MANUAL
task_id: JOB1-COMPLETE-WITH-DEPENDENCY-CLOSURE-20260910-07
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input

## Mission
Finish Job 1. Do not stop merely because a required Monster50 dependency is unresolved. Resolve the missing Job 1 dependencies within existing project/PIT/holdout constraints, then produce the final Job 1 performance package for both independent lanes:

- Monster50 = primary/core lane
- Rapid20 = independent secondary lane / challenger

Neither lane substitutes for the other. Do not merge/combine them in Job 1.

## Global constraints
- 2017-2025 only for Job 1 research/evaluation.
- 2026 remains sealed and untouched.
- No accepted-trade replay as fresh source generation.
- No present-day/static industry backfill.
- No year-specific exceptions.
- No hidden outcome-derived thresholds.
- No Job 2 portfolio/G/Crash/Recovery/Allocation/Sizing/NAV work.
- Preserve the completed dated-industry coverage: 3,766,335 protected rows, missing=0, unmapped_codes=[].
- DATA/Download ingress gate remains mandatory and Download must be empty before substantive work and before push.

## Part A — close the remaining Monster50 required dependencies
Current formal blockers are recorded in `MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json`:
1. `raw_market_and_benchmark`
2. `corporate_action_price_convention`
3. `fresh_select_entry_generator`

Do not simply re-report these as blockers. Investigate and resolve them from repository/Run One evidence where legally possible.

### A1. Raw market + 0050 provenance
- Identify the authoritative local/raw market and 0050 sources used for 2017-2025 source generation.
- Verify source fields/date coverage/decision-time availability and document provenance/hash/version sufficiently for PIT certification.
- If multiple candidate sources exist, reconcile them and choose one canonical convention; do not silently mix conventions.
- Add validation for missing dates/codes, duplicate rows, impossible OHLC, and benchmark coverage.

### A2. Corporate-action price convention
- Determine the actual historical price convention in the canonical raw source (adjusted/unadjusted and what adjustments are embedded).
- Reconcile with Run One Monster50 return/volatility assumptions and current source-generation formulas.
- Define one explicit Job 1 convention for feature generation, entry/exit prices, return calculations, and corporate actions.
- Verify that splits/dividends/capital reductions do not create untracked false returns around known action dates where validation data exists.
- Record the convention canonically and test it.

### A3. Fresh Monster50 Select/Entry generator
- Recover the formula/feature lineage from current formal specs plus Run One evidence.
- Build or finish a fresh source-generated decision-time candidate stream from raw market + dated industry features.
- Do not use D23/D30 accepted/outcome-selected pools as source generation.
- D31 diagnostic rows may be used only to understand formula lineage, not as the generated candidate set.
- Formula/threshold ownership must be transparent and outcome-safe.
- If there are genuinely unresolved threshold choices, use only already-authorized Job 1 research logic and proper in-period validation structure; do not optimize directly on final 2017-2025 aggregate outcome.

### Dependency interaction audit
These three items are coupled. Before freezing them, verify cross-consistency:
`price convention -> market features -> industry-relative features -> Select -> Entry -> trade returns`

Fail closed on any incompatible source/price/feature convention rather than mixing datasets.

## Part B — finish each Job 1 lane independently

### Monster50 primary lane
Execute the full fresh pipeline:
`Universe -> Select -> Entry -> Profit -> Exit -> Independent Trade Ledger`

Use current/approved downstream Profit/Exit contracts where valid. Resolve only what Job 1 requires; do not import Job 2 overlays.

### Rapid20 secondary lane
Preserve Rapid20 as a separate source/candidate lane. Complete its Job 1 source/PIT status and performance validation as far as the current contracts permit.
- Do not demote it merely because Monster50 is primary.
- Do not use it to substitute for Monster50.
- If its current best result remains `PIT_PROXY_RESEARCH_ONLY`, clearly show that status and the exact dependency preventing formal freeze.
- If the missing source/PIT dependency can be closed under current evidence without violating constraints, close it and rerun the lane formally.

## Part C — required performance tables
For EACH lane, provide overall and yearly 2017-2025 metrics where formally runnable:
- trade count
- unique code count
- candidate/select count before entry where measurable
- entry conversion rate
- mean net return per trade
- median net return per trade
- win rate
- Profit Factor
- average winner
- average loser
- payoff ratio
- return dispersion and P10/P25/P75/P90
- average/median holding days
- yearly positive-expectancy count

### High-upside capture
For each lane, report entered trades and unique entered codes achieving:
- >= +10%
- >= +20%
- >= +30%
- >= +50%

Where an existing frozen opportunity-label contract permits retrospective recall evaluation, also report:
- eligible high-upside opportunities
- selected
- entered
- missed at Select
- missed at Entry
- capture/recall rate

Do not invent a new winner label just to improve the report.

### Density / concentration / robustness
For each formally runnable lane report:
- trades per year and monthly distribution
- zero-trade months by year
- top 5/top 10 codes share of positive P&L
- top 5/top 10 trades share of positive P&L
- industry concentration
- best/worst year by expectancy
- leave-one-year-out expectancy/PF or equivalent sensitivity
- expectancy/PF after removing top 5 winning trades
- expectancy/PF after removing top 10 winning trades

This must answer whether the lane finds enough potential stocks broadly or is driven by a few outliers.

## Part D — final Job 1 decision package
End Job 1 with one concise comparison table:

| Lane | Formal status | Mean/trade | Median | Win rate | PF | Trades | Positive years | +20% trades | +50% trades | Density | Outlier dependence | PIT/source status | Recommendation |

Then state separately:
- Monster50 recommended freeze candidate/status
- Rapid20 recommended freeze/research candidate/status
- whether each lane has sufficient candidate density
- whether each lane captures enough high-upside stocks
- exact unresolved risks, if any

A lane may remain research-only if evidence cannot legally certify it, but that must not prevent completion of the other lane. Do not claim a formal performance number from an uncertified source path without labeling it research-only.

## Job completion semantics
The goal of this dispatch is to COMPLETE Job 1, not to stop at the first repairable dependency.

Allowed final state:
`JOB_1_READY_FOR_USER_DECISION`

Use `JOB_1_BLOCKED` only if a blocker is genuinely external/non-reconstructable under current repo + Run One evidence, after documenting exactly what was attempted and why it cannot be closed without new user-provided/external data.

Do not enter Job 2 or TW-G closure.

## do job workflow
Keep the new `do job` preflight architecture from the previous task. Verify it remains functional, but do not let workflow-tool refinement distract from completing Job 1. Watcher remains optional.

## Required repo updates
- canonical ledgers/reports under existing Job 1/model result conventions
- dependency manifest updated only when evidence actually closes a dependency
- `CENTRAL/CURRENT_STATUS.md` updated to true Job 1 state
- `CENTRAL/CODEX_JOB_STATE.md` updated to final state
- relevant tests pass
- `DATA/Download/` empty
- 2026 untouched
