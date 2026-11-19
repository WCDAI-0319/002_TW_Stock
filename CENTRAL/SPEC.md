# Specification

Status: ACTIVE

## Project Identity

Run Two is an independent restart of the Taiwan stock-strategy research project.

Run Two preserves validated Run One contracts as evidence-backed inheritance, but rebuilds unreliable data, point-in-time, and implementation chains. Run One artifacts are evidence, not automatic authority.

## Primary Objective

Develop a balanced Taiwan equity strategy. On the formal continuous, cost-adjusted account, require `SAME_CHAIN_CAGR > 50%` and `CLOSED_HOLDING_WIN_RATE >= 60%`. Evaluate both gates together. Report terminal wealth, drawdown, calendar-year returns and concentration alongside the two primary measures. Primary KPI/objective changes remain user-owned.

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

Earlier Job evidence retains its original evaluation contracts. The 85% CAGR reference remains non-binding. The current balanced-strategy thresholds apply prospectively from Job5. ROADMAP owns Job-specific research completion.

A Final/Freeze-eligible model must beat matched `0050 Total Return` on overall same-chain CAGR and overall Final Return / Terminal Wealth. Earlier Job evidence retains the annual non-underperformance rule. From Job5 apply the balanced-strategy and strict annual rules below. Aggregate advantage with any annual deficit is Candidate-only. Continue lawful research in the active Job and keep Final/Freeze reserved.

If serious lawful repair/search paths are exhausted while annual deficits remain, return `USER_DECISION_REQUIRED`. Report exact losing years/deficits, aggregate advantage, attempted paths, remaining trade-offs and Jev review. Only the user may accept the unresolved annual trade-off. Year identity, hindsight labels and year-specific executable branches remain prohibited.

## Holdings And Concentration

The historical Job4 and Job4.5 active holdings ceiling is 15. From Job5 onward, holdings have no fixed count ceiling or floor. Report effective holdings and concentration with actual executed risk. Historical Action10 and legacy 5, 10 and 25 bps results retain their original evidence identities.

Finalization/conclusion robustness must report Top1/Top3 P&L contribution, largest-contributor removal, strongest-year dependence, effective holdings, persistent capital dependence on few identities, and cross-year identity/jackpot dependence. Extreme few-stock jackpot or one-year dependence is Candidate-only. Exhausted repair with a material unresolved trade-off requires `USER_DECISION_REQUIRED`; no fixed minimum breadth substitutes for these diagnostics.

## G Definition Modification Gate

Historical Job2 Freeze remains immutable evidence. A new G-definition challenger may be researched only under the active Job and matched 2017-2025 validation against incumbent G. Assess crash/drawdown protection, de-risk speed, peak-to-exit give-up, orange/red activation delay, false positives/whipsaw, recovery participation/restart delay, normal-market opportunity cost and full-period return impact.

Classify supported evidence as `G_DEFENSE_EQUIVALENT_OR_BETTER` (lawful autonomous continuation), `G_DEFENSE_TRADEOFF_REQUIRES_USER` (user gate), or `G_DEFENSE_INFERIOR_REJECT` (reject). Return improvement cannot conceal material structural collapse in crash protection. This gate never uses 2026.

## Evaluation Boundary

Development and evaluation before forward check:

`2017-01-01` through `2025-12-31`

The sealed forward check period is:

`2026-01-01` through `2026-09-01`

Jobs 0 through 8 keep 2026 outcomes sealed. Before any unseal, Job5 fixes the paired strategy and 0050 evaluation interval, initial cash, calendar, execution policy and costs. Use a fresh cash account for the primary paired comparison and report the carried account separately. Job9 alone may run the approved OOS interval once after a separate explicit user opening decision. The strategy must strictly beat the paired 0050 result. Report the cutoff, returns and excess independently of historical acceptance. Backward refitting after exposure is prohibited.

## Roadmap V4 Comparison and Execution

From Job5 onward, use one 2017–2025 continuous account with NT$1,000,000 starting capital, matched 0050 Total Return, the same timestamps and comparable execution and accounting. Charge 35 bps of executed notional on each side as the total modeled friction. Separate capacity and price impact. Yearly resets are diagnostics only.

Report terminal multiple, CAGR, closed-holding win rate, maximum drawdown, every annual difference and strict win count. The win-rate denominator is the number of completed same-symbol holdings from zero shares to a full exit. Include partial fills, both sides' friction, and verified attributable corporate-action proceeds. A net positive holding counts as a win. Break-even holdings count in the denominator and open holdings are reported separately. A completed holding with unresolved win/loss status remains in the denominator. Report the lower and upper win-rate bounds, and certify the win-rate gate only when the lower bound reaches 60%. Unknown or incompatible denominators cannot qualify.

Historical acceptance requires both balanced-strategy thresholds, strict wins in all nine years, and aggregate CAGR and terminal wealth above the matched benchmark. The former 70x terminal-wealth gate is retired. Rank comparable candidates by meeting both performance thresholds, strict annual wins, CAGR and the lower bound of net closed-holding win rate. Compare drawdown and concentration explicitly in strategy selection. A candidate below the acceptance gates remains research evidence. Historical acceptance, Job research completion, Final or Freeze eligibility, and Job9 OOS are separate decisions. The existing robustness, G, PIT and user gates apply.

Plan orders once before the session. Reserve confirmed buying power at the planned price and fee. Same-session unfilled sale proceeds cannot fund purchases. Model T+2 using the trading calendar and disclose uncertainty about broker-specific timing. Retain a settled-cash sensitivity. Use integer shares, separate round and odd lots, and compare the OHLC and OLHC fill assumptions and volume sensitivity. Keep unfilled and partial orders. Simulated fills do not certify queue priority, capacity or real execution.

Start with a 15-ticket daily research target for total submitted buys and sells. Count ETF, round and odd lots and submitted unfilled tickets. Compute required G exits before allocating discretionary tickets. Required exits keep priority even beyond the starting target. Report required, submitted and filled tickets, residual exposure, and market-unfillable orders separately. A fillable required G ticket lost under the target triggers paired research of the starting target, the smallest supported higher limit, nearby supported limits and, when needed, a G-first unlimited diagnostic. Preserve matched G, costs, fill and cash assumptions. Among feasible alternatives rank by the historical comparison rule. Market unfillability alone does not justify more tickets.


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
    "CLOSED_HOLDING_WIN_RATE"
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
    "JOB5",
    "JOB6",
    "JOB7",
    "JOB8"
  ],
  "2026_open_job": "JOB9",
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
  "leverage_allowed": false,
  "holdings_limit_jobs": [
    "JOB4",
    "JOB4_5"
  ],
  "2026_separate_open_authority_required": true,
  "roadmap_v4_research": {
    "jobs": [
      "JOB5",
      "JOB6",
      "JOB7",
      "JOB8",
      "JOB9"
    ],
    "initial_cash_twd": 1000000,
    "friction_bps_per_side": 35,
    "daily_ticket_target": 15,
    "settlement_sessions": 2,
    "historical_min_cagr_exclusive": 0.5,
    "historical_min_closed_holding_win_rate": 0.6,
    "historical_required_strict_wins": 9,
    "rank_order": [
      "BALANCED_PERFORMANCE_TARGETS_MET",
      "STRICT_ANNUAL_WINS",
      "SAME_CHAIN_CAGR",
      "CLOSED_HOLDING_WIN_RATE_LOWER_BOUND"
    ]
  }
}
```
