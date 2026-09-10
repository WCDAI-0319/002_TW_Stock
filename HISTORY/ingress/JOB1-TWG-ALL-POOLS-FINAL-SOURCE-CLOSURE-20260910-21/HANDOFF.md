# TW-G All-Pool Final Source Closure Handoff

Status: `GPT_CONSOLIDATED_FINAL_SOURCE_CLOSURE`
Date: 2026-09-10

Purpose: finish the remaining public/official P1-P7 source foundation in one materialization pass. No further source-round splitting is intended. Anything that still cannot be proven PIT-safe after this pass remains explicit `NA` rather than spawning another routine source round.

## Current baseline
- 2,194 decision dates, 2017-01-03 through 2025-12-31.
- Current operational P3 coverage = 65% on 1,942 dates.
- Current P2 = 30%, P4 = 37.5%, P1/P5/P6/P7 = 0%.
- Formal states: Green 976 / Yellow 749 / Orange 217 / Red 0 / warm-up NA 252.
- Existing engine, thresholds, caps, PIT guards and deterministic replay are frozen; do not tune G.

## Final source decisions
### P1
Materialize all currently formula-closed market-structure sensors P1.1/.2/.3/.4/.5/.7/.8/.9/.10/.11/.15/.16 from official TWSE/TPEx historical daily market data plus PIT trading-presence membership. Do not require industry classification for pure trading presence. P1.6 and P1.12-.14 remain NA unless exact existing contract already closes them without new design.

### P2
- P2.1/P2.2 preserve.
- P2.5: TWSE daily margin history; official availability since 2001-01-01.
- P2.6: freeze exact series to CBC `Interbank Overnight Call-loan Rate`; official site exposes >6,000 daily observations. Available after publication, conservatively next Taiwan session.
- P2.7: attempt only if an exact official domestic-bank NPL/delinquency historical series with defensible release timing is found locally; otherwise final NA.
- P2.3 remains NA; P2.4 optional only if vintage/release timestamps are exact.

### P3
Preserve P3.1/.2/.4/.5/.6/.7 already materialized. Add:
- P3.8 TWSE T86 foreign investor net buy/sell, official history since 2012-05-02, denominator from same-scope market turnover.
- P3.9 TAIFEX institutional futures positioning: official history traceable to 2008-04-07 but web only exposes past 3 years; use historical-data route only if directly obtainable in execution environment, otherwise final NA.
- P3.3 may be added only if exact VIX3M historical series and timing are already available; otherwise NA.
- P3.10 derive only from >=2 valid component assets with independent clocks.

### P4
- Preserve P4.2/P4.3/P4.5; P4.3 exact formula remains `0.70*LevelPct(DFII10)+0.30*V20Pct(DFII10)`.
- P4.4a: Fed target upper bound with announcement-time PIT.
- P4.6: CBC official discount/policy rate history, event effective date/release time.
- P4.7: Taiwan official CPI with release-time PIT.
- P4.1: first-release Core CPI/Core PCE only via ALFRED/vintage-capable evidence.
- P4.8 NFCI only with defensible publication/revision treatment; otherwise NA.
- P4.4b remains NA.

### P5
- P5.1: TWSE/TPEx official monthly revenue datasets. Use `出表日期`/actual release evidence where historical rows preserve it; otherwise existing conservative M+1/10 after-close -> next tradable open. Never treat current industry labels as historical truth.
- P5.5: MOEA Export Orders. Historical release archive is searchable and publishes release times (normally 16:00); materialize release-time PIT.
- P5.3/.7/.8: attempt only from first-release company financial filings with exact filing timing. If full PIT reconstruction cannot be proven, final NA.
- P5.2/.4/.6/.9 final NA unless an already-authoritative contemporaneous source exists; no narrative proxy.

### P6
Materialize the full public MVP set:
- P6.1 MOEA Industrial Production Index historical releases.
- P6.2 Ministry of Finance monthly exports/imports; official monthly archive explicitly covers 2017-2025.
- P6.3 MOEA retail sales / wholesale-retail-food-service historical releases.
- P6.4 Taiwan official unemployment releases.
- P6.5 Taiwan official payroll/wage releases.
Use actual release timestamp; where only date is provable, next Taiwan tradable session. Release-to-release velocity remains NA until a new release. P6.6-.8 remain NA unless exact formulas+series are already frozen.

