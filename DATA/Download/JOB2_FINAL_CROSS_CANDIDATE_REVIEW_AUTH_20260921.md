status: USER_AUTHORIZED_DECISION
task_id: JOB2-ROADMAP-CONTINUATION-TRUST-DOCTRINE-RECONCILE-THROUGH-G-20260919
scope: SAME_RUNNING_ROADMAP_JOB
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

# Job2 final cross-candidate review authority

Do NOT Freeze Job2 yet. Resume the SAME RUNNING ROADMAP_JOB from the current lifecycle PENDING gate. This is final decision evidence inside Job2, not a new task and not Job3.

## Purpose
Before lifecycle Freeze, compare the already-defined PIT-safe liquidity candidates under the already-authorized FIRST_TRADABLE_OPEN_FORCED_EXIT semantic. Do not start a free-form optimization or invent new thresholds.

## Required candidates
Evaluate on the same true stateful portfolio engine:
1. NO_FILTER + FIRST_TRADABLE_OPEN_FORCED_EXIT
2. OBSERVABLE_5D + FIRST_TRADABLE_OPEN_FORCED_EXIT
3. OBSERVABLE_10D + FIRST_TRADABLE_OPEN_FORCED_EXIT
4. OBSERVABLE_20D + FIRST_TRADABLE_OPEN_FORCED_EXIT

Use identical frozen upstream model components and execution semantics except for the named liquidity eligibility filter.

## Required cross-candidate matrix
For every candidate report, at minimum:
- 2017-2025 yearly-reset year-end value and return, each year starting NT$1,000,000
- mean year-end value / annual-profit sum
- daily MTM MDD, both aggregate/worst-year and yearly where available
- utilization and idle cash
- turnover
- material cap shortfalls
- locked-exposure event count, value, duration, and maximum
- forced-exit count and timing
- gap-price-adjusted funded exits
- number of identities/signals excluded by the liquidity filter
- excluded winners versus losers and the opportunity cost / avoided loss attributable to those exclusions
- incremental return and risk versus NO_FILTER
- explicit 2025 comparison across all four candidates

## Decision analysis
Explain what the 5D/10D/20D filter is buying relative to NO_FILTER:
- execution robustness,
- lower locked exposure,
- lower gap/execution reconciliation burden,
- risk/MDD change,
- and performance change.

Specifically audit the previously reported 32,975 exclusions under OBSERVABLE_20D. Distinguish unique identities, identity-date observations, signals/trades, and funded trades so the count cannot be misinterpreted.

Do not select 20D merely because it has the highest in-sample wealth. Prefer the simplest candidate when execution robustness is materially equivalent. A stricter filter must justify its additional universe restriction through execution/risk robustness rather than trivial performance noise.

## Guardrails
- COMPOSITION_027 remains locked.
- Job1 Select / Entry / Profit / Exit remain frozen.
- LIGHT_SWITCH_015 remains the current Stage-2 candidate; do not reopen it merely because one liquidity candidate has a different 2025 return.
- No new liquidity thresholds or performance-fitted filters.
- No 2026 strategy outcomes.
- No new agent/subagent/worker.
- Do not create a new task or Job.
- Do not perform Run One vs Run Two deep attribution here; reserve that for Job3 unless a direct reconciliation defect is discovered that invalidates Job2 evidence.

## Terminal behavior
After the matrix and recommendation are durable on main, return to the same Job2 lifecycle Freeze user gate. Do not Freeze automatically. Stop only for that user decision or a genuine all-paths-exhausted blocker.
