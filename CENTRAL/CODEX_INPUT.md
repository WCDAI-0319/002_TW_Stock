status: COMPLETED
watcher_execution: MANUAL
task_id: JOB1-RUN1-FORENSIC-PERFORMANCE-COMPARISON-20260910-10
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input

## Job 1 — Run One forensic performance comparison before further tuning

### Purpose
Pause additional Job 1 tuning. Read the Run One evidence root at:

`C:\Users\User\Desktop\OPEN_AI\飆股`

Run One is STRICTLY READ ONLY.

The user remembers that prior Run One Monster50-style research produced materially higher per-trade returns than the current Run Two baseline/finalists. Verify this from evidence rather than memory and explain the exact semantic/data/model differences.

### CRITICAL Run One authority order
Run One development was messy. DO NOT sweep from the oldest artifacts forward and DO NOT treat early Dxx outputs as co-equal authority.

Search in this exact order:

1. **Final / current / freeze / conclusion authority first**
   - final conclusion packages
   - current status / final model summaries
   - freeze/final candidate tables
   - final comparison reports
   - final handoff/brief files that explicitly identify the accepted/latest Monster50 state
   - latest dated outputs that state they supersede prior versions

2. **Then resolve the exact evidence behind those final artifacts**
   - referenced trade ledgers
   - referenced metrics/result CSV/JSON
   - referenced scripts/notebooks used to produce the final numbers
   - exact model/version/rule IDs named by the final authority

3. **Only then trace backward for lineage or missing semantics**
   - D69/D72 -> D50/D47 -> D36/D31/D32 -> earlier D21b-D30 as needed
   - early artifacts are historical evidence only unless a later final authority explicitly adopts them

4. **Fallback broad search only if final authority is incomplete**
   - if a needed field cannot be resolved from final/latest artifacts, search older HISTORY/legacy folders for that specific missing field
   - never let an older, higher-looking performance number silently replace a later accepted/final result

For every Run One artifact, assign one authority tag:
- `FINAL_AUTHORITY`
- `FINAL_REFERENCED_EVIDENCE`
- `SUPERSEDED_LINEAGE`
- `DIAGNOSTIC_ONLY`
- `UNKNOWN_AUTHORITY`

If two artifacts conflict, prefer the later/final artifact ONLY when it explicitly supersedes or is referenced by the final authority. Otherwise report the conflict and do not choose based on better performance.

Before quoting any Run One performance number, Codex must state:
- its authority tag
- whether it is final or superseded
- what exact ledger/metric semantics produced it

### Current Run Two authoritative comparison baseline
One-active-position-per-code semantics are authoritative for executable trade density.

Current Monster50 research proxy:
- trigger signals: 9,410
- executable non-overlapping trades: 3,073
- suppressed active-position triggers: 6,282
- baseline mean realized return/trade: ~+1.51%
- median: ~-2.08%
- win rate: ~41.72%
- PF: ~1.27
- positive years: 6/8

Current tuning finalists:
- `RET60_Q20`: 2,585 trades; mean ~+1.97%; win ~42.71%; PF ~1.36; 7/8 positive years; retains ~81.67% of baseline >=+20 opportunities and ~75% of >=+50 opportunities.
- `RET60_Q40`: 2,046 trades; mean ~+2.50%; win ~43.60%; PF ~1.46; 6/8 positive years; retains only ~59.29% of >=+20 and ~53.13% of >=+50 opportunities.

Current conclusion package:
`RESULTS/JOB_1_TUNING_CONCLUSION_PACKAGE_20260910.md`

Current analysis context is in:
`CENTRAL/DISCUSSION_BRIEF.md`

### Main question
Find the best available Run One evidence answering:

> What was the actual per-trade performance of the comparable Monster50 / D31-D36 / D47 / D50 / later Monster50 candidates in Run One, and why does it differ from Run Two's ~1.5-2.5% mean realized return/trade?

Do not assume the metrics are directly comparable. Reconstruct the reporting semantics first.

## Required forensic sweep
After the authority-first pass above, search Run One as needed, including HISTORY/legacy reports, model result tables, accepted/rejected candidate tables, trade ledgers, notebooks/scripts, archived discussions, D21b-D36, D47/D50, D69/D72 and any final Monster50 comparison packages.

Prioritize artifacts containing terms/fields such as:
- Monster50
- D31 / D32 / D36 / D47 / D50
- average return / mean return / trade return / Profit_Sum / PF / win rate
- MFE / MAE / first50 / first20 / hit rate
- accepted trades / candidate trades / all trades
- entry / exit / holding days
- yearly performance
- 0050 comparison

