# TW-G Authority + Source Closure — GPT Checkpoint

Status: `GPT_RESEARCH_CHECKPOINT__NON_CANONICAL_INGRESS`
Date: 2026-09-10
Purpose: execution-ready GPT research checkpoint for a later TW-G historical daily-ledger materialization job. This is not yet formal source certification and must be consolidated with all pending `DATA/Download` ingress before dispatch.

## 1. Authority closure

The exact Orange / Pressure / Red / Persistence engine is recovered from `MARKET_SAFETY_CRASH_RECOVERY_FRAMEWORK.md` (2026-09-05). It is inherited only where it does not conflict with later Run Two authority.

Recovered state engine:

### Orange
- Path A — Level/Breadth: `StressBreadth >= 1.5`, at least 2 non-P7 pools Weak/NG, and P1/P2/P3 participation.
- Path B — Velocity: at least 2 pools deterioration velocity >=90th percentile, with P1/P2/P3 participation.
- Path C — Single Extreme: any core-pool sensor >=99.5th deterioration percentile OR any core pool has at least 2 internal sensors >=95th deterioration percentile.

### Pressure Memory
While Orange active gate remains valid:

`Pressure_t = 0.93 * Pressure_(t-1) + 3 * max(0, StressBreadth - 1)`

Otherwise:

`Pressure_t = 0.93 * Pressure_(t-1)`

### Red
Pressure Red:
- Orange active;
- `Pressure >= 20`;
- at least 2 non-P7 active Weak/NG pools;
- P1/P2/P3 participation.

Cross-Pool Fast Red Route A:
- >=3 independent pools velocity >=95th percentile;
- >=2 pools Acceleration ON;
- P1/P2/P3 participation.

Cross-Pool Fast Red Route B:
- >=2 independent pools velocity >=99th percentile;
- P1/P2/P3 participation.

Single-Pool Collapse Red, eligible pools P1/P2/P3/P4:
- >=3 independent internal sensors >=95th deterioration percentile;
- pool aggregate velocity >=99th percentile;
- >=1 internal sensor Acceleration ON;
- next effective observation does not materially mean-revert.

Catastrophic exception:
- >=3 independent same-pool sensors approximately >=99.5th deterioration percentile;
- clear market-function/liquidity/execution dysfunction;
- persistence may be skipped.

Persistence: rapid mean reversion blocks normal Red escalation unless the next valid observation remains extreme or cross-pool transmission begins.

## 2. Mandatory authority merge

Current `MODEL/MODULE_CONTRACTS.md` overrides older conflicting values and remains authoritative for:
- `PoolRisk = 0.70 * WeightedMean + 0.30 * Top2Tail`;
- Pool states Healthy <70 / Weak 70-<90 / NG >=90;
- CoverageFactor >=60%=1.0, 40-59%=0.5, <40%=0;
- confidence High >=80%, Medium 60-79%, Low 40-59%, informational <40%;
- P7 half-weight in StressBreadth;
- caps Green 1.00 / Yellow 0.80 / Orange 0.50 / Red 0.00 / Recovery Wave 2 0.65;
- daily/weekly/monthly/quarterly PIT percentile windows and missing=`NA` rules;
- Job 1 may consume only a frozen source/PIT-reviewed daily G ledger as an exogenous condition.

Explicitly prohibited legacy resurrection:
- old `0.60 * median + 0.40 * max` pool aggregation;
- old Recovery Wave 2 `0.60-0.70` range as the execution cap.

The recovered framework contributes the Orange/Pressure/Red/Persistence engine only.

## 3. Source closure reinterpretation

Run One formal coverage P1 0%, P2 30%, P3 0%, P4 37.5%, P5/P6/P7 0% measured what that mission actually materialized/certified. It is not evidence that the underlying public historical sources are absent.

The execution target is not 53/53 sensors. Materialize the smallest defensible public-source set first, retain missing sensors as `NA`, and let the frozen CoverageFactor rules express incomplete evidence.

Prospective weight coverage below is planning guidance, not formal date-level coverage.

