# Job2 Block F — PIT-safe sizing candidate research brief

Status: `AUTHORIZED_RESEARCH_IN_PROGRESS`

## Problem and boundary

Block E fixed `EQUAL_SCORE_BASELINE`: M is equal for every eligible frozen
identity and shares each signal day's valid G cap. Sizing may now determine
whether an additional, non-predictive per-position concentration ceiling should
reduce that allocation. It may not re-rank a candidate, expand the G cap,
invent an add/pyramid rule, or use outcome columns to determine a position's
size.

The candidate sizing rule is therefore:

`sized_allocation = min(equal_M_allocation, current_G_cap * max_position_share)`

The rule reads only the signal-day G cap and fixed equal-M allocation. A cap of
`1.00` is the uncapped incumbent; 5%, 2.5%, 1%, 0.5%, and 0.25% are bounded
concentration-reduction candidates. No position is increased, and no existing
position is resized in this research block. True cash, overlap, rebalancing,
fills, and NAV remain Block G work.

## Hypothesis and test

Rare very-concentrated signal-day allocations could create a non-robust outcome
tail. Compare the fixed, deterministic caps over 2017--2025 only using a
YEARLY_RESET daily-cohort sizing proxy. A candidate can replace the incumbent
only with at least NT$1,000 mean year-end improvement, no worse worst annual
return or proxy MDD, and a retained plateau. Report lost utilization and
rejected alternatives.

This is `PIT_SAFE_CANDIDATE_RESEARCH__NOT_PORTFOLIO_NAV__NOT_LIFECYCLE_FREEZE`.
It preserves frozen Job1 identities, `COMPOSITION_027`, `LIGHT_SWITCH_015`,
the fixed G cap mapping, the equal-M Allocation Candidate, Crash/Recovery's
no-promotion outcome, and sealed 2026.
