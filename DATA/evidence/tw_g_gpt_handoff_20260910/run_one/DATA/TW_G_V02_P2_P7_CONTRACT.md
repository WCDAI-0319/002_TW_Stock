# TW-G v0.2 P2-P7 Contract And PIT Closure

Date: 2026-09-06

Status: `NON_CANONICAL_G_PARAMETER_CANDIDATE`
Canonical status: not promoted to top-level `MODEL/*.yaml`.
Implementation status: planning/documentation only; no production code or runtime behavior changed.
Backtest status: not backtested; no 2017-2025 robustness validation was run.
Performance status: no official NAV, Profit_Sum, CAGR, MDD, or release-grade performance claim.
Data boundary: no 2026 fitting or validation rows may be used.

This document supersedes `DATA/TW_G_V01_MARKET_SAFETY_SPEC.md` only for the TW-G formula-design layer listed here: P2-P7 exact contracts, CoverageFactor-adjusted StressBreadth, P4 Forward Policy Trajectory, explicit Red evidence terminology, and the PIT source coverage matrix. The v0.1 frozen architecture remains intact unless this document explicitly updates it.

## Preserved v0.1 Core

Do not reopen these without a later explicit mission:

- Seven pools P1-P7.
- Design budgets: P1 25, P2 15, P3 20, P4 12, P5 12, P6 8, P7 8.
- `WeightedMean = sum(w_i * Risk_i) / sum(w_i)` over valid sensors.
- `Top2Tail` selects the two highest `Risk_i` values and applies original sensor weights.
- `PoolRisk = 0.70 * WeightedMean + 0.30 * Top2Tail`.
- PIT percentile regime: daily 1260/min252, weekly 260/min52, monthly 60/min24, quarterly 20/min16, with expanding warm-up.
- Coverage categories: >=80 High, 60-79 Medium, 40-59 Low, <40 informational.
- P2/P3 boundary: foreign-flow and foreign futures features belong to P3, not P2.
- P2/P7 margin split: P2 margin deleveraging velocity is forced-liquidation stress; P7 margin level is stored leverage fuel.
- P1 x P3 coupling gate.
- G caps: Green 1.00, Yellow 0.80, Orange 0.50, Red 0.00, Recovery Wave 2 0.65.
- Recovery Wave1/Wave2 rules.
- P1 exact-model candidate contracts.

## Formula Design Closure Decision

Formula design closes for v0.2 as:

- P2 exact contract: freeze candidate.
- P3 exact contract: freeze candidate.
- P4 exact contract: freeze candidate after Forward Policy Trajectory addition.
- P5 exact contract: formula freeze, source coverage pending.
- P6 exact contract: freeze candidate.
- P7 exact contract: formula freeze, PIT reconstruction pending.
- Coverage-adjusted StressBreadth: frozen.
- Fast-Red evidence terminology: frozen.
- PIT source coverage matrix: design frozen.

Next phase is:

`SOURCE_CERTIFICATION -> PIT_PANEL_MATERIALIZATION -> 2017-2025 ROBUSTNESS_VALIDATION`

Deferred only:

- Adaptive or normalized Yellow/Orange caps based on pool severity, coverage, coupling, or breadth. This remains a future idea, not implemented.

## Coverage-Adjusted StressBreadth

This supersedes the unadjusted v0.1 StressBreadth for TW-G v0.2.

`CoverageFactor = 1.0 if coverage >= 60%`

`CoverageFactor = 0.5 if 40% <= coverage < 60%`

`CoverageFactor = 0.0 if coverage < 40%`

StateScore:

- Healthy = 0.0
- Weak = 0.5
- NG = 1.0

For P1-P6:

`PoolStressContribution = StateScore * CoverageFactor`

For P7:

`P7StressContribution = 0.5 * StateScore * CoverageFactor`

Final:

`StressBreadth = sum(P1..P6 adjusted contributions) + P7 adjusted contribution`

Reason: low-coverage pools must not contribute full stress or inflate Pressure/Red pathways. Coverage <40 remains informational and contributes 0.0 to StressBreadth.

## P4 Forward Policy Trajectory

P4 total design budget remains 12.0.