| Pool | Hard/public or strongly identified floor | Conditional ceiling for first materialization | Interpretation |
| --- | ---: | ---: | --- |
| P1 | `21.0/25 = 84.0%` | same | strong MVP target |
| P2 | `12.0/15 = 80.0%` | `13.0/15 = 86.7%` with SLOOS | strong MVP target |
| P3 | `16.5/20 = 82.5%` | higher if VIX term / TAIFEX OI added | strong MVP target |
| P4 | `11.1/12 = 92.5%` prospective | same | strong if release/vintage clocks validate |
| P5 | `4.0/12 = 33.3%` guaranteed public floor | `7.5/12 = 62.5%` only if PIT filing reconstruction validates | do not overstate; may remain informational |
| P6 | `6.0/8 = 75.0%` | higher with consumer/delinquency/bankruptcy additions | usable slow confirmatory pool |
| P7 | `4.5/8 = 56.25%` hard/public candidate floor | `6.0/8 = 75.0%` if market-cap/sector reconstruction validates | low-to-medium is acceptable for MVP |

No percentage becomes formal until actual daily observations are materialized and audited by date.

## 4. Execution-ready sensor source lock

### P1 — Market Structure, budget 25

LOCK FOR MVP, total weight 21.0:
- P1.1 200DMA structure 3.0
- P1.2 50DMA structure 3.0
- P1.3 20DMA recovery impulse 1.5
- P1.4 Drawdown level 2.0
- P1.5 Drawdown velocity 2.5
- P1.7 Breadth50 2.0
- P1.8 Breadth200 1.5
- P1.9 Advance/Decline trend 1.5
- P1.10 New High/New Low 1.5
- P1.11 Equal-weight vs cap-weight 1.0
- P1.15 Limit-down / near-limit-down breadth 1.0
- P1.16 Gap/liquidity disorder 0.5

Primary source class: official TWSE/TPEx daily market data plus survivorship-safe listed universe. Run Two dated listing/industry intervals may support historical membership only where their own audit status permits.

DEFER/NA FOR MVP:
- P1.6 HH/HL + breakout failure 1.5: exact swing semantics unresolved.
- P1.12 top contribution concentration 1.0.
- P1.13 TSMC/leader dependence 1.0.
- P1.14 leader fragility 0.5.

P1.12/P1.13 may be reopened after validated historical market-cap reconstruction, but they are not needed to reach MVP coverage.

### P2 — Credit / Domestic Liquidity, budget 15

LOCK FOR MVP, total weight 12.0:
- P2.1 US HY OAS 3.0: reuse the preserved Run One PIT-certified FRED panel where possible; do not assume a fresh provider download reproduces complete 2017-2025 history.
- P2.2 US Baa/Treasury spread 1.5: FRED BAA10Y route.
- P2.5 TW margin deleveraging 3.0: TWSE margin-financing history.
- P2.6 Taiwan interbank liquidity 2.5: freeze exact official interbank/call-loan series before calculation.
- P2.7 Default/delinquency 2.0: official Taiwan banking NPL/delinquency series, release-time PIT.

OPTIONAL FIRST PASS:
- P2.4 SLOOS tightening 1.0 if release-vintage timestamps are materialized defensibly.

FAIL CLOSED/NA:
- P2.3 Global funding stress 2.0 until a homogeneous historical splice is certified.

### P3 — Volatility / FX / Global-to-Taiwan Transmission, budget 20

LOCK FOR MVP, total weight 16.5:
- P3.1 Taiwan realized volatility 2.5.
- P3.2 VIX level/shock 2.0.
- P3.4 SOX shock 3.0.
- P3.5 Nasdaq shock 1.5.
- P3.6 USD/TWD velocity+vol 2.5.
- P3.7 USD/JPY carry unwind 1.5.
- P3.8 Foreign spot flow 2.0.
- P3.10 Cross-asset disorder 1.5, using only valid component observations and requiring at least two abnormal valid assets.

Source classes: official/certified TAIEX; CBOE/FRED VIX; official Nasdaq SOX/Nasdaq history or a source whose exact historical close convention is frozen; CBC/certified USD/TWD; Fed H10 or equivalent dated USD/JPY; TWSE foreign spot-flow and turnover.

OPTIONAL/DEFER:
- P3.3 Vol term structure 1.5 until exact VIX3M historical route is frozen.
- P3.9 Foreign TX futures positioning 2.0; TAIFEX older history may require formal historical-data acquisition. Do not block MVP on it.

### P4 — Inflation / Rates / Policy, budget 12

