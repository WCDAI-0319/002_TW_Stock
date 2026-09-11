# TW-G v0.1 Market Safety Specification

Date: 2026-09-06

Status: `NON_CANONICAL_G_PARAMETER_CANDIDATE`
Canonical status: not promoted to top-level `MODEL/*.yaml`.
Implementation status: P1 exact-model candidate helpers plus frozen aggregation, percentile, coverage, action, coupling, and recovery contracts are implemented in `CODE/n100_replay/tw_g_v01_market_safety.py`.
Backtest status: not backtested.
Performance status: no official NAV, Profit_Sum, CAGR, MDD, or release-grade performance claim.
Data boundary: no 2026 historical fitting/validation rows may be used.

This document freezes the discussion-derived Taiwan G / market-safety candidate as a durable repo artifact. It supersedes older `DATA/MARKET_SAFETY_CRASH_RECOVERY_FRAMEWORK.md` v1.1 parameters where this document explicitly differs, but it does not change current Canonical model behavior.

Supersession note: `DATA/TW_G_V02_P2_P7_CONTRACT.md` supersedes this v0.1 document only for P2-P7 exact formula contracts, CoverageFactor-adjusted StressBreadth, P4 Forward Policy Trajectory, explicit Red evidence terminology, and source/PIT planning matrices. The v0.1 architecture, P1 helper contracts, action caps, coupling, and recovery rules remain preserved unless the v0.2 document explicitly updates them.

## 1. Architecture

TW-G v0.1 uses seven pools:

| Pool | Name | Design budget |
|---|---|---:|
| P1 | Market Structure / Taiwan internal structure | 25 |
| P2 | Credit / Domestic Liquidity Stress | 15 |
| P3 | Volatility / FX / Global to Taiwan Transmission | 20 |
| P4 | Inflation / Rates / Policy | 12 |
| P5 | Earnings / Capex / Forward | 12 |
| P6 | Real Economy | 8 |
| P7 | Fragility / Valuation / Leverage / Speculation | 8 |

The design budgets are sensor-design coverage budgets, not a final weighted total score across pools.

## 2. Pool Aggregation

For each pool, use valid sensors only:

`WeightedMean = sum(w_i * Risk_i) / sum(w_i)`

`Top2Tail`:

- Sort valid sensors by `Risk_i` descending.
- Select the two highest-risk valid sensors, not the two highest-weight sensors.
- Compute the weighted average of those selected sensors using original sensor weights.
- If only one valid sensor exists, `Top2Tail = that sensor Risk_i`.

`PoolRisk = 0.70 * WeightedMean + 0.30 * Top2Tail`

State thresholds:

- `PoolRisk < 70` -> `Healthy`
- `70 <= PoolRisk < 90` -> `Weak`
- `PoolRisk >= 90` -> `NG`

`PoolHealth = 100 - PoolRisk`

Missing sensor risk is `NA`, not zero. Valid-sensor aggregation is renormalized over valid weights.

## 3. Percentile Regime

All operational normalization uses PIT-safe rolling 5Y with expanding warm-up.

| Frequency | Primary window | Minimum history | Warm-up behavior |
|---|---:|---:|---|
| Fast / daily | 1260 trading days | 252 trading days | `n < 252` insufficient; `252 <= n < 1260` expanding PIT; `n >= 1260` rolling PIT |
| Weekly | 260 observations | 52 observations | same structure |
| Monthly | 60 observations | 24 observations | same structure |
| Quarterly | 20 observations | 16 observations | `n < 16` insufficient; `16-19` expanding PIT but cannot participate in `95%+ velocity` or Red evidence; `n >= 20` rolling PIT |

Level and velocity distributions are separate and must never be mixed. Examples: level risk percentile, V5 percentile, V20 percentile, and release-to-release velocity percentile for slow data each maintain their own PIT historical distribution.

Risk direction is fixed before percentile calculation:

`raw -> risk-direction transform where higher is more dangerous -> data validation -> PIT percentile`

Do not reverse direction after percentile calculation.

Ties use mid-rank percentile:

`(# observations < x_t + 0.5 * # observations == x_t) / N`

Missing and warm-up rules:

- Missing = `NA`, not zero.
- Do not median-impute.
- Do not forward-impute risk percentile.
- Re-normalize only over valid sensors.

Winsorization:

- Do not winsorize genuine market tails.
- Only filter or quarantine bad ticks, impossible values, and data errors.

Extreme-tail qualification:

- 99th candidate: 5Y percentile >=99 and long-history percentile >=97.5 with at least approximately 5Y effective history.
- 99.5th candidate: 5Y percentile >=99.5 and long-history percentile >=99 with approximately 10Y fast-data history; otherwise classify `EXTREME_UNCONFIRMED`.
- 99.9th / catastrophic: percentile alone is never sufficient; market dysfunction / liquidity disorder evidence is also required.