The prior Fed-stance budget 1.5 is split into:

- P4.4a Realized Policy Tightening, weight 0.6.
- P4.4b Forward Policy Trajectory, weight 0.9.

Realized Policy Tightening:

`RealizedFed = 0.70 * delta63D(TargetUpperBound) + 0.30 * delta21D(TargetUpperBound)`

Forward Policy Trajectory preferred PIT source hierarchy:

1. Fed SEP median policy-rate projection.
2. Dot-plot / policy-projection changes.
3. Structured statement-derived policy-path shift only if a reproducible source contract exists.
4. Fed-funds futures implied path only after later source certification.

Candidate raw contract:

`ForwardPolicyShift = ExpectedPolicyRate_12M_current_release - ExpectedPolicyRate_12M_previous_release`

Risk direction: larger upward revision is higher risk.

Velocity: release-to-release change percentile.

PIT rule: use only after actual release timestamp; do not use later revision/backfill; no new release means velocity is NA, not zero.

Final P4 budget:

| Sensor | Weight |
|---|---:|
| US inflation reacceleration | 2.0 |
| US 2Y yield/velocity | 2.0 |
| US 10Y real yield | 1.5 |
| Realized Fed tightening | 0.6 |
| Forward policy trajectory | 0.9 |
| Yield curve | 1.0 |
| Taiwan policy rate | 1.0 |
| Taiwan inflation | 1.0 |
| Broad financial conditions | 2.0 |
| Total | 12.0 |

## Red Evidence Terminology

The ambiguous phrase `Red eligible` is replaced by three explicit fields:

- `FAST_RED_EVIDENCE_ELIGIBLE`
- `SINGLE_SENSOR_DIRECT_RED`
- `CATASTROPHIC_POOL_EVIDENCE`

Semantics:

- `FAST_RED_EVIDENCE_ELIGIBLE` means the sensor may contribute to velocity, internal-collapse, or cross-pool Fast-Red evidence.
- `SINGLE_SENSOR_DIRECT_RED` is `NO` for all TW-G v0.2 sensors unless a later explicit rule is separately approved.
- `CATASTROPHIC_POOL_EVIDENCE` means the sensor may participate as one component of a catastrophic pool exception; it never means a single sensor directly triggers Red.

Single-pool collapse still requires the frozen multi-sensor aggregate, velocity, acceleration, and persistence conditions, except the already-defined catastrophic multi-sensor plus market dysfunction exception.

## P2 Exact Contract

Role: Credit / Domestic Liquidity Stress.

Budget: 15.0.

Foreign-flow features do not belong in P2.

| Sensor | Weight | Contract |
|---|---:|---|
| US HY OAS | 3.0 | HY_OAS level; higher is riskier; level percentile plus V5 and V20 deterioration percentiles. |
| US Baa/Treasury spread | 1.5 | BAA10Y spread; higher is riskier. |
| Global funding stress | 2.0 | 0.60 short-term funding-spread stress plus 0.40 5D deterioration; regime splice must be explicit or NA. |
| SLOOS tightening | 1.0 | Mean net tightening for large/mid C&I and small C&I; release-to-release velocity. |
| TW margin deleveraging | 3.0 | D5 = -delta5 log(MarginBalance); D20 = -delta20 log(MarginBalance); raw = 0.70*D5 + 0.30*D20. |
| Taiwan interbank liquidity | 2.5 | Raw = 0.60*(InterbankRate - median60D) + 0.40*delta5(InterbankRate). |
| Default/delinquency | 2.0 | Raw = 0.60*delta12M(NPL_or_DelinquencyRatio) + 0.40*delta3M(...). |

## P3 Exact Contract

Role: Volatility / FX / Global to Taiwan Transmission.

Budget: 20.0.