### For every relevant Run One result found, capture
- exact artifact path
- authority tag
- model/version/candidate name
- date/range evaluated
- number of trades
- whether rows are signals, candidate entries, accepted entries, executable non-overlapping positions, or portfolio transactions
- mean return/trade
- median if available
- win rate
- PF if available
- average winner / loser if available
- holding period / exit rule
- whether result uses realized exit return, MFE, forward-high label, first-hit outcome, terminal return, NAV contribution, or another definition
- whether same-code overlapping entries were permitted
- whether position sizing/compounding/G/Crash affected the number
- whether the result was full-universe or only accepted/winner-filtered
- PIT/leakage status where known

## Required semantic discrepancy analysis
Explicitly test these hypotheses; do not merely list them:

1. **MFE vs realized return**
   - Was the remembered high Run One return actually MFE / future-high / first50 potential rather than realized exit return?

2. **Accepted-path / winner-only selection**
   - Were Run One tables conditioned on accepted candidates, successful cases, labels, or hindsight-selected pools?

3. **Trade overlap semantics**
   - Did Run One suppress same-code active positions, permit overlapping hypothetical entries, or count only first entries?

4. **Different Select/Entry universe**
   - Did Run One use D23/D30 outcome-selected pools, different thresholds, industry definitions, or candidate caps that greatly reduced trade count but concentrated winners?

5. **Exit semantics**
   - Compare the exact Run One profit/exit path against current Run Two D44/D42 replay. Determine whether Run One held winners substantially longer, exited losers differently, or used a +50/first-hit style diagnostic.

6. **Price convention**
   - Check adjusted vs unadjusted price handling, dividends, splits, corporate actions, next-open vs close execution.

7. **Portfolio/NAV metric confusion**
   - Determine whether a high Run One number was annual portfolio return / Profit_Sum rather than average trade return.

8. **Period / cohort differences**
   - Identify whether Run One metric covers only favorable years, only Monster50 hits, a narrower period, or a specific tier.

## Fair comparison requirement
Construct at least one apples-to-apples bridge table:

| Metric/semantic | Run One comparable candidate | Run Two Baseline | RET60_Q20 | RET60_Q40 | Comparable? Why/why not |

If the original Run One ledger can be safely re-evaluated under one-active-position-per-code semantics WITHOUT modifying Run One and WITHOUT using 2026, create a derived read-only comparison in Run Two only. Do not mutate or overwrite Run One.

If exact re-evaluation is impossible, say precisely which source fields/artifacts are missing.

## What to bring back into Job 1
The purpose is not historical documentation only. Extract actionable Run One ideas that may legitimately improve current Job 1, separating them into:

- `SAFE_TO_RETEST`: PIT-safe concepts/rules/features that can be recreated in Run Two without outcome leakage.
- `DIAGNOSTIC_ONLY`: useful explanation but outcome-selected / post-hoc / not deployable.
- `REJECT`: invalid, contaminated, or semantically misleading.

For every `SAFE_TO_RETEST` item state:
- Run One source path
- exact idea/rule
- why it might explain higher return/trade
- required Run Two inputs
- whether it targets Select, Entry, Profit, or Exit
- what metric should improve if the hypothesis is true

Do NOT actually launch another broad tuning search in this task. This task is forensic evidence recovery and comparison first.

## Weak-year handling boundary
2018/2022 may be compared diagnostically, but do not apply Crash/TW-G/regime filters here. The user intends weak market years to be handled later by Job 2 / Crash if decision-time evidence supports it. Job 1 should first preserve alpha in good years.

## Hard boundaries
- Run One root is READ ONLY.
- Do not use 2026 outcomes.
- Do not start Job 2.
- Do not add/reduce positions from repeated triggers; those signals remain preserved for Job 2.
- Do not silently promote any historical Run One outcome-selected rule into the current model.
- Do not overwrite current Run Two baseline/finalists.

## Deliverables
Create:
1. `RESULTS/JOB_1_RUN1_FORENSIC_PERFORMANCE_COMPARISON_20260910.md`
2. a canonical machine-readable comparison table under `DATA/derived/monster50_job1/` if useful
3. update `CENTRAL/CURRENT_STATUS.md` with the forensic conclusion only; do not change Job 1 finalist status unless evidence proves an implementation defect.

The report must end with:
- the best verified Run One per-trade number(s)
- whether they are actually apples-to-apples with Run Two
- the top reasons for the difference
- up to 5 `SAFE_TO_RETEST` ideas ranked by expected value
- a recommendation for the next Job 1 experiment, but do not execute it.

End state exactly one of:
- `JOB_1_RUN1_FORENSIC_READY_FOR_USER_DECISION`
- `JOB_1_RUN1_FORENSIC_BLOCKED`

Do not start Job 2.

## Completion

Final state: `JOB_1_RUN1_FORENSIC_READY_FOR_USER_DECISION`.

The completed report is `RESULTS/JOB_1_RUN1_FORENSIC_PERFORMANCE_COMPARISON_20260910.md`. It verifies Run One D47/D50 performance semantics and identifies PIT-safe concepts for later separately authorized testing. No tuning experiment or Job 2 work was executed.