Robust z-score regime logic is not part of v0.1.

Sensitivity tests may compare 3Y / 5Y / 7Y / expanding later, but selection must not be based on highest return, NAV, CAGR, or Profit_Sum. Primary robustness metrics are Orange lead time, Red miss rate, False Red, signal stability, cross-year consistency, Persistence behavior, Recovery timing, and P1/P3 transmission behavior.

## 4. Coverage And Red Evidence

`Coverage = valid_sensor_weight / intended_sensor_weight`

| Coverage | Confidence | Red vote |
|---:|---|---:|
| >=80% | High | 1.0 |
| 60-79% | Medium | 1.0 |
| 40-59% | Low | 0.5 |
| <40% | Informational only | 0.0 |

Rules:

- Coverage <60% may not independently trigger Red.
- Coverage <60% may not trigger Single-Pool Collapse Red.
- Coverage 40-59% may contribute to cross-pool Red evidence only as a 0.5 vote.
- Coverage <40% may not participate in Red evidence.

## 5. P2/P3 Boundary And Margin Roles

P2 is `Credit / Domestic Liquidity Stress`. Foreign-flow features do not belong in P2.

P2 margin role:

- Forced deleveraging / liquidation stress.
- Feature emphasis is margin-balance deterioration velocity and stress transmission.

P3 is `Volatility / FX / Global -> Taiwan Transmission`.

P3 includes:

- Foreign spot-flow velocity.
- Foreign Taiwan-index-futures positioning.
- USD/TWD.
- SOX / Nasdaq / US volatility / global shock transmission.
- JPY carry / funding unwind.
- Cross-asset disorder.

Margin double-use is intentional only when formulas differ:

- P2 margin = stress / forced deleveraging velocity.
- P7 margin = leverage level / stored fuel.

## 6. P1 x P3 Coupling Gate

Do not create an eighth additive score. Do not directly add coupling points into `PoolRisk`.

P1 x P3 coupling is a confirmation/gating layer.

Initial transmission window: 1-5 trading days.

`P1_P3_COUPLING = ON` when:

1. P3 first enters Weak or NG; and
2. within the next 1-5 trading days P1 satisfies any of:
   - `PoolRisk` rises by >=20 percentile/risk points;
   - Healthy -> Weak;
   - Weak -> NG;
   - P1 Velocity >=90th percentile.

`STRONG_COUPLING` candidate:

- P3 = NG.
- P1 = NG.
- P1 Velocity >=95th percentile.

Use coupling as Orange / Fast-Red confirmation evidence, Persistence confidence, and transient-shock discrimination. If P3 spikes NG but P1 remains Healthy and P3 mean-reverts rapidly, Persistence should absorb the event instead of mechanically escalating to Red.

## 7. G State And Action Mapping

Latest user-approved provisional action mapping:

| State | Exposure cap |
|---|---:|
| `G_GREEN` | 1.00 |
| `G_YELLOW` | 0.80 |
| `G_ORANGE` | 0.50 |
| `G_RED` | 0.00 |
| `RECOVERY_WAVE_2` | 0.65 |

This supersedes earlier discussion variants such as Green/Yellow both 1.00, Orange 0.75, Red 0.25, or separate 0%-crash-overlay implementation for this candidate.

Because Yellow changes exposure, Yellow exact trigger is execution-relevant and must be treated as a real formula, not informational text.

Yellow candidate trigger for v0.1:

Yellow = Orange is not active, and any of:

- `StressBreadth >= 0.5`.
- Any core pool P1/P2/P3 = Weak.
- Any core pool velocity >=75th percentile.
- `P7 = NG` and at least one other pool is non-Healthy.

Orange / Red trigger architecture remains based on breadth, velocity, extreme, pressure, fast, and single-pool paths, adapted to weighted `PoolRisk` and coverage-vote rules.

## 8. StressBreadth

State encoding:

- Healthy = 0
- Weak = 0.5
- NG = 1.0

P7 is half-weighted:

`StressBreadth = P1 + P2 + P3 + P4 + P5 + P6 + 0.5 * P7`

Do not replace this with the 25/15/20/12/12/8/8 design-budget score.

## 9. Recovery

Recovery must use the same P1 sensors as forward-risk logic. Do not create a separate recovery price model.

### Wave 1 Rebound

`WAVE1_REBOUND = ON` when any of:

- price rebounds >=8% from crash low;
- Close reclaims 20DMA;
- P1 Risk declines >=20 points from Red peak.

Wave 1 is a marker only. No re-entry action.

