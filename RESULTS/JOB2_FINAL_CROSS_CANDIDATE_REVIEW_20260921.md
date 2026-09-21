# Job2 final cross-candidate execution review

Status: `LIFECYCLE_FREEZE_COMPLETE__OBSERVABLE_10D_SELECTED`.

The user selected `OBSERVABLE_10D` for the Job2 lifecycle Freeze. This report
remains the fixed comparison evidence; it does not make a formal PIT-certified
live-performance claim.

This is the authorized fixed cross-candidate review. It is
`AVAILABILITY-ONLY / PIT_PROXY_RESEARCH_ONLY / NON-FORMAL /
NOT-PIT-CERTIFICATION / NOT-PERFORMANCE`. It uses frozen Job1 identities,
`COMPOSITION_027`, `LIGHT_SWITCH_015`, equal-M allocation, uncapped sizing,
and the authorized `FIRST_TRADABLE_OPEN_FORCED_EXIT` convention. It uses only
2017--2025, with NT$1,000,000 YEARLY_RESET; 2026 remains sealed. No G
composition, light-switch control, exposure-cap mapping, source/PIT truth, or
Job1 rule was tuned or changed.

The source-backed forced-exit convention resolves every material execution
shortfall: a G=0 lot with no row remains separately-accounted locked exposure
at its last decision-time mark and is sold only at the first subsequent
source-backed tradable open. It is not counted as an ordinary target-cap
breach.

## Fixed candidate matrix

| Candidate | Mean year-end (NT$) | Profit-sum (NT$) | Mean / worst MDD | 2025 end (NT$) | vs no-filter mean / 2025 | Gap exits | Locked lots / forced exits | Cap-shortfall sessions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| No filter | 1,146,648.11 | 1,319,832.96 | -13.83% / -27.53% | 1,085,387.93 | 0 / 0 | 87 | 1,338 / 1,300 | 0 |
| Observable 5D | 1,155,314.79 | 1,397,833.10 | -13.15% / -27.57% | 1,064,692.07 | +8,666.68 / -20,695.86 | 87 | 981 / 951 | 0 |
| Observable 10D | 1,173,716.92 | 1,563,452.29 | -13.07% / -26.38% | 1,060,193.44 | +27,068.81 / -25,194.49 | 80 | 757 / 729 | 0 |
| Observable 20D | 1,156,577.17 | 1,409,194.52 | -13.66% / -30.97% | 1,053,318.07 | +9,929.06 / -32,069.86 | 64 | 537 / 513 | 0 |

All four candidates have `all_open_cap_invariants_pass=true`; their maximum
floating-point residual is below NT$0.000000013. The maximum locked duration
is 98 calendar days in every filtered comparison, because the same historical
tradability episode remains. The detailed annual values, utilization, idle
cash, turnover, target-cap reconciliation, lock value and duration are in the
durable matrix artifacts below.

## What 5D, 10D, and 20D change

- 5D excludes 8,951 identity-dates. It reduces locked lots by 357 versus no
  filter, but leaves gap-adjusted funded exits at 87. Its mean improves by
  NT$8,666.68, while 2025 is NT$20,695.86 lower.
- 10D excludes 18,119 identity-dates. It reduces locked lots by 581 and gap
  exits by seven, while producing the highest full-period mean, profit-sum and
  least-negative mean/worst MDD. Its counterweight is a NT$25,194.49 lower
  2025 end value than no filter.
- 20D excludes 32,975 identity-dates. It has the smallest locked-exposure and
  gap-exit counts (537 and 64), but does not retain 10D's wealth or MDD result:
  its worst MDD is the deepest and its 2025 end value is the lowest.

The post-hoc frozen-identity exclusion audit is intentionally not an
executable funded-opportunity calculation. Of the 32,975 20D exclusions,
13,046 have positive frozen returns and 19,929 are losses/flat; the raw
positive-return sum is 2,736.76 and raw avoided-loss sum is 2,483.11. The
corresponding 5D and 10D counts are 3,872 / 5,079 and 7,592 / 10,527. These
outcomes are diagnostics only and were not available to, or used by, the
eligibility filters.

## Decision implication (resolved)

`OBSERVABLE_10D` is the evidence-leading candidate on the full 2017--2025
YEARLY_RESET primary metric and aggregate MDD, while giving up 2025 versus the
simplest no-filter rule. The user accepted that diagnostic trade-off and
selected OBS10. `OBSERVABLE_20D` is not preferred merely for lower lock/gap
counts, because it is not robustly equivalent on the primary and drawdown
metrics. The selection leaves all existing locks intact and does not reopen
Stage 2.

Durable evidence:

- `DATA/derived/job2_block_g/final_cross_candidate_review_20260921_v1/cross_candidate_execution_matrix.csv`
- `DATA/derived/job2_block_g/final_cross_candidate_review_20260921_v1/cross_candidate_yearly_reset_matrix.csv`
- `DATA/derived/job2_block_g/final_cross_candidate_review_20260921_v1/cross_candidate_exclusion_outcome_audit.csv`
- `DATA/derived/job2_block_g/portfolio_nav_forced_exit_{nofilter,obs5,obs10,obs20}_20260921_v1/`