PROSPECTIVE LOCK, total weight 11.1:
- P4.1 US inflation reacceleration 2.0: ALFRED/official first-release Core CPI + Core PCE vintages.
- P4.2 US 2Y yield/velocity 2.0.
- P4.3 US 10Y real yield 1.5.
- P4.4a Realized Fed tightening 0.6.
- P4.5 Yield curve 1.0.
- P4.6 Taiwan policy rate 1.0.
- P4.7 Taiwan inflation 1.0.
- P4.8 Broad financial conditions 2.0: prefer a vintage-capable NFCI route; do not rebuild an FCI from sensors already present in P2/P3/P4.

DEFER/NA:
- P4.4b Forward policy trajectory 0.9 until historical SEP/dot release extraction is proven.

P4's 92.5% is prospective only: each slow series must still pass actual release/vintage timing tests.

### P5 — Earnings / Capex / Forward, budget 12

HARD PUBLIC FLOOR, total weight 4.0:
- P5.1 TW monthly revenue breadth 2.5 under existing conservative M+1/10 after-close -> next tradable open contract, unless actual earlier release timestamps are separately certified.
- P5.5 Export orders 1.5 using official release timing.

CONDITIONAL PUBLIC FILING RECONSTRUCTION, additional 3.5:
- P5.3 Margin breadth 1.5.
- P5.7 Capex growth 1.0.
- P5.8 FCF/Capex ROI mismatch 1.0.

These three may count only if first-release financial-statement availability can be reconstructed without later-revision leakage. Until then P5 coverage is 33.3%, informational, not 62.5%.

FAIL CLOSED/NA FOR MVP:
- P5.2 EPS revision breadth 2.0.
- P5.4 Guidance/orders 1.0.
- P5.6 Semiconductor demand/utilization 1.0.
- P5.9 Customer/financing quality 0.5.

Do not replace these commercial/structured PIT concepts with hindsight narrative proxies merely to raise coverage.

### P6 — Taiwan Real Economy, budget 8

LOCK FOR MVP, total weight 6.0:
- P6.1 Industrial production 1.5.
- P6.2 Export momentum 1.5.
- P6.3 Retail sales 1.0.
- P6.4 Unemployment 1.0.
- P6.5 Payroll/wage 1.0.

Use official release calendars and release-to-release velocity. No update is `NA` velocity, not zero velocity.

OPTIONAL/DEFER:
- P6.6 Consumer 1.0 until the exact component/frequency definition is frozen.
- P6.7 Household delinquency 0.5 if an exact household series/vintage is certified.
- P6.8 Bankruptcy/SME stress 0.5 if source continuity/taxonomy validates.

### P7 — Fragility / Valuation / Leverage / Speculation, budget 8

HARD/PUBLIC CANDIDATE FLOOR, total weight 4.5:
- P7.1 Market valuation 1.5: TWSE historical P/E/P/B route.
- P7.2 Equity risk premium 1.0: count only after exact Taiwan 10Y government-yield series/frequency alignment is frozen.
- P7.5 Margin leverage level 1.0: TWSE margin balance / same-convention total market cap.
- P7.7 IPO/speculative activity 0.5: dated listing chain plus first-20D turnover only where listing/date/price validity is complete.
- P7.9 Foreign crowding 0.5: official historical foreign shareholding route.

CONDITIONAL REOPENED RECONSTRUCTION, additional 1.5:
- P7.3 TSMC/Top10 concentration 1.0.
- P7.4 Sector concentration 0.5.

Candidate reconstruction: historical issued shares * same-date price -> PIT market cap; join dated industry intervals for sector HHI. This must pass survivorship/listing/delisting/issued-share and source-timing audits before it counts. Run One's old `IRREDUCIBLE_FAIL_CLOSED` classification is reopened, not automatically overturned.

OPTIONAL/DEFER:
- P7.8 Unprofitable-stock mania 0.5 if PIT financial-statement reconstruction validates.

FAIL CLOSED/NA FOR MVP:
- P7.6 Options/warrant speculation 1.0 until exact historical formula/source bundle is frozen.
- P7.10 Funding mismatch 0.5 until PIT financial thresholds and ownership are frozen.

## 5. Frozen available-at / PIT rules for materialization

