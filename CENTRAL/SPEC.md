# Specification

Status: ACTIVE

## Project Identity

Run Two is an independent restart of the Taiwan stock-strategy research project.

Run Two preserves validated Run One contracts as evidence-backed inheritance, but rebuilds unreliable data, point-in-time, and implementation chains. Run One artifacts are evidence, not automatic authority.

## Primary Objective

Maximize realizable long-term portfolio performance over the lawful tested design space.

Once portfolio compounding applies, report two co-primary optimization measures over the same formal evaluation chain: `SAME_CHAIN_CAGR` and `FINAL_RETURN / TERMINAL_WEALTH`. Calendar-year returns are mandatory robustness and finalization evidence, not a replacement primary objective. Primary KPI/objective changes remain user-owned.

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

## Performance Targets And Finalization

Final expected target is `CAGR >= 50%`. Approximately `85% CAGR` is a non-binding research opportunity/reference ceiling, not a fitting target or acceptance gate. ROADMAP owns Job-specific stage floors.

A Final/Freeze-eligible model must beat matched `0050 Total Return` on overall same-chain CAGR and overall Final Return / Terminal Wealth. Every evaluated calendar year should also not underperform 0050. Aggregate advantage with any annual deficit is Candidate-only: continue lawful research in the active Job and do not Final/Freeze.

If serious lawful repair/search paths are exhausted while annual deficits remain, return `USER_DECISION_REQUIRED`. Report exact losing years/deficits, aggregate advantage, attempted paths, remaining trade-offs and Jev review. Only the user may accept the unresolved annual trade-off. Year identity, hindsight labels and year-specific executable branches remain prohibited.

## Holdings And Concentration

From Job4 onward, simultaneous active holdings have a hard ceiling of `<=15`; no minimum holding count is imposed. Daily action count has no fixed hard cap. Historical Action10 results remain immutable incumbent evidence, not a prospective governance constraint.

Finalization/conclusion robustness must report Top1/Top3 P&L contribution, largest-contributor removal, strongest-year dependence, effective holdings, persistent capital dependence on few identities, and cross-year identity/jackpot dependence. Extreme few-stock jackpot or one-year dependence is Candidate-only. Exhausted repair with a material unresolved trade-off requires `USER_DECISION_REQUIRED`; no fixed minimum breadth substitutes for these diagnostics.

## G Definition Modification Gate

Historical Job2 Freeze remains immutable evidence. A new G-definition challenger may be researched only under the active Job and matched 2017-2025 validation against incumbent G. Assess crash/drawdown protection, de-risk speed, peak-to-exit give-up, orange/red activation delay, false positives/whipsaw, recovery participation/restart delay, normal-market opportunity cost and full-period return impact.

Classify supported evidence as `G_DEFENSE_EQUIVALENT_OR_BETTER` (lawful autonomous continuation), `G_DEFENSE_TRADEOFF_REQUIRES_USER` (user gate), or `G_DEFENSE_INFERIOR_REJECT` (reject). Return improvement cannot conceal material structural collapse in crash protection. This gate never uses 2026.

## Evaluation Boundary

Development and evaluation before forward check:

`2017-01-01` through `2025-12-31`

The sealed forward check period is:

`2026-01-01` through `2026-09-01`

Throughout Jobs 0-5, 2026 must not be used for fitting, validation, strategy selection, candidate ranking, outcome-informed rule design, or tuning. Technical checks that do not expose strategy outcome are allowed. Job6 alone normally opens the user-approved 2026 interval once, with explicit transition/user authority; backward refitting is prohibited.

## Benchmark Contract

Default formal benchmark: `0050 Total Return`.

Formal benchmark comparison requires dividend treatment, corporate-action treatment, matched formal evaluation chain and capital conventions, the same calendar-year boundary and year-end mark-to-market convention, and the same NT$1,000,000 yearly initial capital only where yearly-reset diagnostic comparison is used.

If benchmark source or convention is insufficient, mark the comparison diagnostic only and do not claim formal outperformance.

## Validation Principles

Use a progressive validation funnel:

- Stage A: cheap screening, basic sanity, PIT/source sanity, execution feasibility, coarse KPI, sample/trade density
- Stage B: yearly behavior, downside, concentration, parameter neighborhood, stability, interaction effects
- Stage C: walk-forward, leave-one-out, rolling train/validation, neighboring-parameter robustness, regime robustness, broader interaction robustness where relevant

Do not optimize one year in isolation, add year-specific exceptions, use narrow exact-point optima without stability, force one year to beat `0050` through post-hoc tuning, continue unlimited fitting after repeatedly inspecting the same full period, or let tiny trade count masquerade as quality.

## Project-wide Data Trust Gate

`DATA/PROJECT_DATA_TRUST_POLICY.md` owns project-wide forward-PIT and historical-reconstruction classification. Module contracts retain their stricter formal gates.

## Machine-readable SPEC Contract

This block is owned by SPEC and is consumed by composed-authority tooling; it is not a second KPI registry.

```project-governance
{
  "schema_version": 1,
  "primary_measures": [
    "SAME_CHAIN_CAGR",
    "FINAL_RETURN_OR_TERMINAL_WEALTH"
  ],
  "evaluation_years": [
    2017,
    2018,
    2019,
    2020,
    2021,
    2022,
    2023,
    2024,
    2025
  ],
  "benchmark": "0050_TOTAL_RETURN",
  "final_expected_cagr": 0.5,
  "reference_ceiling_cagr": 0.85,
  "reference_ceiling_binding": false,
  "holdings_limit_from_job": "JOB4",
  "maximum_active_holdings": 15,
  "minimum_active_holdings": null,
  "maximum_daily_actions": null,
  "2026_sealed_jobs": [
    "JOB0",
    "JOB1",
    "JOB2",
    "JOB3",
    "JOB4",
    "JOB4_5",
    "JOB5"
  ],
  "2026_open_job": "JOB6",
  "backward_refit_allowed": false,
  "final_requires_aggregate_benchmark_advantage": true,
  "annual_deficit_disposition": "CANDIDATE_CONTINUE_OR_USER_IF_EXHAUSTED",
  "jackpot_dependence_disposition": "CANDIDATE_CONTINUE_OR_USER_IF_EXHAUSTED",
  "g_defense_dispositions": [
    "G_DEFENSE_EQUIVALENT_OR_BETTER",
    "G_DEFENSE_TRADEOFF_REQUIRES_USER",
    "G_DEFENSE_INFERIOR_REJECT"
  ],
  "g_validation_dimensions": [
    "crash_drawdown",
    "de_risk_speed",
    "peak_exit_giveup",
    "activation_delay",
    "whipsaw",
    "recovery_restart",
    "normal_market_cost",
    "full_period_return"
  ],
  "concentration_diagnostics": [
    "top1_top3_pnl",
    "remove_largest_contributors",
    "strongest_year",
    "effective_holdings",
    "persistent_identity_capital",
    "cross_year_jackpot"
  ],
  "reserved_authority": "USER",
  "leverage_allowed": false
}
```
