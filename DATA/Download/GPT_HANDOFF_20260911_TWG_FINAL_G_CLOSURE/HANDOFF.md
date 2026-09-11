# GPT Handoff — TW-G Final G Closure / Zero Conceptual-NA

Task target: `JOB1-TWG-FINAL-G-CLOSURE-20260911-24`

Purpose: finish TW-G in one final pass. This revision supersedes the earlier optional-NA doctrine. Every one of the 69 sensors must end with an executable original definition or an explicitly named PIT-safe replacement definition. Permanent sensor-level conceptual blanks are not accepted. Date-level NA remains valid for warm-up, not-yet-published observations, insufficient same-date coverage, or source outages on specific dates.

## 0. Hard global rules

- Preserve existing pool budgets, weights, PoolRisk aggregation, CoverageFactor, Yellow/Orange/Red/Pressure/P1xP3/Recovery rules, PIT percentile windows, and caps exactly.
- 2017-2025 only. 2026 remains sealed.
- No alpha/PnL/MFE/MAE/future-label input and no outcome-tuned parameter search.
- Never fill missing with zero/favorable state/current revised history.
- Slow releases use actual first publication/release/vintage; conservative eligibility is next Taiwan tradable open after publication/effective time unless an earlier decision cutoff is proven.
- Ordinary-equity PIT universe: TWSE+TPEx ordinary common equities listed and tradable on that decision date; exclude ETF/ETN/warrant/preferred/TDR/fund/CB/non-common instruments. Use dated listing/termination/transfer chain.
- PIT market cap = issued shares known at decision time * same-date official close. TWSE may use MI_QFIIS issued-share fields plus MI_INDEX close; TPEx may use official Daily Stock Market Value List / issued capital fields. Never future-backfill shares.
- Every replacement must have a distinct `REPLACEMENT_V1` lineage. Do not silently rename it as the original sensor. If the original source later becomes fully PIT-safe, it may supersede the replacement in a future version, not inside this job.
- Final target is **0 permanent conceptual NA across 69 sensors**. Date-level NA is allowed and must be reflected in coverage.

## 1. Preserve already materialized sensors

Preserve all 23 currently PIT-certified sensors and their hashes/valid intervals. Do not re-derive unless required by deterministic replay. This includes P1.1-P1.5/P1.16, P2.1/P2.2/P2.6, P3.1/P3.2/P3.3/P3.4/P3.5/P3.6/P3.7, P4.2/P4.3/P4.4a/P4.5/P4.6/P4.7, and P6.4.

## 2. Original sensors that GPT has now source-closed

### P1.6 HH/HL breakout failure — weight 1.5
Use existing TAIEX OHLC.
- `structure_break_t = 1` iff `Close_t < min(Close_{t-20:t-1})`.
- For each j in t-4..t: `breakout_level_j=max(High_{j-60:j-1})`; breakout if `Close_j > breakout_level_j`.
- `breakout_failure_t=1` iff any such breakout occurred and `Close_t < breakout_level_j`.
- raw=`0.60*structure_break+0.40*breakout_failure`; normal daily PIT percentile.

### P1.7/P1.8/P1.9/P1.10/P1.11/P1.15 market breadth
Sources:
- TWSE Daily Close / `MI_INDEX`, history from 2004-02-11, CSV.
- TPEx Daily Stock Quotes, history from 2007-01, CSV.
- Existing dated listing/type chain determines ordinary-equity PIT universe.
Formulas remain canonical:
- P1.7 `1 - share(valid PIT equities Close>MA50)`.
- P1.8 `1 - share(valid PIT equities Close>MA200)`.
- P1.9 negative robust-normalized 20D cumulative `(Advancers-Decliners)` trend.
- P1.10 `-log((NH52W+1)/(NL52W+1))` using same PIT universe.
- P1.11 `-(Return20(EqualWeight PIT universe)-Return20(TAIEX))`.
- P1.15 `(#ret<=-9% + 0.5*#(-9%<ret<=-7%))/valid PIT universe`.
No present-day membership backfill.

