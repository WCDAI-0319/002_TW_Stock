# TW-G Exact Source Closure — GPT Checkpoint

Status: `GPT_RESEARCH_CHECKPOINT__NON_CANONICAL_INGRESS`
Date: 2026-09-10
Purpose: complete the GPT-owned source-discovery/PIT/formula work after `JOB1-TWG-HISTORICAL-DAILY-FOUNDATION-20260910-19` blocked on exact-source coverage. This is not a Codex dispatch.

## Completed GPT-owned work

1. Searched official/public source routes for P1-P7 MVP sensors.
2. Checked 2017-2025 historical availability where the publisher exposes it or the route explicitly states its historical start.
3. Froze provider/series/route/schema expectations for the high-value source set.
4. Froze conservative available-at/PIT rules by source class.
5. Closed P4.3 formula ambiguity with an explicit candidate formula below.
6. Built `SOURCE_ROUTE_MANIFEST.csv` plus `ANCHOR_EVIDENCE.csv`; no large bulk download was attempted from ChatGPT because bulk historical extraction belongs to local materialization.

## P4.3 ambiguity closure

User authorized GPT to complete the formula/source closure in one pass.

Freeze candidate:

`P4.3_US10Y_REAL_YIELD_RISK = 0.70 * LevelPct(DFII10) + 0.30 * V20Pct(DFII10)`

where `V20 = DFII10_t - DFII10_(t-20 US observations)` and both distributions use the existing daily PIT percentile contract independently before blending.

Reason: the recovered v0.2 authority says `Level plus V20 percentile` but omitted coefficients. A 70/30 split preserves the intended level-dominant, slower policy/real-rate semantics and avoids adding a new V5 term. This is a new GPT closure decision, not recovered legacy authority; Codex must canonicalize it explicitly before materialization.

Available-at: DFII10 observation may be used no earlier than the next Taiwan tradable open under the current conservative US-daily rule.

## High-value exact routes now identified

### P1 / Taiwan market structure
- TWSE official historical trading pages/`MI_INDEX` family: daily listed-market OHLCV/market statistics; use trade-date T only from next Taiwan tradable open.
- TPEx official historical daily closing-price route: historical OTC stock daily close data; same T+1 conservative use.
- Existing Run Two listing/industry reconstruction may support PIT membership, but industry-event audit gaps must not contaminate pure trading-presence membership. Trading presence should be clipped by observed market data/listing/termination chain.
- P1.1/.2/.3/.4/.5/.7/.8/.9/.10/.11/.15/.16 are source-materializable from daily OHLCV + PIT trading universe; P1.6 remains formula-semantic gap; P1.12-.14 remain deferred.

### P2
- P2.1 BAMLH0A0HYM2 and P2.2 BAA10Y already materialized in repo.
- P2.5: TWSE official margin-financing/margin-short history; official page states historical daily availability.
- P2.6: exact Taiwan interbank series still needs one series-selection decision; do not substitute an arbitrary money-market rate.
- P2.7: exact NPL/delinquency series/vintage still needs series-selection closure.
- P2.3 remains NA; P2.4 SLOOS optional.

### P3
- P3.1: TAIEX/Taiwan OHLCV from official exchange history; T+1 conservative use.
- P3.2: CBOE VIX historical route; latest completed US session only, then next Taiwan tradable open.
- P3.4: Nasdaq Index History `SOX` route exists with downloadable index history.
- P3.5: freeze Nasdaq shock index as **NASDAQ Composite (COMP)**, matching the recovered contract wording; Nasdaq Index History `COMP` route exists.
- P3.6: CBC official NTD/USD daily interbank closing-rate history; next Taiwan session under conservative contract.
- P3.7: Federal Reserve H.10 / FRED `DEXJPUS`, daily noon New York rate, next Taiwan session.
- P3.8: TWSE T86 foreign investor net buy/sell is available from 2012-05-02; combine with same-day TWSE market turnover using the same market scope.
- P3.9: TAIFEX institutional futures data traceable to 2008-04-07, but website only exposes past 3 years since 2012-05-01; older data requires TAIFEX Historical Data Application, so defer for MVP.
- P3.10: derived only when at least two valid component assets exist; component clocks remain independent.

