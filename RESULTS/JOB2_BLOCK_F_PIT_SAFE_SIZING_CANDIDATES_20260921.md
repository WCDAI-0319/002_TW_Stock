# Job2 Block F — PIT-safe sizing candidates

Status: `COMPLETE__UNCAPPED_EQUAL_M_BASELINE_SELECTED__NOT_LIFECYCLE_FREEZE`

Basis: `YEARLY_RESET_DAILY_COHORT_SIZING_PROXY__NOT_PORTFOLIO_NAV`

## Fixed upstream definition

This test begins with Block E's `EQUAL_SCORE_BASELINE`: all eligible frozen
Job1 identities have equal M score within their signal-date cohort and are
bounded by the unchanged `LIGHT_SWITCH_015` G cap under `COMPOSITION_027`.
Crash and Recovery have no promoted Allocation modifier.  No Select, Entry,
Profit, Exit, G, source/PIT state, or 2026 outcome changed.

## Candidate rule

Each candidate uses only signal-time values:

`sized_allocation = min(equal_M_allocation, current_G_cap * max_position_share)`

The 1.00 incumbent is uncapped. The 5%, 2.5%, 1%, 0.5%, and 0.25% candidates
can only reduce a position; none reallocates the reduction, adds/pyramids, or
uses realized outcome information to choose its size. That keeps the rule
PIT-safe but deliberately leaves cash, overlap, fills, rebalancing, and daily
NAV to Block G.

## Result

`UNCAPPED_EQUAL_M_BASELINE` remains the selected Sizing Candidate. Its mean
YEARLY_RESET year-end value is NT$1,020,030.80, mean yearly return 2.0031%,
worst yearly return -3.2171%, and proxy MDD -3.8564%.

All five concentration caps improve the proxy's worst-year/MDD observations by
reducing exposure, but each sacrifices more than NT$2,000 in mean year-end
value. The strongest risk reduction (0.25%) lowers the mean year-end value to
NT$1,014,322.88 and utilization to 53.63%. No cap reaches the required
NT$1,000 mean year-end improvement while also retaining downside. Thus no
candidate displaces the uncapped baseline, and no sizing parameter is silently
promoted.

## Evidence and next boundary

`DATA/derived/job2_block_f/sizing_candidates_20260921_v1/` contains six
candidate controls, full YEARLY_RESET rows, metrics, selected signal ledger,
and the result manifest. The evaluator is
`CODE/research/optimize_job2_block_f_sizing.py`; its focused test asserts that
the cap can only reduce allocation.

Block G can now build the first executable, daily marked-to-market Portfolio /
Execution Candidate from fixed equal M and uncapped equal sizing. Only Block G
may claim true cash, overlap, fills, NAV, or true YEARLY_RESET profit_sum.