### P1.12 Top10 contribution — weight 1.0
- Prior-session PIT mcap weights across valid ordinary equities.
- `c_i=abs(w_i*r_i)`; Top10 = ten largest prior-session mcap firms.
- raw=`sum(c_i Top10)/sum(c_i all)`; denominator 0 => date NA; daily PIT percentile.

### P1.13 leader dependence — weight 1.0
- Leader 2330 while valid/listed.
- `R20_cap=TAIEX 20D return`.
- `R20_ex2330=20D return of prior-session PIT-mcap weighted ordinary-equity basket excluding 2330`, daily rebalance.
- raw=`abs(R20_cap-R20_ex2330)`; daily PIT percentile.

### P1.14 leader fragility — weight 0.5
- Leaders=top10 prior-session PIT mcap ordinary equities.
- raw=`1-(#valid leaders Close>MA50/#valid leaders)`; require >=5 leaders; daily PIT percentile.

### P2.4 SLOOS tightening — weight 1.0
Source: Federal Reserve SLOOS via ALFRED release vintages; use series `DRTSCILM` (large/mid C&I tightening) and `DRTSCIS` (small C&I tightening). Use value first available at each release, never current revised backfill.
- raw = mean(DRTSCILM, DRTSCIS) when both first-release values valid; one-valid fallback prohibited.
- release date -> next TW session; quarterly/release PIT percentile.

### P2.5 Taiwan margin deleveraging — weight 3.0
Source: TWSE MI_MARGN current RWD historical route / official CSV. Resume 724 cached schema-valid objects; use cache/resume/backoff and official CSV download route. Contiguous valid subintervals may materialize with explicit interval; no incomplete-gap pretending.
- raw canonical=`0.70*(-delta5 log(MarginBalance))+0.30*(-delta20 log(MarginBalance))`.

### P2.7 domestic bank default/delinquency — weight 2.0
Source: Financial Supervisory Commission / Banking Bureau monthly `Financial Indicators`, table `Non-performing Loan Ratio Statistics`, Domestic Banks. Historical monthly reports explicitly contain 2017 onward and later years.
- use Domestic Banks NPL ratio only.
- raw=`0.60*delta12M(NPLRatio)+0.40*delta3M(NPLRatio)`; higher deterioration riskier.
- publication date of monthly report -> next TW session; monthly PIT percentile.

### P3.8 foreign spot flow — weight 2.0
Source: TWSE T86 official historical CSV + same-scope TWSE stock turnover. T86 is numerator. Denominator must match TWSE ordinary stock/market scope; document proof before using FMTQIK/MI_INDEX turnover. No monthly substitute.
- `FlowRatio=ForeignNetBuySell/TWSE_same_scope_turnover`.
- raw=`0.70*(-sum5 FlowRatio)+0.30*(-sum20 FlowRatio)`; daily PIT percentile.

### P3.10 cross-asset disorder — weight 1.5
Components: SOX, Nasdaq Composite, USD/TWD, USD/JPY, US2Y.
- 1-session absolute shock: abs(log return) for price/FX; abs(level change) for US2Y.
- independent daily PIT percentile for each component.
- require >=2; raw=`sqrt(mean(component_percentile^2))`.

### P4.1 US inflation reacceleration — weight 2.0
Source: ALFRED first-release/vintage Core PCE and Core CPI.
For each X: `Accel=4*(log(X_t)-log(X_t-3))-(log(X_t)-log(X_t-12))`.
raw=`0.60*Accel_CorePCE+0.40*Accel_CoreCPI`; earliest vintage containing observation; monthly PIT percentile.

### P4.8 NFCI — weight 2.0
Source: Chicago Fed NFCI through earliest ALFRED vintage containing each observation.
- raw=NFCI level; higher=tighter=riskier; weekly/release PIT percentile.

### P5.1 monthly revenue breadth — weight 2.5
Source: MOPS historical monthly revenue filings. Prefer actual filing timestamp; conservative fallback M+1/10 after close only where actual time is unavailable and legal reporting deadline supports it.
- canonical risk=`-(0.60*share positive YoY + 0.40*share accelerating YoY)` over valid PIT ordinary-equity firms.
- require >=50 firms and report universe/mcap coverage.