### Wave 1 Pullback

Hard conditions:

- Closing low must not be below crash low.
- Intraday may undercut crash low by up to 2% only if that same session closes back above crash low.
- During pullback P1 must not return to NG.
- P1 Velocity must remain <95th percentile.

### Wave 2 Price Confirmation

Route A - Trend Repair, all required:

- Close > 20DMA.
- 20DMA slope > 0.
- Close > Wave1 rebound high.
- Breadth50 improves by >=10 percentage points versus Wave1 pullback low.

Route B - Structure Repair, all required:

- Higher Low confirmed.
- Close breaks prior swing high, forming Higher High.
- NH/NL risk improves by >=20 percentile points.
- A/D line 20D slope > 0.

After either Route A or Route B, also require:

- `P1 Risk <= RedPeakRisk - 30`.
- `P1 state != NG`.

Then `P1_RECOVERY_CONFIRMED = ON`.

### Global Recovery Wave 2

Require all:

1. `P1_RECOVERY_CONFIRMED = ON`.
2. >=3 pools improved by >=10 risk-percentile/risk points versus their respective Red peak.
3. At least one of P1/P2/P3 upgrades state: NG -> Weak or Weak -> Healthy.
4. NG Pool Count falls by >=2 versus Red peak.
5. Pressure falls by >=40% versus Red peak.
6. Cross-Pool Fast Red = OFF.
7. Single-Pool Collapse Red = OFF.
8. Dominant Crisis Pool has velocity <90th percentile for 2 consecutive valid observations.

Then `RECOVERY_WAVE_2 = ON`, initial exposure cap = 0.65.

Do not invent additional recovery optimization in v0.1.

## 10. P1 Taiwan Exact-Model Candidate

P1 sensor architecture and formulas are implemented as a non-canonical candidate. Detailed weights remain validation candidates, not permanent Canonical parameters.

| Sensor | Weight | Formula / status | Single-Pool Collapse eligibility |
|---|---:|---|---|
| 200DMA structure | 3.0 | `0.6 * (-(Close-MA200)/ATR20) + 0.4 * (-Slope20(MA200))` | Not eligible alone when only 200DMA slope |
| 50DMA structure | 3.0 | `0.65 * (-(Close-MA50)/ATR20) + 0.35 * (-Slope10(MA50))` | Eligible |
| 20DMA / short recovery impulse | 1.5 | `Impulse20 = 0.5 * Return5D + 0.5 * ((Close-MA20)/ATR20)`; raw risk = `-Impulse20` | Not eligible alone |
| Drawdown level | 2.0 | `DD_t = Close_t / RollingHigh252 - 1`; raw risk = `-DD_t`; use rolling 252D high | Not eligible alone |
| Drawdown velocity | 2.5 | `DDVel5 = DD_t - DD_(t-5)` and `DDVel20 = DD_t - DD_(t-20)`; maintain separate PIT percentiles; combined risk = `0.65 * pct(DDVel5 risk) + 0.35 * pct(DDVel20 risk)` | Eligible |
| HH/HL + breakout failure | 1.5 | Structure break from Close below prior 20D low / lower-low; breakout failure when Close breaks prior 60D high then falls back below breakout level within 5D; approximate combination `0.6 structure break + 0.4 breakout-failure rate`; unresolved exact swing semantics marked `SPEC_GAP` | Conditional, only if exact timing sensor semantics are frozen later |
| Breadth50 | 2.0 | PIT constituents with Close > MA50 divided by valid PIT constituents; raw risk = inverse breadth | Eligible |
| Breadth200 | 1.5 | Same as Breadth50 using MA200 | Not eligible alone |
| Advance/Decline trend | 1.5 | Daily `AD = Advancers - Decliners`, cumulative AD line; risk from negative 20D AD momentum / robust dispersion-normalized deterioration | Eligible |
| New High / New Low | 1.5 | 52-week highs/lows; `NHNLRatio = (NH+1)/(NL+1)`; raw risk = `-log(NHNLRatio)` | Eligible |
| Equal-weight vs cap-weight | 1.0 | `EWRel20 = Return20(EqualWeight PIT universe) - Return20(TAIEX)`; raw risk = `-EWRel20` | Not eligible alone |
| Top5/Top10 contribution concentration | 1.0 | Return contribution concentration, not static market-cap share; candidate `Top10 absolute/positive index contribution share`; denominator must be documented | Not eligible alone |
| TSMC / major leader dependence | 1.0 | Reproducible TAIEX-vs-ex-TSMC or leader-dependence proxy from PIT-safe data; no current constituents backfill | Source/PIT blocker until PIT-safe leader set exists |
| Leader fragility | 0.5 | `LeaderBreadth = # PIT top leaders above MA50 / valid leader count`; risk = `1 - LeaderBreadth`; leader set must be PIT-safe | Not eligible alone |
| Limit-down / near-limit-down breadth | 1.0 | `StressCount = #(Return <= -9%) + 0.5 * #(-9% < Return <= -7%)`; divide by valid PIT universe count | Eligible |
| Gap / liquidity disorder | 0.5 | Candidate index gap-down `max(0, (Close_prev - Open_t)/ATR20)`; prefer breadth-aware negative-gap / volume-shock where data permit | Eligible |

