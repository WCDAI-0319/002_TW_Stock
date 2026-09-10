# TW-G Authority + Source Closure — GPT Checkpoint

Status: `GPT_RESEARCH_CHECKPOINT__NON_CANONICAL_INGRESS`
Date: 2026-09-10
Purpose: preserve the source/authority closure needed before a later TW-G historical daily-ledger Codex job. This file is not a formal source certification and must be consolidated with other Download material before dispatch.

## 1. Authority closure result

The previously missing exact Orange / Pressure / Red engine authority has been recovered from the user File Library artifact `MARKET_SAFETY_CRASH_RECOVERY_FRAMEWORK.md` (2026-09-05, Reproducible Specification v1.1).

Recovered exact engine:

### Orange
Path A — Level/Breadth:
- `StressBreadth >= 1.5`
- at least 2 non-P7 pools are Weak or NG
- at least one of P1/P2/P3 participates

Path B — Velocity:
- at least 2 pools have deterioration velocity >=90th percentile
- at least one of P1/P2/P3 participates

Path C — Single Extreme:
- any core-pool sensor >=99.5th deterioration percentile
- OR any core pool has at least 2 internal sensors >=95th deterioration percentile

### Pressure Memory
While Orange active gate remains valid:
`Pressure_t = 0.93 * Pressure_(t-1) + 3 * max(0, StressBreadth - 1)`

Otherwise:
`Pressure_t = 0.93 * Pressure_(t-1)`

### Pressure Red
- Orange active
- `Pressure >= 20`
- at least 2 non-P7 active Weak/NG pools
- at least one of P1/P2/P3 participates

### Cross-Pool Fast Red
Route A:
- >=3 independent pools velocity >=95th percentile
- >=2 pools Acceleration ON
- P1/P2/P3 participation

Route B:
- >=2 independent pools velocity >=99th percentile
- P1/P2/P3 participation

### Single-Pool Collapse Red
Eligible pools: P1/P2/P3/P4.
Normal path:
- >=3 independent sensors in same pool >=95th deterioration percentile
- pool aggregate velocity >=99th percentile
- >=1 internal sensor Acceleration ON
- next effective observation does not materially mean-revert

Catastrophic exception:
- >=3 independent same-pool sensors approximately >=99.5th deterioration percentile
- clear market-function/liquidity/execution dysfunction
- persistence may be skipped

Persistence rule:
- rapid mean reversion blocks normal escalation unless the next valid observation remains extreme or cross-pool transmission starts.

## 2. Authority merge / conflict resolution

The recovered 2026-09-05 framework also contains older parameters that are superseded by later Run Two authority. Do NOT resurrect them.

Current Run Two / `MODEL/MODULE_CONTRACTS.md` remains authoritative for:
- `PoolRisk = 0.70 * WeightedMean + 0.30 * Top2Tail`
- Pool states Healthy <70 / Weak 70-<90 / NG >=90
- CoverageFactor: >=60%=1.0, 40-59%=0.5, <40%=0
- P7 half-weight in StressBreadth
- caps: Green 1.00 / Yellow 0.80 / Orange 0.50 / Red 0.00 / Recovery Wave 2 0.65
- daily/weekly/monthly/quarterly PIT percentile windows and missing=NA rules

Therefore specifically superseded and prohibited:
- old `0.60 * median + 0.40 * max` pool aggregation
- old Recovery Wave 2 range `0.60-0.70` as an execution cap; use current `0.65`

Recovered artifact supplies the exact Orange/Pressure/Red/Persistence state-transition engine only where it does not conflict with later authority.

## 3. Source closure reinterpretation

Run One formal coverage (P1 0%, P2 30%, P3 0%, P4 37.5%, P5/P6/P7 0%) reflected the limited set actually materialized/certified in that mission. It must not be interpreted as proof that the underlying public historical sources do not exist.

Fresh source review identifies enough public/official historical source routes for a minimum viable 2017-2025 TW-G reconstruction in most pools. The estimates below are prospective WEIGHT coverage only, not date-level certification.

| Pool | Prospective source-identifiable weight coverage | Disposition before materialization | Main remaining gap |
| --- | ---: | --- | --- |
| P1 | `>= ~80%` | `SOURCE_IDENTIFIED__MATERIALIZATION_REQUIRED` | full TWSE+TPEx survivorship-safe daily universe/breadth chain; HH/HL exact semantic gap |
| P2 | `~86.7%` | `SOURCE_IDENTIFIED__MATERIALIZATION_REQUIRED` | global funding-stress splice may stay NA |
| P3 | `>=82.5%` | `SOURCE_IDENTIFIED__MATERIALIZATION_REQUIRED` | foreign TX futures history requires TAIFEX historical application for older dates; cross-asset disorder exact source bundle can stay NA initially |
| P4 | `>=75% conservative` | `SOURCE_IDENTIFIED__MATERIALIZATION_REQUIRED` | forward-policy trajectory exact PIT source; some slow-vintage handling |
| P5 | `~62.5% minimum viable` | `SOURCE_IDENTIFIED__TIGHT_COVERAGE__MATERIALIZATION_REQUIRED` | EPS revisions/guidance/semi-utilization/customer-quality feeds may remain NA; this pool needs the strictest date-level coverage audit |
| P6 | `>=75%` | `SOURCE_IDENTIFIED__MATERIALIZATION_REQUIRED` | exact consumer-series freeze and optional delinquency/bankruptcy feeds |
| P7 | `>=62.5% candidate` | `OLD_IRREDUCIBLE_STATUS_REOPENED__MATERIALIZATION_REQUIRED` | sector/listing interval completeness; ERP exact source; options/warrant speculation/funding mismatch may stay NA |