### P5.3 margin breadth — weight 1.5
Source: MOPS/XBRL PIT quarterly filings. MOPS supports four statements and XBRL bulk/single-company documents; listed/OTC IFRS data is available from 2013 onward.
- improving=operating margin_q > q-1.
- raw=`-mean(improving)`; require >=50 firms and >=20% PIT-universe coverage.

### P5.5 export orders — weight 1.5
Source: MOEA Export Orders monthly original releases / attached ODS/XLSX.
- YoY=`X_t/X_t-12-1`; Accel=`YoY_t-YoY_t-1`; raw=`-(0.60*YoY+0.40*Accel)`.

### P5.8 FCF/capex mismatch — weight 1.0
Source: MOPS/XBRL PIT statements and actual filing date.
- CapexGrowth=`TTM_Capex/lag12M_TTM_Capex-1` using positive capex outflow magnitude.
- FCFGrowth ordinary growth only when both current/lag FCF positive; else OCFGrowth when both valid positive; else firm NA.
- firm mismatch=`CapexGrowth-FCFGrowth_or_OCFGrowth`; raw=valid-firm PIT-mcap weighted mean.

### P6.1 industrial production — weight 1.5
Source: MOEA `歷年工業生產統計月報`; archive explicitly lists 2017 monthly reports and downloadable tables/full books. Use original monthly attachment and publication date.
- raw canonical=`-(0.60*YoY_IP+0.40*delta1M_YoY_IP)`.

### P6.2 exports — weight 1.5
Source: MOF monthly original export release/table; 128 release pages already cached. Finish original attachment cache.
- `ExportYoY=X_t/X_t-12-1`; Accel=`YoY_t-YoY_t-1`; raw=`-(0.60*YoY+0.40*Accel)`.

### P6.3 retail sales — weight 1.0
Sources: MOEA statistical database / monthly wholesale-retail-food-service report; government open-data CSV for retail turnover is also available. Prefer original release attachment for PIT timing.
- `RetailYoY=X_t/X_t-12-1`; Accel=`YoY_t-YoY_t-1`; raw=`-(0.70*YoY+0.30*Accel)`.

### P6.5 payroll/wage — weight 1.0
Use already-acquired 108 DGBAS earnings releases/PDFs.
- EmploymentGrowth=`EmployeeCount_t/EmployeeCount_t-12-1`.
- NominalRegularWageGrowth=`RegularEarnings_t/RegularEarnings_t-12-1`.
- CPI_YoY_asof=latest CPI YoY actually public by earnings release date.
- RealWageGrowth=`NominalRegularWageGrowth-CPI_YoY_asof`.
- raw=`-(0.50*EmploymentGrowth+0.50*RealWageGrowth)`.

### P7.1 valuation — weight 1.5
Sources:
- TWSE BWIBBU daily per-stock P/E/P/B since 2005-09.
- TPEx daily P/E/P/B since 2007-01.
- PIT mcap from TWSE issued shares + close and TPEx Daily Stock Market Value List.
For valid positive PE: `EY=sum(w*(1/PE)); MarketPE=1/EY`. Same for PB. raw=`0.60*Pct(MarketPE)+0.40*Pct(MarketPB)`; require >=50 firms and >=20% mcap coverage.

### P7.2 equity risk premium — weight 1.0
Source: CBC official long-term government bond yield. CBC defines 10Y government-bond yield as weighted average yield on the most actively traded 10Y government bonds; daily data, next-business-day dissemination.
- `ERP=1/MarketPE-TW10YGovYield`; raw input=`-ERP`; PIT percentile.

### P7.3 Top10 concentration — weight 1.0
- raw=`sum(mcap top10)/TotalMarketCap`; use PIT mcap; monthly PIT percentile. Emit 2330 share diagnostic separately.