| Sensor | Weight | Contract |
|---|---:|---|
| Taiwan realized volatility | 2.5 | RV20 = std(TAIEX daily returns,20)*sqrt(252); level and deterioration percentile. |
| VIX level/shock | 2.0 | Risk = 0.65*VIX level percentile + 0.35*V5 percentile. |
| Vol term structure | 1.5 | VIX_short / VIX_3M; backwardation raises risk. |
| SOX shock | 3.0 | Latest US session before Taiwan cutoff; SOXShock = 0.70*SOX1 + 0.30*SOX5. |
| Nasdaq shock | 1.5 | Same 1D/5D downside-shock structure as SOX. |
| USD/TWD velocity+vol | 2.5 | 0.60*FXMove5 + 0.40*FXVol20; depreciation plus foreign selling is confirmation. |
| USD/JPY carry unwind | 1.5 | CarryRaw = 0.65*JPYShock1 + 0.35*JPYShock5. |
| Foreign spot flow | 2.0 | FlowRatio = ForeignNetBuySell / TWMarketTurnover; raw = 0.70*Flow5 + 0.30*Flow20. |
| Foreign TX futures positioning | 2.0 | ForeignNetOI / TotalTXOpenInterest; stress is negative net-ratio direction, level plus delta5 percentile. |
| Cross-asset disorder | 1.5 | RMS abnormal shock across SOX, Nasdaq, USDTWD, USDJPY, and US2Y; require at least two abnormal assets. |

## P4 Exact Contract

Role: Inflation / Rates / Policy.

Budget: 12.0.

| Sensor | Weight | Contract |
|---|---:|---|
| US inflation reacceleration | 2.0 | 0.60*CorePCEAccel + 0.40*CPIAccel, release-time PIT only. |
| US 2Y yield/velocity | 2.0 | 0.50 LevelPct + 0.35 V20Pct + 0.15 V5Pct. |
| US 10Y real yield | 1.5 | Level plus V20 percentile. |
| Realized Fed tightening | 0.6 | 0.70*delta63D(TargetUpperBound) + 0.30*delta21D(TargetUpperBound). |
| Forward policy trajectory | 0.9 | ExpectedPolicyRate_12M_current_release minus previous release. |
| Yield curve | 1.0 | Curve = US10Y - US2Y; risk = -Curve; no recession hindsight. |
| Taiwan policy rate | 1.0 | 0.70*delta63D + 0.30*delta21D; no update means velocity NA. |
| Taiwan inflation | 1.0 | 3M annualized inflation minus 12M inflation, release-time PIT. |
| Broad financial conditions | 2.0 | External broad financial-condition index level; do not rebuild from already-used sensors. |

## P5 Exact Contract

Role: Earnings / Capex / Forward.

Budget: 12.0.

P5 is confirmatory by default. Formula freeze may proceed where source coverage remains pending, but unavailable historical feeds must stay NA/SOURCE_MISSING rather than fabricated.

| Sensor | Weight | Contract |
|---|---:|---|
| TW monthly revenue breadth | 2.5 | 0.60*pct_companies_positive_YoY + 0.40*pct_companies_accelerating_YoY; risk is inverse. |
| EPS revision breadth | 2.0 | Upward revisions minus downward revisions divided by valid covered firms; risk is negative breadth. |
| Margin breadth | 1.5 | Share of valid companies with operating margin improving QoQ; financials only after release. |
| Guidance/orders | 1.0 | Positive guidance minus negative guidance divided by valid guidance count. |
| Export orders | 1.5 | Growth plus acceleration contract; risk is negative of growth/acceleration. |
| Semiconductor demand/utilization | 1.0 | 0.50 utilization change plus 0.50 shipment/order growth after reproducible source contract. |
| Capex growth | 1.0 | TTM_Capex / lag12M_TTM_Capex - 1; not automatically bullish or bearish alone. |
| FCF/Capex ROI mismatch | 1.0 | CapexGrowthPct - FCFGrowthPct_or_OperatingCashGrowthPct. |
| Customer/financing quality | 0.5 | Structured disclosure-derived concentration, vendor financing, or funding mismatch only. |

## P6 Exact Contract

Role: Real Economy.

Budget: 8.0.

P6 is slow/confirmatory by default.