- Taiwan exchange EOD rows on trade date T: conservative eligibility no earlier than next Taiwan tradable open unless a documented earlier publication/decision cutoff proves otherwise.
- US market daily closes and daily market-derived FRED rows: use only the latest observation definitely available before the Taiwan decision cutoff; conservative default is next Taiwan tradable open.
- Fed H10 noon/New York FX observations: next Taiwan session only under the conservative contract.
- Slow macro/statistical releases: use actual release timestamp. If only release date is defensible, first eligibility is next Taiwan tradable session after that release date.
- ALFRED/vintage-capable series: select the value/vintage that actually existed as of decision time, never today's revised historical value.
- Monthly revenue: existing Run Two conservative contract is after market close on M+1/10, earliest use next tradable open, unless a separately validated actual-release route supersedes it.
- Quarterly/annual financials: use actual filing/publication timestamp where available. A conservative statutory lag is allowed only where `DATA/DATA_CATALOG.md` explicitly permits and the chosen report-specific lag is defensible; otherwise fail closed.
- Slow-series no-update does not imply zero velocity. Preserve last valid level only according to the sensor contract; release-to-release velocity remains `NA` until a new release.
- Missing/unverified source = `NA`, never zero, never favorable-state imputation, never current-data historical backfill.

## 6. Source acceptance gate

A sensor may enter the formal daily ledger only when its materialized source proves all applicable items:

1. 2017-2025 historical coverage or explicit valid sub-intervals.
2. Source/provider/series identifier and raw/extract hash.
3. Schema and units, with version/splice notes if they changed.
4. Observation/event/publication/available-at mapping sufficient to block look-ahead.
5. Revision/vintage treatment sufficient for the sensor's frequency.
6. Anchor checks across multiple periods, including at least early history and major stress years where source data exist.
7. No 2026 strategy outcomes or future-derived alpha fields in source construction.
8. Date-level valid-weight coverage emitted after joins; source existence alone is not coverage.

If any required item fails, that sensor stays `NA` for the affected dates. Do not silently substitute another series.

## 7. Daily G ledger contract

Materialize 2017-2025 only, with sufficient pre-2017 warm-up where source history exists. Required output per decision date:
- G state / conditioning value;
- P1-P7 PoolRisk, state, valid weight, intended weight, raw coverage, CoverageFactor/confidence;
- StressBreadth;
- Pressure;
- pool V5/V20 or release-to-release velocity summaries and Acceleration flags;
- Orange route A/B/C flags;
- Pressure Red / Fast Red A / Fast Red B / Single-Pool Red / catastrophic exception flags;
- Persistence status;
- Recovery Wave 1 marker, pullback-valid flag, P1 recovery confirmation, Recovery Wave 2 flag;
- global/source/PIT confidence and explicit source-gap flags.

Forbidden inputs: alpha candidate membership, strategy return, realized PnL, MFE/MAE, first-hit/future-return labels, accepted-trade ledgers, branch results, and calendar-year identity.

## 8. Materialization success criteria

The first historical foundation is successful if:
- exact current authority merge is implemented without resurrecting superseded parameters;
- P1, P2, P3 and P4 achieve defensible date-level coverage sufficient for operational use over a substantial 2017-2025 interval;
- P5/P6/P7 are honestly represented by their actual date-level coverage rather than fabricated completion;
- low-coverage pools are automatically downweighted by existing CoverageFactor rules;
- all route/state outputs are reproducible from allowed PIT inputs;
- source/cutoff failures are explicit;
- no alpha outcomes are used to fit or select G parameters;
- no 2026 strategy outcomes are exposed;
- output stops at the historical daily G ledger and diagnostics, before any Monster50/Rapid20 conditioning or tuning.

Do not require all seven pools >=60% on all dates as a prerequisite for the first ledger. The model already contains explicit low-coverage semantics. Instead, require per-date coverage transparency and GPT review before freeze.

## 9. Current disposition

`TW_G_AUTHORITY_CLOSURE = EXECUTION_READY`

`TW_G_SOURCE_PLAN = EXECUTION_READY_WITH_FAIL_CLOSED_OPTIONALS`

`TW_G_FORMAL_DAILY_LEDGER = NOT_YET_MATERIALIZED`

Remaining work is primarily deterministic data engineering: source acquisition/reuse, PIT adapters, date-level coverage, state-engine execution, tests, and ledger production. No further broad TW-G architecture redesign is needed before the first materialization attempt.