### P7.4 sector concentration — weight 0.5
- Use dated PIT industry chain.
- HHI=`sum((sector_mcap/total_mcap)^2)`; monthly PIT percentile.

### P7.5 margin leverage — weight 1.0
- raw=`MarginBalance/TotalMarketCap`, same market/date scope.
- TWSE-only is acceptable if both numerator/denominator are TWSE-only and labelled; never mix scopes.

### P7.7 IPO/speculation — weight 0.5
- first ordinary-equity listings only; transfers not IPO.
- Count60D=number first listings prior60 TW trading days.
- first20D turnover per eligible listing=`mean(traded shares/PIT issued shares)`; Turnover60D=median among eligible rolling60D listings.
- separate PIT percentiles; raw=0.50/0.50, one-valid fallback allowed.

### P7.8 unprofitable-stock mania — weight 0.5
Source: MOPS/XBRL PIT TTM EPS + exchange prices/mcap.
- hot iff TTM_EPS<0 and Return60 >= same-date PIT-universe 90th percentile.
- raw=`hot_mcap/valid_universe_mcap`; require >=50 firms and >=20% mcap coverage; monthly PIT percentile.

### P7.9 foreign crowding — weight 0.5
Source: TWSE MI_QFIIS historical CSV, available since 2004-02-11; includes foreign shareholding/issued-share fields.
- TWSE ordinary-common scope only.
- ForeignOwn=`ForeignHeldShares/IssuedShares`; raw=`sum(mcap*ForeignOwn)/sum(mcap)`; monthly PIT percentile.

## 3. Replacement sensors — mandatory `REPLACEMENT_V1`

These replace concepts whose original historical source/taxonomy is not uniquely or reproducibly available. They are not optional.

### P2.3R global funding stress replacement — weight 2.0
ID: `P2.3R_OFR_FUNDING_STRESS_V1`.
Source: U.S. Treasury Office of Financial Research Financial Stress Index, Funding category. OFR FSI is daily, has a Funding category, history since 2000, and the official page exposes `Download all data`. Data current with a two-business-day publication lag; preserve that lag in available_at. The downloadable file is commonly exposed as OFR `fsi.csv`; discover/hash the official current download target rather than hard-code an unverified inferred URL.
- FundingLevelPct = daily PIT percentile of Funding category contribution.
- FundingV5Pct = PIT percentile of `Funding_t-Funding_t-5` in deterioration direction.
- raw risk=`0.60*FundingLevelPct+0.40*FundingV5Pct`.

### P3.9R derivative hedge pressure replacement — weight 2.0
ID: `P3.9R_TAIFEX_PUTCALL_OI_V1`.
Source: TAIFEX official Put/Call Ratio table; fields include Put OI, Call OI, Put/Call OI%; TAIFEX also provides free historical options/futures downloads.
- This is deliberately renamed because it is not foreign-investor-specific.
- `PCR_OI=PutOpenInterest/CallOpenInterest`.
- raw=`0.70*Pct(PCR_OI)+0.30*Pct(delta5(PCR_OI))`; higher=more hedge pressure.

### P4.4bR forward policy expectation replacement — weight 0.9
ID: `P4.4bR_US2Y_MINUS_FED_TARGET_V1`.
Sources: FRED `DGS2` and `DFEDTARU`, both Federal Reserve official series.
- Gap=`DGS2-DFEDTARU`.
- raw=`0.70*Pct(Gap)+0.30*Pct(Gap_t-Gap_t-20)`; higher future-tightening expectation riskier.
- US close/release -> next TW session.

### P5.2R earnings momentum breadth replacement — weight 2.0
ID: `P5.2R_ACTUAL_EPS_MOMENTUM_BREADTH_V1`.
Source: MOPS/XBRL PIT quarterly filings; XBRL filing infrastructure covers listed/OTC firms and four statements from before 2017.
For each valid firm using only filings public by decision time:
- EPSYoY positive indicator: `TTM_EPS_t > TTM_EPS_t-4q`.
- EPSAccel positive indicator: `(TTM_EPS_t-TTM_EPS_t-4q) > (TTM_EPS_t-1q-TTM_EPS_t-5q)`.
- raw risk=`-(0.60*share(EPSYoY positive)+0.40*share(EPSAccel positive))`.
- require >=50 valid firms and >=20% PIT-universe mcap coverage.

