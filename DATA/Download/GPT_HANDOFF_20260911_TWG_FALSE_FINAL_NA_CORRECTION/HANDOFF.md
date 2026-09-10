# GPT Handoff — TW-G False Final-NA Correction

Status: SOURCE_RESEARCH_COMPLETE_READY_FOR_CODEX
Task: JOB1-TWG-FALSE-FINAL-NA-CORRECTION-20260911-22

## Purpose
Correct the prior all-pool closure where verified official historical routes were incorrectly collapsed into `FINAL_NA_PUBLIC_SOURCE_UNAVAILABLE_OR_NOT_PIT_SAFE` merely because acquisition/materialization was incomplete. Do not redesign or tune TW-G. Reuse existing certified/raw material wherever possible and finish the still-feasible sources.

## Classification rule — mandatory
Do not call a verified official historical source `FINAL_NA...UNAVAILABLE` just because one acquisition method rate-limited, returned 403, or was not completed in the prior run.

Allowed terminal meanings for this correction:
- `PIT_CERTIFIED_MATERIALIZED`: exact source/formula/timing successfully materialized.
- `ACQUISITION_BLOCKED`: official historical source and required data are verified to exist, but reproducible acquisition is blocked after reasonable throttled/cached/alternate-route attempts.
- `SOURCE_READY_FORMULA_OR_DEPENDENCY_BLOCKED`: source exists, but exact formula/denominator/dependency is not frozen; do not invent it.
- `TRUE_FINAL_NA_SOURCE_UNAVAILABLE_OR_NOT_PIT_SAFE`: only when the required historical source/vintage genuinely cannot be obtained or is inherently not PIT-safe.

HTTP 403 by itself is never proof that the historical source is unavailable.

## High-confidence corrections

### P1 — prior blanket zero was over-broad
`MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml` shows P1.1-P1.5 are index-level transforms, not constituent-breadth formulas:
- P1.1 weight 3.0: `0.60*(-(Close-MA200)/ATR20)+0.40*(-Slope20(MA200))`
- P1.2 weight 3.0: `0.65*(-(Close-MA50)/ATR20)+0.35*(-Slope10(MA50))`
- P1.3 weight 1.5: `-(0.50*Return5D+0.50*((Close-MA20)/ATR20))`
- P1.4 weight 2.0: `-(Close/RollingHigh252-1)`
- P1.5 weight 2.5: `0.65*pct(DD_t-DD_t-5)+0.35*pct(DD_t-DD_t-20)`
- P1.16 weight 0.5: `max(0,(Close_prev-Open_t)/ATR20)`.

The existing round-2 source package already materialized official 2017-2025 TAIEX/FMTQIK data for P3.1. Inspect/reuse its raw schema and hashes first. P1.1-P1.5 must be evaluated independently of constituent-universe availability. If the existing official index payload lacks H/L fields needed for ATR20, obtain an official TWSE index OHLC route before blocking those specific formulas. Do not use a constituent survivorship-chain blocker against index-only sensors. P1.7-P1.11/P1.15 may still require constituent history. P1.6/P1.12-P1.14 retain genuine formula/dependency gaps unless separately closed.

### P2.5 — TW margin deleveraging
Frozen formula: `0.70*(-delta5 log(MarginBalance))+0.30*(-delta20 log(MarginBalance))`, weight 3.0.
Official TWSE page states history available since 2001/1/1 and provides Download CSV:
- https://wwwc.twse.com.tw/en/trading/margin/mi-margn.html
Prior result (72 valid then 2,122 HTTP403) is an acquisition/rate-limit problem, not source unavailability. Retry with throttling, persistent cache, backoff, monthly/date batching where supported, and `www`/`wwwc` official host variants. Never burst 2,194 uncached requests. If still blocked, classify `ACQUISITION_BLOCKED` with exact attempts/counts.

### P3.3 — VIX term structure
Frozen formula: `VIX_short / VIX_3M`, weight 1.5, daily, V5.
Official/CBOE-sourced FRED series `VXVCLS` is daily close with history from 2007-12-04:
- https://fred.stlouisfed.org/series/VXVCLS
Reuse existing materialized VIX P3.2 and materialize P3.3 with VXVCLS under the same conservative next-Taiwan-session timing. No need to leave P3.3 source-unavailable.

