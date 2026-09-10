status: READY
watcher_execution: MANUAL
task_id: JOB1-DENSITY-AUDIT-AND-TUNE-20260910-08
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input

## Mission
Keep both Job 1 lanes. Do not discard Monster50 or Rapid20. The user decision is to retain them, but Job 1 still requires tuning before approval because the current independent-trade density (~9.3k-9.6k trades over 2018-2025, roughly >1,000/year) appears materially above the user's intended operating frequency.

First determine WHY the count is so high, then tune signal/select density without importing Job 2 portfolio logic.

## Part A — trade-count semantics audit FIRST
Before tuning anything, reconcile these concepts explicitly for Monster50 and Rapid20:
- raw daily eligible rows
- Select candidates
- Entry-qualified candidates
- independent hypothetical trades
- unique codes
- repeated signals for the same code while a prior hypothetical trade is still open
- same-day candidate cap
- overlapping trade horizons for the same code
- whether a new signal is counted even though a real portfolio would already own that code

Recover the user's/Run One intended signal-frequency or candidate-density contract from repository + Run One evidence if it exists. Do NOT invent a new historical rule if no authority exists. Report the exact source and whether the current Run Two implementation deviated.

Quantify, by year 2018-2025 and overall:
1. independent ledger trades
2. unique (signal_date, code)
3. unique codes
4. same-code overlapping trades
5. repeated signals within 5/10/20/40 business days
6. average and p50/p90 candidates per active day
7. days with 0/1/2/3/4/5+ candidates
8. how much of ~1,000+/year is caused by repeated/overlapping signals versus genuinely distinct opportunities

Do NOT reinterpret Job 1 independent trades as actual portfolio turnover. Job 1 remains pre-portfolio. But determine whether the signal generator itself is too permissive.

## Part B — final performance audit from existing ledgers
Do not rerun the baseline model merely to reconstruct metrics already present. Compute missing decision metrics from current canonical ledgers for BOTH independent lanes:
- mean / median / win rate / PF
- yearly table
- +10/+20/+30/+50 entered-trade counts and shares
- top 5/top 10 winning trades share of positive P&L
- expectancy and PF after removing top 5 and top 10 winning trades
- top 5/top 10 codes share of positive P&L
- leave-one-year-out expectancy/PF
- monthly density / zero-trade months
- concentration by industry where available

Use one common reporting convention across Monster50 and Rapid20.

## Part C — Job 1 density tuning
User direction: RETAIN BOTH LANES, TUNE THEM. The immediate tuning objective is not simply maximize trade count. Reduce low-quality/redundant signal density while preserving or improving upside capture and expectancy.

Monster50 remains primary/core. Rapid20 remains an independent secondary lane. Do not merge them.

### Tuning principles
- 2018-2025 only; 2026 sealed.
- No year-specific rules.
- No accepted-trade replay as signal source.
- No Job 2 G/Crash/Recovery/Allocation/Sizing/NAV logic.
- Do not tune only to aggregate mean return.
- Prefer transparent, low-dimensional changes to Select/Entry quality and signal de-duplication.
- Recover and honor any authoritative Run One/user frequency constraint if present.
- If no authoritative numeric frequency target exists, do NOT fabricate one. Instead produce a Pareto frontier of density vs expectancy/upside capture.

At minimum test interaction between:
1. candidate quality threshold / rank strictness
2. max candidates per day (including current 5 and lower neighboring values)
3. same-code cooldown / overlapping-signal suppression
4. Entry strictness or proof requirement already permitted by lane lineage

Do not analyze these independently only; include interaction analysis because they jointly determine density and winner capture.

### Optimize for Pareto quality
For each meaningful candidate report:
- trades/year
- active months
- mean / median
- win rate / PF
- avg winner / avg loser
- +20% / +50% share and count
- absolute number of high-upside trades retained vs baseline
- top-10-winner dependence
- yearly positive expectancy count
- worst year
- repeated/overlap signal reduction

A lower-frequency candidate is useful only if it removes mostly redundant/low-quality trades rather than destroying large-winner capture.

## Part D — final output
Produce ONE concise Job 1 decision package with:

### 1. Why baseline had ~1,000+ trades/year
State whether this is:
- independent-ledger accounting artifact,
- permissive Select/Entry,
- repeated same-code signals,
- or a mixture,
with quantified shares.

### 2. Baseline performance table
Monster50 and Rapid20, common metrics.

### 3. Density-vs-quality Pareto table
For each lane show baseline plus up to 3 genuinely meaningful tuned candidates. Do not flood with parameter sweeps.

### 4. Recommendation
The lanes are retained by user direction. Recommend the best tuned candidate for Monster50 and separately for Rapid20, but do not formal-freeze without user approval.

End state:
`JOB_1_TUNED_CANDIDATES_READY_FOR_USER_DECISION`

Do not enter Job 2.

## Repo / workflow requirements
- Use current `do job` preflight workflow.
- DATA/Download must be empty before substantive work and push.
- Store audit/tune outputs canonically under Job 1 result/model paths.
- Update CURRENT_STATUS and CODEX_JOB_STATE to reflect the tune gate, not Job 2 readiness.
- Relevant tests pass.