### P5.4R order/guidance replacement — weight 1.0
ID: `P5.4R_PMI_ORDERS_OUTLOOK_V1`.
Source: Taiwan NDC monthly PMI historical ODS/XLSX and original release pages; 2017 pages explicitly attach `PMI歷史資料` and include manufacturing New Orders and future-six-month outlook information.
- Component A=`PMI New Orders-50`.
- Component B=`Manufacturing Six-month Outlook-50` where present in historical file/release; if the historical workbook proves that the six-month series is only NMI/nonmanufacturing for a subperiod, use manufacturing New Orders alone for that subperiod and record component coverage, not an invented value.
- Convert components independently to risk percentiles in negative direction; raw=`0.70*RiskPct(NewOrders)+0.30*RiskPct(Outlook)` when both valid; one-valid fallback uses NewOrders only.

### P5.6R electronics-demand replacement — weight 1.0
ID: `P5.6R_ELECTRONIC_EXPORT_ORDER_STRENGTH_V1`.
Source: MOEA Export Orders attached ODS/XLSX; official tables contain total orders and Electronic Products orders historically.
- ElectronicYoY=`Elec_t/Elec_t-12-1`.
- TotalYoY=`Total_t/Total_t-12-1`.
- RelativeStrength=`ElectronicYoY-TotalYoY`.
- raw risk=`-(0.70*ElectronicYoY+0.30*RelativeStrength)`.
This intentionally measures electronics/semiconductor-specific demand, distinct from P5.5 total orders.

### P5.7R capex overbuild replacement — weight 1.0
ID: `P5.7R_CAPEX_OVERBUILD_INTENSITY_V1`.
Source: MOPS/XBRL PIT financials.
For each valid firm:
- CapexGrowth=`TTM_Capex/lag12M_TTM_Capex-1`, positive outflow magnitude.
- RevenueGrowth=`TTM_Revenue/lag12M_TTM_Revenue-1`.
- firm raw=`max(0, CapexGrowth-RevenueGrowth)`.
- sensor raw=PIT-mcap weighted mean across valid firms; require >=50 firms and >=20% mcap coverage.
Higher = capacity spending outrunning realized demand.

### P5.9R receivables/customer-quality replacement — weight 0.5
ID: `P5.9R_RECEIVABLES_STRESS_V1`.
Source: MOPS/XBRL PIT balance sheet/income statement.
For each valid firm:
- ARGrowth=`Receivables_t/Receivables_t-4q-1`.
- RevenueGrowth=`TTM_Revenue_t/TTM_Revenue_t-4q-1`.
- DSO=`365*Receivables/TTM_Revenue` where denominator positive.
- DSOChange=`DSO_t/DSO_t-4q-1`.
- firm raw=`0.60*max(0,ARGrowth-RevenueGrowth)+0.40*max(0,DSOChange)`.
- sensor raw=PIT-mcap weighted mean; require >=50 firms and >=20% mcap coverage.

### P6.6R consumer demand replacement — weight 1.0
ID: `P6.6R_CARD_SPEND_NMI_OUTLOOK_V1`.
Sources:
- FSC/Banking Bureau monthly Credit Card statistics: `Monthly Retail Sales Volume`, monthly publication; historical 2017 reports exist and query service supports date ranges.
- NDC NMI historical ODS/XLSX: future-six-month outlook.
- CardYoY=`CardSales_t/CardSales_t-12-1`.
- Convert `-CardYoY` and `-(NMI_6m-50)` separately to monthly/release PIT risk percentiles.
- raw=`0.60*CardRiskPct+0.40*NMIOutlookRiskPct`; one-valid fallback allowed only if the other series was not yet published that month.