P1 Velocity:

`P1V5_raw = P1Risk_t - P1Risk_(t-5)`

`P1V20_raw = P1Risk_t - P1Risk_(t-20)`

Convert each to its own PIT percentile distribution.

`P1Velocity = 0.70 * P1V5_pct + 0.30 * P1V20_pct`

P1 Acceleration ON:

- recent 5D deterioration rate > 1.5x average 5D-equivalent deterioration over preceding 20D; and
- P1V5 >=90th percentile.

P1 Single-Pool Collapse trigger candidate:

- >=3 independent eligible sensors >=95th deterioration percentile.
- P1 aggregate velocity >=99th percentile.
- >=1 eligible sensor Acceleration ON.
- Next valid observation does not materially mean-revert.

Catastrophic exception:

- >=3 eligible sensors approximately 99.5-99.9th percentile; and
- market/liquidity dysfunction evidence.

## 11. P2-P7 Formula Status

P2-P7 formulas are not finalized in this mission unless a later task supplies reproducible source-backed definitions. Carry forward as open work:

- exact raw formula per sensor;
- risk direction;
- transforms;
- exact weights;
- percentile input;
- velocity definition;
- NA handling;
- sensor-level Red eligibility;
- source/PIT contract.

Frozen from this mission: seven-pool architecture, design budgets, P2/P3 boundary, P2/P7 margin role split, weighted PoolRisk, coverage rules, percentile regime, P1 x P3 coupling, G action map, recovery rules, and P1 candidate formulas.

## 12. Deferred Adaptive Yellow/Orange Idea

New idea, explicitly deferred / not implemented / user may revisit:

Yellow and Orange exposure caps may later become normalized or adaptive based on active pools, severity, coverage, coupling, and/or breadth rather than staying fixed at 0.80 and 0.50.

Future research questions:

- Should Yellow/Orange cap depend on number of Weak/NG pools?
- Should core-pool involvement P1/P2/P3 tighten caps more than slow-pool weakness?
- Should strong P1 x P3 coupling tighten Orange dynamically?
- Should low-coverage evidence reduce action severity?
- Can action severity be normalized continuously while keeping discrete Green/Yellow/Orange/Red state labels?

Current fixed caps are provisional v0.1 implementation choices, not permanent Canonical truth.

## 13. Source/PIT Limitations

This spec is not production-grade until PIT-safe data contracts exist for the required Taiwan and external sources. Known blockers include:

- PIT Taiwan constituent/breadth history without modern-constituent backfill.
- Corporate-action-clean price convention for breadth, MA, drawdown, gap, and liquidity sensors.
- Foreign cash-market flow history and foreign Taiwan index futures positioning.
- USD/TWD, JPY carry, SOX/Nasdaq/global stress data with release/observation availability.
- Margin financing and domestic liquidity stress history.
- PIT-safe leader and TSMC dependence definitions.
- Taiwan sector/theme universe definitions and volatility normalization.
- P2-P7 exact formulas and sensor weights.
- Full daily 2017-2025 sensitivity validation where source/PIT coverage permits.

No validation result may be fabricated when data are insufficient.

## 14. Historical Sensitivity Boundary

Historical sensitivity, when later scoped, may use 2017-2025 only where source/PIT coverage permits. Emphasize event behavior, not return optimization:

- 2018 Q4.
- 2020 COVID.
- 2021/2022 transition.
- 2022 bear market.
- 2024/08 carry unwind.
- Taiwan-local sharp selloffs with limited US confirmation where identifiable.

Compare candidate behavior using Orange/Yellow lead time, Red miss rate, False Red, signal stability, Persistence behavior, Recovery timing, P1/P3 transmission behavior, and cross-year consistency. Do not optimize on Profit_Sum, NAV, CAGR, or realized PnL.

## 15. Current Disposition

TW-G v0.1 is frozen as a non-canonical candidate research spec. The code-level candidate helper coverage is sufficient for contract tests and future implementation work, but it is not a live G replacement. Canonical G remains blocked by the D93 final G source/PIT/freeze dependencies until a later mission either acquires those inputs or explicitly approves documented neutral-pillar replacement where allowed.
