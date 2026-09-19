# Job2 TW-G full seven-pool composition optimization

Task: `JOB2-ROADMAP-CONTINUATION-TRUST-DOCTRINE-RECONCILE-THROUGH-G-20260919`

Status: `G_COMPOSITION_STAGE_LOCKED__STAGE2_LIGHT_SWITCH_ACTIVE`

## Scope

This is the user-authorized redo of Stage 1. It evaluates 64 deterministic full-composition candidates (including the prior composition baseline) against the frozen 2017--2025 Job1 retained-policy independent-trade ledger. It uses only the existing formal G daily source inputs and their source certification. 2026 is rejected by the runner.

All seven pools have a strictly positive budget in every candidate. Every materialized sensor has a strictly positive candidate weight, while each pool's observed-sensor mass is conserved. Consequently, the optimization cannot manufacture availability by assigning a weight to an unobserved sensor. Sensor economic definitions, sources, PIT timing, G formulas, state logic, thresholds, caps, Recovery Wave 2, and frozen Job1 rules remain unchanged.

The measure is `NON_PORTFOLIO_INDEPENDENT_TRADE_SUM__G_CAP_EQUIVALENT`: the frozen trade return is multiplied by the same-day existing G cap. It is not a portfolio/NAV result, PIT certification, or performance release.

## Selection

`COMPOSITION_027` is the internal `G_COMPOSITION_STAGE_LOCK` selection. The deterministic seed is `20260919`; the candidate count is 64. Selection takes the equally weighted average percentile rank of full-period cap-equivalent profit sum, median annual profit sum, worst annual profit sum, negative return avoided, and positive return retained; ties have a deterministic downside-first order. This is a robust multi-dimension sweet-spot rule, not a lifecycle Freeze or a formal G release decision.

| Metric | Prior composition baseline | `COMPOSITION_027` |
| --- | ---: | ---: |
| Cap-equivalent profit sum | 10,262.571 | 10,796.415 |
| Positive return retained | 78.990% | 76.815% |
| Negative return avoided | 6,450.117 | 7,962.419 |
| Worst signal-year profit sum | -1,304.482 | -1,191.433 |
| Zero-cap trades | 13,692 | 31,561 |

The selected pool budgets are P1 23.079812, P2 19.045229, P3 21.573800, P4 14.775231, P5 6.755977, P6 8.416685, and P7 6.353266. The complete selected sensor weights, all 64 candidates, annual rows, source hashes, and the internal lock are under `DATA/derived/job2_g_gate/job2_full_composition_20260919/`.

## Stage boundary

Composition is now immutable for Stage 2. Stage 2 may search only the user-authorized existing G light-switch sensitivity controls: state thresholds, StressBreadth, velocity/acceleration, existing P1xP3 coupling confirmation, and existing persistence/hysteresis. It must retain the 1.00/0.80/0.50/0.00 cap mapping and evaluate the disclosed NT$1,000,000 yearly-reset proxy as its primary measure. Formal G validation and Blocks B--G remain downstream of both stages.