### P6.7R household delinquency replacement — weight 0.5
ID: `P6.7R_CREDIT_CARD_DELINQUENCY_V1`.
Source: FSC/Banking Bureau monthly Credit Card statistics, total-market `Delinquency Ratio (Over 3 Months)`; disclosure is monthly and institutions report prior-month data by the 15th. Historical 2017 onward is available.
- raw base=DelinquencyRatio.
- risk input=`0.60*delta12M(DelinquencyRatio)+0.40*delta3M(DelinquencyRatio)`; monthly PIT percentile.
This is household-credit stress and is distinct from P2.7 domestic-bank systemwide NPL.

### P6.8R business cash-stress replacement — weight 0.5
ID: `P6.8R_BOUNCED_CHECK_STRESS_V1`.
Source: CBC `台灣地區票據交換及存款不足退票概況`; long historical monthly table includes insufficient-funds bounced-check count ratio and amount ratio.
- raw=`0.70*AmountRatio+0.30*CountRatio`; higher=riskier; monthly PIT percentile.

### P7.6R derivatives/warrant speculation replacement — weight 1.0
ID: `P7.6R_DERIVATIVE_SPECULATION_INTENSITY_V1`.
Sources:
- TAIFEX official historical daily/annual futures and options data for TX and TXO volumes.
- TWSE `MI_INDEX` Market Summary directly reports daily `Warrant` Trade Value and `Stock` Trade Value; historical query/CSV exists, so no per-warrant aggregation is required.
- Component A=`TXO_volume/TX_futures_volume`.
- Component B=`TWSE_WarrantTradeValue/TWSE_StockTradeValue`.
- Convert each to daily PIT percentile; raw=`0.60*Pct(A)+0.40*Pct(B)`.

### P7.10R corporate liquidity mismatch replacement — weight 0.5
ID: `P7.10R_CORPORATE_LIQUIDITY_GAP_V1`.
Source: MOPS/XBRL PIT balance sheet + cash-flow statements.
For each valid firm:
- `BalanceGap=max(CurrentLiabilities-CashAndCashEquivalents,0)/TotalAssets`.
- `FCFGap=max(-TTM_FCF,0)/TotalAssets`.
- firm raw=`0.60*BalanceGap+0.40*FCFGap`.
- sensor raw=PIT-mcap weighted mean; require >=50 firms and >=20% mcap coverage.
This replaces the ambiguous short-debt taxonomy with standardized, reproducible short-horizon liquidity pressure.

## 4. Exact official source map researched by GPT

Use these as acquisition starting points; prefer already cached official files when present.

