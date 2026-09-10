# TW-G Acquisition-Blocker Closure Handoff

Purpose: finish the remaining acquisition-blocked TW-G sensors using reproducible official routes. This is NOT a G redesign and must not tune thresholds/caps from historical outcomes.

## Core correction principle

`ACQUISITION_BLOCKED` means the source/route exists but the prior execution did not obtain a complete reproducible panel. It is not a terminal source-unavailable state. Reuse existing certified raw material first. Cache every fetched object locally with URL/request identity and SHA-256. Use paced sequential requests, retries, exponential backoff, and resume from cache; do not fire thousands of parallel requests.

## A. P1 index-only sensors — solve with monthly TAIEX OHLC, not constituent history

Targets: P1.1, P1.2, P1.3, P1.4, P1.5, P1.16.

Official TWSE public history page documents TAIEX historical data and CSV download since 1999-01-05:
- https://www.twse.com.tw/en/indices/taiex/mi-5min-hist.html?download=csv

Official TWSE OpenAPI current schema:
- https://openapi.twse.com.tw/v1/indicesReport/MI_5MINS_HIST
- fields include Date, OpeningIndex, HighestIndex, LowestIndex, ClosingIndex.

Historical monthly acquisition route:
- `https://www.twse.com.tw/en/indicesReport/MI_5MINS_HIST?response=csv&date=YYYYMM01`
- one request returns the whole month.
- acquire Jan-2017 through Dec-2025 = 108 monthly requests, not 2,194 daily requests.

Build one canonical TAIEX OHLC daily table, hash every monthly payload and the concatenated extract, verify unique trading dates / monotonic dates / OHLC sanity and stress-period anchors.

The following formulas are already frozen in MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml and do NOT require constituent membership:
- P1.1: `0.60*(-(Close-MA200)/ATR20)+0.40*(-Slope20(MA200))`
- P1.2: `0.65*(-(Close-MA50)/ATR20)+0.35*(-Slope10(MA50))`
- P1.3: `-(0.50*Return5D+0.50*((Close-MA20)/ATR20))`
- P1.4: `-(Close/RollingHigh252-1)`
- P1.5: frozen drawdown velocity contract
- P1.16: `max(0,(Close_prev-Open_t)/ATR20)` under the frozen index-level form.

Do not apply the P1.7/P1.8/etc constituent-survivorship blocker to these six index-only sensors. Expected intended valid weight if all six materialize: 12.5/25 = 50% before date warm-ups.

## B. P2.5 TW margin deleveraging

Official TWSE page states historical data since 2001 and provides download CSV:
- https://www.twse.com.tw/en/trading/margin/mi-margn.html

Use current official RWD route, not the legacy endpoint that hit the 403 wall:
- `https://www.twse.com.tw/rwd/zh/marginTrading/MI_MARGN?date=YYYYMMDD&selectType=ALL&response=csv`
- JSON equivalent is acceptable when schema-stable.

Acquisition protocol: sequential requests, persistent cache, resume, conservative 5–10 second pacing, bounded retry/backoff, no parallel flood; try official `wwwc.twse.com.tw` host only as an official alternate when necessary. Avoid re-requesting already cached dates.

Frozen formula: `0.70*(-delta5 log(MarginBalance))+0.30*(-delta20 log(MarginBalance))`.

PIT note: TWSE documentation notes corrections may be reflected in the following day's `previous balance`. Do not silently choose a faster value convention. If the active source contract already authorizes same-day `today balance`, use only from next TW tradable open. Otherwise prefer the later finalized `previous balance` publication and document the extra lag. This is a PIT handling choice, not a reason to leave acquisition blocked.

If materialized, P2 gains weight 3/15 = 20pp and should become operational over materially more historical dates after warm-up.

## C. P3.8 foreign spot flow

Official TWSE T86 history page has historical data and CSV since 2012-05-02:
- https://www.twse.com.tw/en/trading/foreign/t86.html

