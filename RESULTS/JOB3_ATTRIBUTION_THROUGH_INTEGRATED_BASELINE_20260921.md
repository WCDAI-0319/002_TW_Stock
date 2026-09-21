# Job3 attribution through integrated baseline

Status: `JOB3_COMPLETE__INTEGRATED_BASELINE_V1_RETAINS_JOB2_FROZEN_PACKAGE__AWAITING_JOB4_USER_DECISION`.

Task: `JOB3-ATTRIBUTION-THROUGH-INTEGRATED-BASELINE-20260921`.

Terminal status token: `JOB3INTEGRATED`.

## Boundary and result

This Job used only 2017--2025 frozen/reconstructed research evidence. 2026 was
not read. The retained integrated baseline is exactly the immutable Job2
package:

`COMPOSITION_027` + `LIGHT_SWITCH_015` + `EQUAL_SCORE_BASELINE` +
`UNCAPPED_EQUAL_M_BASELINE` + `OBSERVABLE_10D` +
`FIRST_TRADABLE_OPEN_FORCED_EXIT`.

`INTEGRATED_BASELINE_V1` is therefore a no-change, evidence-backed successor
package, not a rewrite of Job2 history or a new lifecycle Freeze. Its market
data limitation remains `PIT_PROXY_RESEARCH_ONLY`; it is not formal
PIT-certified live performance.

## Job3A attribution

Run One and Run Two reconcile at the frozen identity/semantic level, not as
the same wealth calculation. Run One is an independent-trade ledger; Run Two
applies decision-time OBS10 eligibility, G exposure caps, stateful cash and
overlap, and observable execution to those frozen identities. The bridge and
annual diagnostics are durable under
`DATA/derived/job3_attribution/integrated_baseline_20260921_v1/`.

Formal `0050 Total Return` parity is blocked: the repository has no complete
2017--2025 0050 dividend and corporate-action reconciliation. The retained D5
series is reconstructed raw OHLC with `PIT_UNVERIFIED` status and a 2025 source
gap/discontinuity. Its price-return columns are retained only for source
diagnosis; they are explicitly marked `NOT_COMPARABLE_TO_0050_TOTAL_RETURN`.
No Strategy-minus-0050 Total Return claim is made.

The stateful OBS10 baseline's 2025 YEARLY_RESET result is NT$1,060,193.44
(+6.0193%), with 78.10% mean gross utilization against an 81.52% mean published
G cap. This rejects the simple story that its 2025 result is merely chronic
idling or G over-defensiveness. 2017 has no frozen identities and is a
zero-trade coverage boundary, not a strategy-versus-benchmark observation.

The dominant observable execution interaction is cap-transition turnover:
NT$69.51m of NT$175.39m total turnover (39.63%) is cap reduction. Of that
reduction, NT$68.85m (99.04%) occurs on 232 lower-cap sessions; no reduction
notional occurs on cap-raise sessions. This is a mechanical attribution, not
evidence that lower turnover raises return. Crash and Recovery remain
`NO_NEW_*_OVERLAY`; previous simple tier/concentration and stricter-liquidity
alternatives were already not robustly supported by their frozen comparisons.

## Bounded Job3B repair test

The single evidence-supported, year-agnostic repair hypothesis was an
execution-only re-entry confirmation: preserve published G states/caps and all
frozen identities, apply cuts immediately, and delay only a cap raise by 1--3
observable sessions. The 0-day control exactly reproduces the frozen OBS10
annual output. All challengers keep zero material cap-shortfall sessions, but
none dominates the control:

| Candidate | Mean year-end (NT$) | Profit-sum (NT$) | Worst MDD | Turnover (NT$) | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| 0D control | 1,173,716.92 | 1,563,452.29 | -26.38% | 175,394,529.08 | retain |
| 1D confirmation | 1,148,846.04 | 1,339,614.40 | -31.40% | 143,051,249.04 | rejected |
| 2D confirmation | 1,136,167.68 | 1,225,509.13 | -27.84% | 119,696,884.72 | rejected |
| 3D confirmation | 1,120,919.97 | 1,088,279.74 | -28.64% | 117,737,927.97 | rejected |

The confirmation grid reduces turnover but materially loses primary wealth and
does not improve worst MDD. It is rejected rather than promoted. There is no
other evidence-backed bounded repair path in the authorized envelope, and no
year-specific rule, hidden G redefinition, or 2026 outcome was used.

## Durable evidence

- `DATA/derived/job3_attribution/integrated_baseline_20260921_v1/job3_attribution_manifest.json`
- `DATA/derived/job3_attribution/integrated_baseline_20260921_v1/job3_run_one_to_run_two_semantic_bridge.csv`
- `DATA/derived/job3_attribution/integrated_baseline_20260921_v1/job3_annual_strategy_vs_0050_price_proxy.csv`
- `DATA/derived/job3_attribution/rebuilt_obs10_liquidity_20260921_v1/liquidity_candidate_summary.json`
- `DATA/derived/job3_attribution/reentry_comparison_20260921_v1/job3_reentry_confirmation_comparison.csv`
- `DATA/derived/job3_attribution/reentry_comparison_20260921_v1/job3_reentry_confirmation_result.json`

## Next gate

Job3 is complete. Job4 remains user-owned; do not begin G-conditioned recursive
block optimization or inspect 2026 outcomes without explicit user approval.