Do not promote any percentage above to formal coverage until the actual daily ledger is materialized and audited by date.

## 4. Important reopened P7 conclusion

Run One classified P7.3 Top10/TSMC concentration and P7.4 sector concentration as irreducible because a PIT top10 / sector universe was not available in that environment. That disposition is now reopened.

Official TWSE routes identified:
- Foreign & Mainland Investors' Trading and Shareholding (`MI_QFIIS`) is available historically since 2004-02-11 and provides historical shareholding data; use its issued-share/shareholding fields where exposed by the downloadable historical table.
- TWSE daily P/E, dividend yield and P/B is available since 2005-09-01 and explicitly uses the then-most-recent MOPS-filed financials rather than back-calculating later information.
- TWSE daily margin transactions are available since 2001-01-01.
- Run Two already contains dated 2017-2025 industry/listing reconstruction artifacts.

Candidate reconstruction:
- daily stock market cap = historical issued shares * same-date price
- P7.3 = TSMC / Top10 market-cap concentration from PIT daily market-cap universe
- P7.4 = sector concentration by joining same-date market caps to dated industry intervals
- P7.9 = foreign crowding from historical foreign holding ratios

These are candidate source routes, not yet a formal certification. Historical industry/listing residuals must remain fail-closed where unresolved.

## 5. Other official/public source routes confirmed

Taiwan:
- TWSE margin financing / margin-short balance: historical since 2001-01-01.
- TWSE foreign-shareholding historical pages: since 2004-02-11.
- TWSE daily valuation P/E/P/B/dividend yield: since 2005-09-01.
- TAIFEX major institutional futures data: traceable to 2008-04-07; web interface only exposes the past 3 years for older requests, but TAIFEX provides a Historical Data Application route.
- Central Bank of the ROC: official 2017 NTD/USD daily interbank closing-rate history exists.
- MOEA Department of Statistics: official release calendars/statistical releases cover export orders, industrial production and wholesale/retail/food-service sales; use actual release timing, not period end.
- MOPS / Taiwan official filings can support public PIT subsets of monthly revenue and financial-statement-derived P5 measures under the existing conservative availability contract.

US/global public routes already identified/recoverable include FRED/ALFRED yield, credit-spread, inflation-vintage and market-index series, plus official/recognized volatility-index routes. All must retain Taiwan decision-cutoff alignment.

## 6. Sensors allowed to remain NA in minimum viable foundation

A public-source MVP does not need to fabricate every original sensor. Candidate fail-closed/NA sensors include, until separately sourced:
- P2 global funding splice if homogeneous PIT history cannot be certified
- P5 contemporaneous analyst EPS revision breadth
- P5 structured historical guidance/order-disclosure feed beyond official macro/export-order proxies
- P5 semiconductor utilization/demand commercial feed
- P5 customer/financing quality feed
- P7 options/warrant speculation if a stable exact historical definition/source is not frozen
- P7 funding mismatch
- any sensor with unresolved formula semantics or unavailable-at proof

Missing remains `NA`, never zero, never current-data backfill.

## 7. Next materialization gate

The next Codex job should be a bounded `TW-G HISTORICAL DAILY FOUNDATION` job, not alpha tuning.

Required execution scope:
1. Phase 0 consolidate/consume all Download ingress, including the CA-censored research gate and this checkpoint.
2. Canonicalize the recovered authority merge before implementation.
3. Acquire/materialize only source routes needed to cross defensible coverage first; do not chase optional commercial sensors before MVP coverage is known.
4. Build PIT-safe 2017-2025 sensor observations and available_at rules.
5. Build daily pool risks/states/coverage using CURRENT 0.70/0.30 aggregation and CoverageFactor rules.
6. Implement exact Yellow/Orange/Pressure/Red/Persistence/Recovery state engine under current caps.
7. Emit the required daily ledger and per-date/per-pool coverage audit.
8. Guard against alpha outcomes, PnL, MFE/MAE, future labels, year identity and later revised/backfilled classifications as G inputs.
9. Report source failures explicitly; no silent substitution.
10. STOP for GPT review before any Monster50 D23 or G-conditioned alpha research.

## 8. Current conclusion

`TW_G_AUTHORITY_CLOSURE = SUBSTANTIALLY_CLOSED`

`TW_G_SOURCE_DISCOVERY = SUFFICIENT_FOR_BOUNDED_MATERIALIZATION_ATTEMPT`

`TW_G_FORMAL_DAILY_LEDGER = NOT_YET_MATERIALIZED`

The main remaining uncertainty has shifted from model-design authority to execution/data engineering: date-level source acquisition, PIT alignment, actual weighted coverage and residual-source failures.