Use current official RWD route:
- `https://www.twse.com.tw/rwd/zh/fund/T86?date=YYYYMMDD&selectType=ALL&response=csv`

Use the same sequential/cache/backoff/resume protocol as P2.5. Sum the foreign-investor net buy/sell numerator across the intended TWSE security scope. For denominator, reuse the already materialized daily TWSE FMTQIK market Trade Value only if it matches the frozen same-scope market turnover convention; do not substitute monthly turnover.

Frozen formula: `FlowRatio=ForeignNetBuySell/TWMarketTurnover; risk=0.70*(-sum5 FlowRatio)+0.30*(-sum20 FlowRatio)`.

If materialized, P3 gains 2/20 = 10pp; current mature-year coverage around 72.5% should rise toward 82.5% subject to joins/warmup.

## D. P4.4a realized Fed tightening

Do not web-scrape FOMC pages month by month. Use the official Board-of-Governors series distributed through FRED:
- series: `DFEDTARU` — Federal Funds Target Range, Upper Limit
- direct CSV: `https://fred.stlouisfed.org/graph/fredgraph.csv?id=DFEDTARU`
- source identity: Board of Governors / FOMC; daily effective series beginning 2008-12-16.

Frozen formula: `0.70*delta63D(TargetUpperBound)+0.30*delta21D(TargetUpperBound)`.
Use effective-date observation with conservative next-TW-tradable-open eligibility. Hash raw CSV and extract.

## E. P4.7 Taiwan CPI — original monthly releases, not today's revised history

Use DGBAS/ROC National Statistics original release pages as the PIT source.

Archive entry point:
- `https://eng.dgbas.gov.tw/News.aspx?PageSize=20&n=4438&sms=10854`
- crawl historical pages for title pattern `The Price Indices for ...` covering reference months needed for 2017–2025.

Each release page exposes PostDate and attachments (Table 1 Excel/ODS). Historical 2017 release entries are present in the archive. DGBAS SDDS convention releases CPI to all users around the fifth working day, commonly at 16:00. Use the original page/attachment value and original PostDate, not the current revised time-series value. Conservative available_at: next Taiwan tradable open after the release day; if an exact intraday timestamp is captured, still enforce the existing cutoff rule.

Frozen active formula: `3M annualized inflation - 12M inflation`. Materialize only from values actually available as of each release.

## F. P6 macro package — acquire as original release snapshots

### P6.1 Industrial production
Official MOEA monthly report archive:
- `https://www.moea.gov.tw/Mns/dos/content/SubMenu.aspx?menu_id=15702`
- historical monthly reports cover ROC106 onward, including 2017–2025.
Official MOEA news releases include publication timestamps (commonly 16:00) and downloadable tables.
Frozen formula: `risk=-(0.60*YoY_IP+0.40*delta1M_YoY_IP)`.
Acquire monthly report/release snapshot + publication date/time; hash each source object. Do not use a later revised database row as if it were the original release.

### P6.2 Exports
Official MOF monthly parent archive:
- `https://www.mof.gov.tw/eng/singlehtml/259?cntId=57876`
- parent page links every monthly release across 2017–2025.
Each monthly page contains a Release date and External Trade tables/attachments.
Frozen formula: `risk=-(0.60*ExportYoY+0.40*delta1M_ExportYoY)`.
Crawl the parent index, fetch each monthly page/attachment, parse the original export YoY/value and release date. If only date is available, first eligibility is next Taiwan tradable session.

### P6.3 Retail sales
Official MOEA monthly publication archive:
- `https://www.moea.gov.tw/MNS/dos/content/ContentLink.aspx?menu_id=9425`
Official statistical query cross-check:
- `https://service.moea.gov.tw/EE521/common/Common.aspx?code=E&no=3`
Official MOEA news pages provide publication timestamps and release-snapshot YoY values.
Active formula: `risk=-(0.70*RetailYoY+0.30*acceleration)`.
Acquire the full original-release raw package regardless. Only count formal sensor coverage if the existing canonical contract unambiguously defines `acceleration`; otherwise reclassify to formula/dependency blocked, not acquisition blocked.

