# Specification

Status: ACTIVE

## Project Identity

Run Two is an independent restart of the Taiwan stock-strategy research project.

Run Two preserves validated Run One contracts as evidence-backed inheritance, but rebuilds unreliable data, point-in-time, and implementation chains. Run One artifacts are evidence, not automatic authority.

## Primary Objective

Maximize realizable investment return over the tested strategy design space.

Risk control exists to improve realizable long-term return and survival, not to mechanically minimize volatility.

## Investment Constraints

Allowed:

- long-only equity exposure
- concentrated positions
- 100% exposure or effectively all-in positioning when justified
- full or near-full cash when environment is clearly adverse
- dynamic concentration
- compounding
- high capital utilization

Not allowed:

- leverage
- short selling
- futures or derivatives directional exposure

No fixed hard single-stock cap is required by default. Position limits are governed dynamically by market safety, allocation, sizing, volatility/correlation, opportunity set, and execution feasibility.

## Cash Philosophy

Cash is a valid risk state in adverse environments.

In positive-expectancy environments, prolonged idle cash is undesirable and its opportunity cost must be measured.

## Profit And Exit Philosophy

The strategy should capture as much meaningful upside as practical.

Do not default to simplistic fixed `+50%` take profit or `-25%` stop loss. Fixed percentages may be tested as diagnostics or emergency backstops, not assumed as primary design.

Preferred evidence includes price/volume behavior, trend degradation, momentum decay, volatility, liquidity disorder, gaps, stock state, market regime, and failure state.

## Crash And Recovery Objectives

Crash protection targets market-wide or systemic deterioration and should avoid overreacting to normal corrections.

Design target: major de-risking should ideally occur with peak-to-exit give-up roughly `<=10%` of prior peak where realistically achievable. This is not a mandatory fixed stop. False positives and whipsaw must be measured.

Recovery should participate in the first meaningful recovery wave when evidence is strong, may skip the first wave when uncertainty is high, and should aim to participate no later than the second meaningful recovery wave.

Measure recovery delay, missed upside, and false restart cost.

## Annual Target

High-priority target:

- every evaluated calendar year positive
- every evaluated calendar year not underperform `0050`

This is not a hard fitting gate. If it cannot be achieved without overfit, report:

`ANNUAL_FLOOR_UNMET_WITHOUT_ROBUST_SOLUTION`

and request user decision.

## Evaluation Boundary

Development and evaluation before forward check:

`2017-01-01` through `2025-12-31`

The sealed forward check period is:

`2026-01-01` through `2026-09-01`

Before Job 5, 2026 must not be used for fitting, validation, strategy selection, candidate ranking, outcome-informed rule design, or tuning. Technical checks that do not expose strategy outcome are allowed.

## Benchmark Contract

Default formal benchmark: `0050 Total Return`.

Formal benchmark comparison requires dividend treatment, corporate-action treatment, same calendar-year boundary, same year-end mark-to-market convention, and same NT$1,000,000 yearly initial capital where yearly-reset comparison is used.

If benchmark source or convention is insufficient, mark the comparison diagnostic only and do not claim formal outperformance.

## Validation Principles

Use a progressive validation funnel:

- Stage A: cheap screening, basic sanity, PIT/source sanity, execution feasibility, coarse KPI, sample/trade density
- Stage B: yearly behavior, downside, concentration, parameter neighborhood, stability, interaction effects
- Stage C: walk-forward, leave-one-out, rolling train/validation, neighboring-parameter robustness, regime robustness, broader interaction robustness where relevant

Do not optimize one year in isolation, add year-specific exceptions, use narrow exact-point optima without stability, force one year to beat `0050` through post-hoc tuning, continue unlimited fitting after repeatedly inspecting the same full period, or let tiny trade count masquerade as quality.

## Project-wide Data Trust Gate

`DATA/PROJECT_DATA_TRUST_POLICY.md` owns project-wide forward-PIT and historical-reconstruction classification. Module contracts retain their stricter formal gates.