### P4
- P4.2 DGS2 and P4.5 curve source already materialized.
- P4.3 DFII10 source exists in existing FRED panel; formula ambiguity closed above.
- P4.8: FRED/Chicago Fed `NFCI`, weekly ending Friday, history begins 1971; use only after publication/update availability, not week-end label alone. Because NFCI can revise, historical formal use should prefer a vintage-capable capture or conservative archived-release treatment; until then it remains PIT pending rather than silently treated as immutable.
- P4.1 Core CPI/Core PCE: ALFRED/vintage route required for first-release values.
- P4.4a target upper bound, P4.6 Taiwan policy rate, P4.7 Taiwan CPI: official release/event timestamps required.
- P4.4b remains NA.

### P5
- P5.1 MOPS/company monthly revenue remains acquirable but company-level release/PIT universe is not yet bulk-materialized; keep conditional.
- P5.5 MOEA official export-order releases expose publication date/time and downloadable historical tables; use actual release timestamp/date and next Taiwan tradable session if only date is defensible.
- P5.2/.4/.6/.9 remain commercial/structured-source gaps; P5.3/.7/.8 remain filing-PIT reconstruction work.

### P6
- P6.1 MOEA official industrial-production historical monthly reports exist.
- P6.2 official Taiwan export statistics route required; release timestamp/date PIT.
- P6.3 official MOEA retail/food-service sales releases; release timestamp/date PIT.
- P6.4/.5 official Taiwan labor/unemployment and payroll/wage statistics; release timestamp/date PIT.
- P6.6-.8 remain optional/deferred until exact series definitions are frozen.

### P7
- P7.1 TWSE daily P/E/P/B/dividend-yield history is available since 2005-09-01. TWSE explicitly states it uses the most recently MOPS-filed financials and does not back-calculate later information; this is unusually strong PIT behavior for valuation history.
- P7.5 can use TWSE margin balance + same-convention market-cap denominator after denominator materialization.
- P7.7 can use dated listing chain + first-20D turnover where trading presence is complete.
- P7.3/.4 remain reopened candidates only: Run Two has 440 post-2017 listing entries with no missing listing date/initial industry, but the industry-event audit still has incomplete official closure in several TWSE/TPEx years. Do not count P7.4 formal coverage until those residual classification intervals are valid for the exact date.
- P7.2 requires exact Taiwan 10Y government-yield series selection; P7.9 requires a validated historical foreign-shareholding extract; P7.6/.10 remain NA.

## PIT / available-at rules

- Taiwan exchange EOD T: earliest next Taiwan tradable open.
- US market/index daily close: latest completed US session known before Taiwan cutoff; conservative implementation next Taiwan tradable open.
- Fed H.10 FX: next Taiwan session.
- FRED daily market-derived series: conservative next Taiwan session; preserve source/series identity and provider revision notes.
- Slow macro: actual release timestamp. If only release date is defensible, next Taiwan tradable session after release date.
- ALFRED/vintage data: select the vintage that existed at decision time.
- Weekly NFCI: publication/update availability, not the Friday observation label alone; revision risk explicit.
- MOPS/company releases: actual company filing/release time where available; otherwise existing conservative statutory/revenue rules only.
- Missing source/timing = NA; never zero, favorable fill, or current-history backfill.

## What is still not solved by GPT-only browsing

Bulk raw bytes and hashes for 2017-2025 must still be acquired/materialized locally for TWSE/TPEx/Nasdaq/CBOE/CBC/MOEA/DGBAS routes. Exact P2.6, P2.7, P7.2 and P7.9 series selection also remains open because the current source review did not establish a single unambiguous official series with complete vintage semantics. Those four must stay NA rather than being guessed.

## Expected impact if local materialization succeeds

The immediate high-value path is P1 + P3 + P4.3 + P5.5 + P6. P1 and P3 alone should move the foundation from `all formal G = NA` toward operational coverage without relying on P5/P7 difficult company-level panels. This expectation is planning guidance only; formal coverage remains date-level output from the local pipeline.