### P6.4 Unemployment
DGBAS All News archive:
- `https://eng.dgbas.gov.tw/News.aspx?PageSize=20&n=4438&sms=10854`
- title pattern `Manpower Survey Results in ...`.
Each monthly release page has PostDate and Table 1 attachments; 2017–2025 historical releases are present.
Frozen formula: `0.60*UnemploymentRate+0.40*delta3M(UnemploymentRate)`.
Use original monthly release page/attachment and PostDate; conservative next-session eligibility.

### P6.5 Payroll / wage
DGBAS earnings time-series cross-check:
- `https://earnings.dgbas.gov.tw/query_payroll_D.aspx`
For PIT truth use DGBAS original monthly `Earnings and Productivity` news releases / attachments with PostDate, not only the current time-series database.
Active formula: `risk=-(0.50*EmploymentGrowth+0.50*RealWageGrowth)`.
Acquire raw original releases now. Count coverage only if the canonical contract already fixes the growth periods and real-wage deflation semantics. If not, reclassify formula/dependency blocked rather than acquisition blocked. P4.7 first-release CPI may supply the PIT deflator only when available by the payroll decision time.

P6 intended weights: P6.1=1.5, P6.2=1.5, P6.3=1.0, P6.4=1.0, P6.5=1.0. Even P6.1+P6.2+P6.4 alone = 4/8 = 50%, sufficient for Low operational coverage after warmups if all three exact routes pass.

## G. Status semantics after this job

Allowed unresolved meanings must remain honest:
- `PIT_CERTIFIED_MATERIALIZED`: complete accepted raw/extract + timing + formula.
- `ACQUISITION_BLOCKED`: official route exists but this execution still cannot produce a complete reproducible raw panel; must include exact HTTP/parser/access evidence and attempted current route/cache/backoff behavior.
- `SOURCE_READY_FORMULA_OR_DEPENDENCY_BLOCKED`: raw source successfully acquired or exact official source ready, but canonical formula/denominator/PIT dependency is genuinely not frozen.
- `TRUE_FINAL_NA_SOURCE_UNAVAILABLE_OR_NOT_PIT_SAFE`: only when no defensible public/PIT source actually exists, not because a script stopped early.
- `FINAL_NA_FORMULA_OR_DENOMINATOR_NOT_FROZEN`: genuine specification gap.

Do not turn acquisition difficulty into `TRUE_FINAL_NA`.

## H. Expected coverage impact — diagnostic target, not an acceptance cheat

If exact acquisitions pass as expected, intended-weight coverage can move approximately:
- P1: six index-only sensors = 12.5/25 = 50% after warmup.
- P2: P2.5 adds 20 percentage points; many pre-2024 dates should cross 40% once existing P2.2/P2.6 are joined.
- P3: P3.8 adds 10 percentage points; mature-period coverage can approach 82.5%.
- P4: P4.4a adds 5pp and P4.7 adds 8.33pp; mature-period coverage can approach 59.17%.
- P6: P6.1–P6.5 total 6/8=75%; even P6.1+P6.2+P6.4 = 50%.

These are arithmetic expectations only. Formal reported coverage must come from actual joined valid observations after PIT/warmup rules. Never tune formulas or fake missing values to hit these targets.

## I. Required verification

Rebuild the 2,194-date 2017–2025 ledger. Report old -> new status for every acquisition-blocked sensor, per-pool/per-year valid-weight coverage, G state/route counts, Red route evidence, and recovery counts. Preserve current G thresholds/caps. No 2026 outcomes. Deterministic replay, focused tests, full repo suite, diff check, Rule Audit, push, STOP for GPT review.
