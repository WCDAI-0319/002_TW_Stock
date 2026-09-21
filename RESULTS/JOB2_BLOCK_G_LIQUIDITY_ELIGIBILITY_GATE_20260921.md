# Job2 Block G — PIT-safe liquidity eligibility gate

Status: `BLOCKED__BOUNDED_DECISION_TIME_OBSERVABILITY_FILTERS_INSUFFICIENT`

The authorized execution-only liquidity filter was evaluated with no future
suspension, missing-row, exit, return, or 2026 feature. Fixed candidates use
only continuous same-code, positive-volume observed rows through signal-date
close: 5, 10, and 20 global sessions. They exclude respectively 8,951, 18,119,
and 32,975 frozen identities.

The strictest `OBSERVABLE_20D` candidate was replayed through the same true
stateful daily NAV engine. It improves mean year-end value to NT$1,156,735.52
but still leaves 11 material G=0 untradable-lot cap shortfall sessions (maximum
NT$3,405.88). Therefore this bounded, decision-time status-rule family does
not meet the user authorization's executable-cap acceptance criterion.

No future shortfall was used as a feature or threshold. The result instead
shows that prior continuous observation cannot guarantee an immediately
executable exit under a later G=0 event. A further remedy would need a new
authority for a different liquidity/execution semantic, not performance tuning.

Evidence: `DATA/derived/job2_block_g/liquidity_candidates_20260921_v1/` and
`DATA/derived/job2_block_g/portfolio_nav_liquidity_obs20_20260921_v1/`.
