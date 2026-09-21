# Job2 final package

Status: `PORTFOLIO_EXECUTION_CANDIDATE_COMPLETE__AWAITING_LIFECYCLE_FREEZE_GATE`

Selected package: `COMPOSITION_027` + `LIGHT_SWITCH_015` +
`EQUAL_SCORE_BASELINE` + `UNCAPPED_EQUAL_M_BASELINE` +
`OBSERVABLE_20D` + `FIRST_TRADABLE_OPEN_FORCED_EXIT`.

The selected execution candidate has zero material cap shortfalls, preserves
G's target cap separately from any involuntary locked exposure, and forces a
locked lot out only at its first source-backed tradable open. It uses 2017--2025
only, with each year reset to NT$1,000,000. Mean year-end value is
NT$1,156,577.17; total annual-profit sum is NT$1,409,194.52.

`OBSERVABLE_20D` is selected over no-filter because both are execution-honest
and cap-compliant under the forced-exit rule, while OBSERVABLE_20D improves
mean year-end value by NT$9,929.06 and reduces gap-price-adjusted funded exits
from 87 to 64. It excludes 32,975 identities via a fixed, decision-time-only
20-session positive-volume continuity rule.

The true portfolio revalidation retains `LIGHT_SWITCH_015`: no alternate
light-switch candidate was promoted or shown to materially dominate it under
the same stateful execution package, so Stage 2 is not reopened. No bounded
Job2 refinement is materially indicated. The inherited market panel remains
`PIT_PROXY_RESEARCH_ONLY`; this is a Candidate/package result, not a Freeze or
formal performance release.

Evidence: `DATA/derived/job2_block_g/portfolio_nav_forced_exit_nofilter_20260921_v1/`,
`DATA/derived/job2_block_g/portfolio_nav_forced_exit_obs20_20260921_v1/`, and
`DATA/derived/job2_block_g/liquidity_candidates_20260921_v1/`.