- TWSE daily all-security close/breadth: `https://www.twse.com.tw/zh/trading/historical/mi-index.html` (CSV; since 2004-02-11).
- TPEx daily stock quotes: `https://www.tpex.org.tw/en-us/mainboard/trading/info/pricing.html` (CSV; since 2007-01, with older historical route available).
- TPEx daily market value: `https://www.tpex.org.tw/en-us/mainboard/trading/historical/market-value.html` (CSV; since 2007-01-01).
- TWSE PE/PB: `https://www.twse.com.tw/zh/trading/historical/bwibbu-day.html` (CSV; since 2005-09).
- TPEx PE/PB: `https://www.tpex.org.tw/en-us/mainboard/trading/info/daily-pe.html` (CSV; since 2007-01).
- TWSE foreign holdings/issued shares: `https://www.twse.com.tw/en/trading/foreign/mi-qfiis.html` (CSV; since 2004-02-11).
- TWSE warrant and stock daily aggregate trade value: `MI_INDEX` Market Summary rows `Warrant` and `Stock`.
- TWSE margin: current RWD `MI_MARGN` plus official historical CSV page; resume local cache with backoff.
- TWSE foreign flow: T86 official historical CSV; match same-scope turnover.
- TAIFEX Put/Call OI: official Put/Call Ratio page; historical futures/options annual downloads for TX/TXO volumes.
- Federal Reserve SLOOS: ALFRED release vintages for `DRTSCILM`, `DRTSCIS`.
- Fed forward-gap replacement: FRED `DGS2`, `DFEDTARU`.
- OFR funding stress: `https://www.financialresearch.gov/financial-stress-index/`; official page `Download all data`, daily FSI includes Funding category and publishes with two-business-day lag. Discover/hash the official download target during acquisition.
- ALFRED inflation/NFCI: first-vintage Core CPI/Core PCE/NFCI.
- MOPS: `https://mops.twse.com.tw/`; XBRL platform supports bulk documents/single company; listed/OTC IFRS statements from 2013 onward. Use actual filing announcement date/time for PIT.
- MOEA industrial production archive: `https://www.moea.gov.tw/Mns/dos/content/SubMenu.aspx?menu_id=15702`; explicitly lists 2017 monthly reports and downloadable tables.
- MOEA retail-sales DB: `https://service.moea.gov.tw/EE521/common/Common.aspx?code=E&no=3`; government open-data retail turnover CSV is dataset 6842; original monthly release attachment is preferred for PIT timing.
- MOEA export orders: original release pages plus attached ODS/XLSX; tables include total and Electronic Products orders.
- NDC PMI/NMI: original monthly release pages; 2017 pages attach `PMI歷史資料` and `NMI歷史資料` in ODS/XLSX and carry publication dates.
- FSC/Banking Bureau NPL: monthly Financial Indicators PDF/table `Non-performing Loan Ratio Statistics`, Domestic Banks; 2017 and later monthly reports exist.
- FSC/Banking Bureau credit-card query: `https://survey.banking.gov.tw/statis/webMain.aspx?funid=i08&kind=21&sys=210&type=1`; fields include Monthly Retail Sales Volume and Delinquency Ratio; monthly disclosure rule uses prior-month data filed by the 15th.
- CBC bounced checks: official `台灣地區票據交換及存款不足退票概況`, long historical monthly XLS/PDF with count and amount ratios.
- CBC 10Y government yield: CBC Interest Rates SDDS; weighted average yield on most actively traded 10Y government bonds, daily and next-business-day dissemination.

## 5. Final execution requirements

1. Consume this handoff first, archive it, verify `DATA/Download/` empty.
2. Canonicalize every original closure and every `REPLACEMENT_V1` definition exactly; do not tune based on 2017-2025 outcomes.
3. Reuse current 23 certified sensors/caches. Acquire/materialize all remaining originals and replacements in the same job.
4. If an official site blocks command-line requests but exposes downloadable files in browser/archive HTML, follow/download the official linked attachment rather than declaring source unavailable.
5. Partial historical intervals are allowed only when explicitly certified; missing dates remain NA and reduce coverage.
6. Permanent terminal `TRUE_FINAL_NA`, `ACQUISITION_BLOCKED`, or `FORMULA_NOT_FROZEN` is **not an acceptable final state** for any of the 69 conceptual sensors. A sensor may have date-level NA, but it must have an executable original or `REPLACEMENT_V1` contract and at least a documented acquisition path.
7. If a source cannot be fully acquired in this execution despite exact source map, retain the executable replacement contract, certify whatever valid interval is acquired, and report the unmaterialized date interval. Do not erase the concept.
8. Rebuild all 2,194 decision dates. Output per-sensor lineage/original-vs-replacement/status/valid interval; per-pool/per-year coverage; Green/Yellow/Orange/Red; every Red date/route; P1xP3 coupling; Pressure; Recovery Wave1/2 counts.
9. Mechanically inspect every Red event against frozen route logic and source availability. No threshold/cap tuning.
10. Run focused tests, deterministic replay/hash, full repo suite, `git diff --check`, ownership audit, Rule Audit.
11. Freeze as `TW_G_FROZEN_FOR_JOB1_RESEARCH` only if implementation integrity/PIT/tests pass and the 69-sensor conceptual matrix has zero permanent blanks. If a true integrity defect remains, return one consolidated `TW_G_FINAL_G_CLOSURE_BLOCKED` report. Do not open another incremental source round automatically.

## 6. Hard boundaries

No G threshold/cap optimization. No 2026 outcomes. No Monster50/Rapid20 tuning. No Job2/allocation/NAV. Run One remains read only.