| Sensor | Weight | Contract |
|---|---:|---|
| Industrial production | 1.5 | Risk = negative of 0.60*YoY_IP + 0.40*delta1M_YoY_IP. |
| Export momentum | 1.5 | Risk = negative of 0.60*ExportYoY + 0.40*delta1M_ExportYoY. |
| Retail sales | 1.0 | Risk = negative of 0.70*RetailYoY + 0.30*acceleration. |
| Unemployment | 1.0 | 0.60*UnemploymentRate + 0.40*delta3M(UnemploymentRate). |
| Payroll/wage | 1.0 | Risk = negative of 0.50*EmploymentGrowth + 0.50*RealWageGrowth. |
| Consumer | 1.0 | Risk = negative of 0.60*ConsumptionGrowth + 0.40*ConsumerConfidenceChange. |
| Household delinquency | 0.5 | 0.60*delta12M(delinquency) + 0.40*delta3M. |
| Bankruptcy/SME stress | 0.5 | 0.60*BankruptcyYoY + 0.40*acceleration. |

## P7 Exact Contract

Role: Fragility / Valuation / Leverage / Speculation.

Budget: 8.0.

P7 remains half-weighted in StressBreadth. P7 is fragility fuel, not crash timing.

| Sensor | Weight | Contract |
|---|---:|---|
| Market valuation | 1.5 | 0.60*MarketPE_pct + 0.40*MarketPB_pct using PIT-safe TWSE valuation behavior. |
| Equity risk premium | 1.0 | EarningsYield = 1/MarketPE; ERP = EarningsYield - TW10YGovYield; risk = -ERP. |
| TSMC/Top10 concentration | 1.0 | Top10 PIT market cap / TotalMarketCap; no current-constituent backfill. |
| Sector concentration | 0.5 | SectorHHI = sum(sector market-cap share^2) using PIT taxonomy. |
| Margin leverage level | 1.0 | MarginBalance / TotalMarketCap; distinct from P2 deleveraging velocity. |
| Options/warrant speculation | 1.0 | 0.60*(TXO volume/TX futures volume) + 0.40 short-dated/high-turnover speculation ratio. |
| IPO/speculative activity | 0.5 | 0.50*IPO_count_60D + 0.50*median_first20D_turnover_of_new_listings. |
| Unprofitable-stock mania | 0.5 | Market-cap share of firms with TTM EPS<0 and 60D return in top decile, using PIT financials. |
| Foreign crowding | 0.5 | Market-cap-weighted foreign ownership percentile; optional Top10 concentration only with PIT source. |
| Funding mismatch | 0.5 | Market-cap share of firms with negative FCF, high net debt, and high capex; thresholds require source support. |

## PIT Source Coverage Matrix

The durable matrices are:

- `DATA/derived/TW_G_V02_P2_P7_CONTRACT/sensor_contract_matrix.csv`
- `DATA/derived/TW_G_V02_P2_P7_CONTRACT/source_pit_coverage_matrix.csv`
- `DATA/derived/TW_G_V02_P2_P7_CONTRACT/red_evidence_eligibility_matrix.csv`

Readiness classes:

- `A_STRONG_SOURCE_CANDIDATE`
- `B_SOURCE_AVAILABLE_PIT_CERT_PENDING`
- `C_HISTORICAL_RECONSTRUCTION_DIFFICULT`
- `D_SOURCE_MISSING_OR_COMMERCIAL_FEED_LIKELY`

High-level readiness:

- P2: high, with global funding splice and default/delinquency source definitions still needing certification.
- P3: high, with foreign flow, foreign futures, and FX release/decision cutoff rules requiring source certification.
- P4: high after Forward Policy Trajectory source contract certification.
- P5: formula-ready but highest source-coverage risk.
- P6: high.
- P7: formula-ready but PIT universe/taxonomy reconstruction heavy.

Do not claim a source is PIT-certified merely because a public website exists.

## Boundaries

- No production code changed.
- No tests changed.
- No runtime behavior changed.
- No historical replay/backtest was run.
- No 2017-2025 robustness execution was run.
- No external data was ingested or materialized.
- No Canonical `MODEL/*.yaml` promotion.
- No performance optimization or Profit_Sum/NAV/CAGR/MDD claim.
- No 2026 fitting or validation rows.

## Current Disposition

TW-G v0.2 closes formula design for P2-P7 and source/PIT planning. It is still not a live G replacement. The next required phase is source certification, then PIT panel materialization, then 2017-2025 robustness validation.