### P7
- P7.1: TWSE BWIBBU, history since 2005-09-01. Preserve TWSE PIT behavior: most recent MOPS-filed financials, no later back-calculation. Build frozen market valuation only if aggregate denominator/aggregation is contract-consistent; otherwise document why it stays NA.
- P7.2: materialize only if exact Taiwan 10Y government bond yield series is unambiguously identified and aligned; otherwise final NA.
- P7.5: TWSE margin balance / same-convention total market cap.
- P7.7: dated listing chain + first-20D turnover where trading presence complete.
- P7.9: REOPEN AND MATERIALIZE from TWSE MI_QFIIS, official history since 2004-02-11. Rows expose shares issued, shares held and holding percentage. Use market-cap-weighted foreign ownership only after same-date price/market-cap denominator is available; otherwise use only the exact already-frozen contract, no new proxy.
- P7.3: top10/TSMC concentration may be reconstructed from same-date issued shares (MI_QFIIS) * same-date prices if survivorship/trading-presence completeness passes.
- P7.4: sector concentration only on dates where dated industry interval is valid; remaining historical industry-event gaps fail closed by code/date, not by silently current-backfilling.
- P7.6/.10 remain NA; P7.8 only if PIT financials are already available.

## Official-source anchors confirmed by GPT
- TWSE margin data available since 2001-01-01.
- TWSE T86 foreign daily trading details available since 2012-05-02.
- TWSE BWIBBU P/E/P/B history available since 2005-09-01 and uses then-most-recent MOPS filings.
- TWSE MI_QFIIS foreign shareholding available since 2004-02-11; historical rows expose issued shares and foreign holdings.
- TAIFEX institutional futures history traceable to 2008-04-07; older history requires Historical Data Application after the rolling web window.
- CBC Interbank Overnight Call-loan Rate exposes long daily history and is frozen for P2.6.
- CBC Discount Rate official event history exists for P4.6.
- MOEA release calendar/search archive covers Export Orders, Industrial Production, and Trade/Food Services and exposes release dates/times.
- MOF Monthly Statistics of Exports and Imports explicitly lists every month for 2017-2025.
- Government open data monthly revenue datasets expose `出表日期`, `資料年月`, company code and revenue fields; use historical issue-date evidence conservatively.

## One-pass execution rule
This is the final routine source pass. For every remaining sensor, Codex must end in exactly one of:
1. `PIT_CERTIFIED_MATERIALIZED` with source identity/hash/schema/units/valid interval/available_at/revision notes;
2. `FINAL_NA_PUBLIC_SOURCE_UNAVAILABLE_OR_NOT_PIT_SAFE` with exact blocker;
3. `FINAL_NA_FORMULA_OR_DENOMINATOR_NOT_FROZEN` with exact blocker.

Do not leave vague `route identified, try later` states unless an external manual application is intrinsically required (e.g. old TAIFEX history); those still count as final NA for this foundation.

## Required outputs
- Re-run full 2,194-date ledger.
- Actual P1-P7 per-date/per-year coverage and sensor statuses.
- State counts and route counts Green/Yellow/Orange/Red/Recovery.
- Sensitivity is source/coverage attribution only; do not tune thresholds from historical returns.
- Explicit final irreducible/NA matrix.
- Deterministic replay/hash, focused + full tests, git diff check, Rule Audit PASS/0 unresolved.

## Hard boundaries
No alpha/PnL/MFE/MAE/future-label input. No Monster50 D23/Select tuning. No Rapid20. No Job2 allocation/NAV. No 2026 strategy outcomes. No current-data historical backfill. No silent proxy substitution.

## Completion gate
Return `TW_G_ALL_POOLS_FOUNDATION_READY_FOR_GPT_FREEZE_REVIEW` even if some optional sensors are final NA, provided all public/official feasible sources have been exhausted under the one-pass rule and the ledger is deterministic. Use `BLOCKED` only for a true implementation/integrity failure, not merely because optional sources are unavailable.