### P3.8 — foreign spot flow
Frozen formula: `FlowRatio=ForeignNetBuySell/TWMarketTurnover; 0.70*(-sum5 FlowRatio)+0.30*(-sum20 FlowRatio)`, weight 2.0.
TWSE T86 public history exists since 2012/05/02 and offers Download CSV:
- https://www.twse.com.tw/en/trading/foreign/t86.html
- alternate official host: https://wwwc.twse.com.tw/en/trading/foreign/t86.html
Reuse the already materialized FMTQIK turnover denominator. Use throttling/cache/backoff/alternate host for T86. If exact same-scope denominator alignment fails after acquisition, state the exact dependency mismatch; do not call the numerator source unavailable.

### P4.4a — realized Fed tightening
Frozen formula: `0.70*delta63D(TargetUpperBound)+0.30*delta21D(TargetUpperBound)`, weight 0.6.
Federal Reserve official historical target-range table covers 2017-2025 changes:
- https://www.federalreserve.gov/monetarypolicy/openmarket.htm
Use effective dates conservatively under existing TW-G available-at rules. Materialize unless an exact unresolved semantic conflict is found.

### P4.6 — Taiwan policy rate
Frozen formula: `0.70*delta63D+0.30*delta21D`, weight 1.0.
CBC official Discount Rate history gives effective dates/rates:
- https://www.cbc.gov.tw/en/lp-695-2-3-20.html
Materialize with event/effective-date timing; no current-value backfill.

### P4.7 — Taiwan inflation
Frozen formula: `3M annualized inflation - 12M inflation`, weight 1.0.
DGBAS historical price-release pages include actual monthly CPI values, attachments and post dates. Example proving 2017 historical release evidence:
- https://eng.stat.gov.tw/News_Content.aspx?n=2317&s=212225
Use release/post date and existing conservative next-Taiwan-session rule if intraday timestamp is unavailable. Materialize historical releases where complete.

### P4.8 — NFCI
Frozen role: external broad financial-condition index level, weight 2.0; do not rebuild from existing G sensors.
ALFRED has NFCI vintage history/release dates:
- https://alfred.stlouisfed.org/series?seid=NFCI
Materialize decision-time vintages, not today's revised FRED history. Verify vintage/release mapping explicitly.

### P4.1 — US inflation reacceleration
Frozen top-level formula: `0.60*CorePCEAccel+0.40*CPIAccel`, weight 2.0.
ALFRED first-release/vintage routes exist for:
- CPILFESL / core CPI: https://alfred.stlouisfed.org/series?seid=CPILFESL
- PCEPILFE / core PCE: https://alfred.stlouisfed.org/series?seid=PCEPILFE
Acquire/canonicalize release/vintage evidence. Count coverage only if exact `Accel` semantics are already recoverable/frozen from active authority; otherwise classify `SOURCE_READY_FORMULA_OR_DEPENDENCY_BLOCKED`. Do not invent Accel.

### P5.5 — export orders
Official MOEA historical releases/database and release calendar are verified:
- https://www.moea.gov.tw/Mns/dos_e/home/Home.aspx
- https://www.moea.gov.tw/Mns/dos_e/bulletin/BulletinQuery_En.aspx?menu_id=33157
- https://www.moea.gov.tw/Mns/dos_e/content/Content.aspx?menu_id=6747&sub_menu_id=21033
The release search exposes timestamps (e.g. 16:00) and historical search. Prior `source unavailable` classification is invalid. However current active formula is only `risk=-(growth+acceleration contract)` and may not freeze exact coefficients/acceleration semantics. Acquire source/release evidence where practical, then either materialize under exact existing authority or classify `SOURCE_READY_FORMULA_OR_DEPENDENCY_BLOCKED`.

### P6.1-P6.5 — all must be re-attempted; sources exist and formulas are frozen
Active formulas:
- P6.1 weight1.5: `risk=-(0.60*YoY_IP+0.40*delta1M_YoY_IP)`
- P6.2 weight1.5: `risk=-(0.60*ExportYoY+0.40*delta1M_ExportYoY)`
- P6.3 weight1.0: `risk=-(0.70*RetailYoY+0.30*acceleration)`
- P6.4 weight1.0: `0.60*UnemploymentRate+0.40*delta3M(UnemploymentRate)`
- P6.5 weight1.0: `risk=-(0.50*EmploymentGrowth+0.50*RealWageGrowth)`

