status: READY
watcher_execution: MANUAL
task_id: JOB1-CORE-TRADE-VALIDATION-20260910-05
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input

## Job 1 — complete core trade validation before any Job 2 transition

### Context
The dated market/industry prerequisite is now closed:
- protected 2017-2025 presence rows: 3,766,335
- missing_historical_tradable_security_date_industry = 0
- unmapped_codes = []
- 2,276 dated intervals

This does NOT by itself prove the Job 1 core trade model has sufficient expectancy or candidate density. Job 1 must satisfy the ROADMAP contract:

`Universe -> Select -> Entry -> Profit -> Exit -> Independent Trade Ledger`

No portfolio compounding, allocation, G/Market Safety, Crash, Recovery, NAV optimization, Job 2 work, or 2026 outcomes.

### Hard preflight
1. `git pull --ff-only origin main` and inspect pulled paths.
2. Run the repository Download ingress gate first. If `DATA/Download/` contains files, canonicalize/repair references/delete them and require Download empty before substantive work.
3. Verify the current canonical dated-industry inputs are the completed Job 1 versions and coverage remains zero-missing.
4. Verify 2026 remains sealed.
5. If an authoritative Job 1 trade pipeline already exists, reuse it. Do not create a parallel competing implementation unnecessarily.

### Objective
Run the complete Monster50 primary/core Job 1 pipeline on 2017-2025 only and produce a fresh independent trade ledger plus a decision-grade Job 1 KPI package that answers:

1. What is net expectancy per independent trade?
2. Is trade/candidate density sufficient each year?
3. Does the model actually capture enough high-upside stocks rather than relying on a few outliers?
4. Is performance stable across years and not concentrated in a few codes/years/industries?
5. Are downside and execution characteristics acceptable for freezing a Job 1 core candidate?

Rapid20 is a secondary challenger only. Do not let Rapid20 substitute for the required Monster50 primary result.

### Required outputs — Monster50
Produce/rebuild the independent trade ledger with enough fields to audit at minimum:
- code
- signal/select date
- entry date and entry price
- exit date and exit price
- holding days
- gross return
- net return after the current Job 1 transaction-cost convention
- exit reason
- relevant select/entry candidate identifiers or rank/score fields needed for traceability
- industry at signal/entry date where applicable

Then report overall and by calendar year 2017-2025:
- trade count
- unique code count
- candidate/select count before entry, where pipeline semantics make this measurable
- entry conversion rate = entered trades / selectable candidates
- mean net return per trade
- median net return per trade
- win rate
- Profit Factor
- average winner
- average loser
- payoff ratio
- return standard deviation or another explicit dispersion measure
- P10 / P25 / P75 / P90 trade-return quantiles
- average and median holding days

### High-upside / potential-stock capture audit
Do NOT answer candidate sufficiency from trade count alone.

Using outcome labels only for retrospective Job 1 evaluation, not for signal construction or parameter fitting, report:
- count and share of entered trades achieving >= +10%, >= +20%, >= +30%, >= +50% net return
- count/share of unique entered codes achieving those thresholds
- if the existing Job 1 label contract defines Monster50/large-winner opportunity labels, compute opportunity recall/capture rate against that frozen label contract; do not invent a new optimized label
- if formal opportunity recall cannot be computed from current frozen labels, state exactly why and report only the observable entered-trade upside distribution

Also report missed-opportunity diagnostics if available from the frozen label contract:
- eligible high-upside opportunities
- selected
- entered
- missed at Select
- missed at Entry

### Density / concentration audit
Report:
- trades per year and per month distribution
- months with zero trades, by year
- top 5 and top 10 codes' share of total positive P&L
- top 5 and top 10 trades' share of total positive P&L
- industry concentration of trades and positive P&L
- best and worst calendar years by per-trade expectancy
- leave-one-year-out overall expectancy/PF table, or equivalent year-exclusion sensitivity
- result with top 5 winning trades removed
- result with top 10 winning trades removed

The purpose is to distinguish a broadly useful stock-selection edge from a result driven by a few monster outliers.

### Comparison / incumbent requirement
If a current Monster50 incumbent/champion ledger is reproducible under the same 2017-2025 data and cost convention, include it as the mandatory comparison. Do not silently compare against stale Run One accepted trades or different cost/data conventions.

For each comparable candidate report at minimum:
- mean/median net return per trade
- win rate
- Profit Factor
- trade count
- yearly positive-expectancy count
- high-upside threshold counts
- concentration sensitivity

If no fair incumbent comparison is reproducible, say so explicitly rather than manufacturing comparability.

### PIT / anti-overfit rules
- 2017-2025 only.
- 2026 remains sealed.
- No current/static industry backfill.
- No accepted-trade replay as source generation.
- No parameter tuning to improve this report unless the current Job 1 contract explicitly calls for an already-authorized unresolved research comparison.
- Do not add year-specific exceptions.
- Outcome thresholds in the high-upside audit are evaluation diagnostics only, never signal inputs.

### Job 1 decision gate
Do NOT mark Job 1 complete merely because code/tests run.

End with one of:

`JOB_1_CORE_TRADE_VALIDATION_READY_FOR_USER_DECISION`

or

`JOB_1_CORE_TRADE_VALIDATION_BLOCKED`

The final package must state:
- Recommended Final, if evidence supports one
- up to 3 genuinely meaningful candidates only if real alternatives exist
- KPI comparison
- whether candidate density is sufficient
- whether high-upside capture is sufficient
- concentration/outlier dependence assessment
- robustness/PIT/source status
- exact unresolved blocker, if any

Do not enter Job 2 or TW-G closure without explicit user approval.

### Required repo artifacts
Use existing Job 1 output conventions where possible. Ensure the final decision package and independent trade ledger are stored under the appropriate canonical Job 1/model paths, not `DATA/Download/`.
Update `CENTRAL/CURRENT_STATUS.md` so it no longer treats industry coverage closure alone as final Job 1 completion if core-trade validation is still pending.

Before checkpoint/push:
- relevant tests pass
- `DATA/Download/` empty
- 2026 untouched
- no formal artifact references transient Download paths