Official source evidence:
- MOEA home/release archive covers Export Orders, Industrial Production, Sales of Wholesale/Retail/Food Services: https://www.moea.gov.tw/Mns/dos_e/home/Home.aspx
- MOEA historical release search: https://www.moea.gov.tw/Mns/dos_e/bulletin/BulletinQuery_En.aspx?menu_id=33157
- MOEA release calendar: https://www.moea.gov.tw/Mns/dos_e/content/Content.aspx?menu_id=6747&sub_menu_id=21033
- MOF Monthly Statistics of Exports and Imports explicitly lists every month back through 2017: https://www.mof.gov.tw/eng/singlehtml/259?cntId=57876
- DGBAS unemployment historical releases include monthly values, downloadable tables and post dates; example Dec-2017: https://eng.stat.gov.tw/News_Content.aspx?n=2321&s=211958
- DGBAS payroll/earnings historical releases likewise include payroll employment, earnings, attachments and post dates; example Mar-2017: https://eng.stat.gov.tw/News_Content.aspx?n=2322&s=212183
- DGBAS CPI releases can supply released CPI needed for real-wage conversion; example Dec-2017: https://eng.stat.gov.tw/News_Content.aspx?n=2317&s=212225

Under the canonical contract, slow macro data may first be used next Taiwan tradable session after a verified release date if only the date is defensible. Therefore release-date archives are sufficient for conservative PIT timing; lack of intraday time alone is not a blocker.

P6.1-P6.5 total weight = 6.0/8 = 75%; successful materialization should make P6 operational over the valid historical interval after warm-up.

### P7.9 — foreign crowding
Official TWSE foreign shareholding page states history available since 2004/02/11 and provides Download CSV:
- https://www.twse.com.tw/en/trading/foreign/mi-qfiis.html
- alternate official host: https://wwwc.twse.com.tw/en/trading/foreign/mi-qfiis.html
So source-unavailable is incorrect. Frozen formula requires `market-cap-weighted foreign ownership percentile`. Acquire the official holdings panel if reproducible. If same-date market-cap weighting/denominator remains unresolved, classify `SOURCE_READY_FORMULA_OR_DEPENDENCY_BLOCKED`, not source unavailable.

## Genuine gaps that may remain NA
Do not fabricate formulas/denominators merely to raise coverage. Genuine unresolved examples include P1.6/P1.12-P1.14, P3.10 if normalization remains unfrozen, denominator-heavy P5/P7 sensors, and any other item where active authority explicitly says SPEC_GAP or denominator/taxonomy not frozen.

## Execution requirements
1. Phase 0 consume this entire Download handoff, archive it, verify Download empty.
2. Read `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md`, `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml`, current source manifest/attempt ledger/final-NA matrix.
3. Backup affected surfaces before mutation.
4. Reuse existing certified/raw packages before reacquisition.
5. Work all independent routes even if one acquisition blocks.
6. Preserve existing thresholds/caps/state engine and all PIT/no-backfill rules.
7. Rebuild 2,194-date 2017-2025 ledger and report per-pool/per-year coverage, G states, Orange/Red routes, P1-P3 coupling and Recovery availability.
8. Report old status -> corrected status for every changed sensor, with source/hash/available_at evidence.
9. Tests, deterministic replay, full repository suite, `git diff --check`, final Rule Audit, reconcile active docs, push and STOP.

## Hard boundaries
No TW-G threshold/cap tuning. No outcome-driven source/formula changes. No Monster50 D23/Select tuning. No Rapid20. No Job2. No 2026 outcomes. Run One remains read only. No automatic follow-on.

## Completion
Return one:
- `TW_G_FALSE_FINAL_NA_CORRECTION_READY_FOR_GPT_FREEZE_REVIEW`
- `TW_G_FALSE_FINAL_NA_CORRECTION_BLOCKED`

This correction is not itself authority to Freeze TW-G; GPT reviews after completion.
