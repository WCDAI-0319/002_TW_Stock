# GPT Handoff — TW-G Final G Closure

Task target: `JOB1-TWG-FINAL-G-CLOSURE-20260911-24`

Purpose: finish TW-G in one last pass. This handoff freezes every remaining formula/denominator that GPT can define without outcome tuning, separates genuine optional/unavailable sensors, and gives Codex one final acquisition/materialization/replay/freeze job. No further formula-closure round is intended.

## 0. Global rules

- Preserve existing pool budgets, aggregation, coverage factors, Yellow/Orange/Red/Recovery rules, PIT windows, and caps exactly.
- 2017-2025 only. 2026 remains sealed.
- No alpha/PnL/MFE/MAE/future label input.
- No outcome-tuned parameter search.
- Missing/unverified = NA; no favorable fill; no current-history backfill.
- Slow-release data: use original release/vintage if available; first eligible at next Taiwan tradable open after publication/effective time under the conservative contract.
- Market-wide PIT ordinary-equity universe when required: TWSE+TPEx ordinary common equities only, listed and tradable on the decision date; exclude ETFs, ETNs, warrants, preferred shares, TDRs, funds, CBs and non-common instruments. Use dated listing/termination/transfer chain. A firm contributes only when every required same-date/as-of input is valid.
- PIT market cap: official issued shares available at decision time multiplied by same-date official close. Never future-backfill shares.
- Aggregation denominators always use the valid PIT universe for that sensor/date only; emit coverage alongside value.

## 1. Newly frozen exact formulas / semantics

These are new Run Two GPT closures, not recovered legacy parameters. Canonicalize them explicitly if implementation/tests pass.

### P1.6 HH/HL breakout failure — weight 1.5
Index-only TAIEX rule; no constituent chain required.
- `structure_break_t = 1` iff `Close_t < min(Close_{t-20:t-1})`, else 0.
- For each j in t-4..t, define `breakout_level_j = max(High_{j-60:j-1})`; `breakout_j = Close_j > breakout_level_j`.
- `breakout_failure_t = 1` iff any breakout_j occurred and `Close_t < breakout_level_j` for at least one such j, else 0.
- raw risk = `0.60*structure_break + 0.40*breakout_failure`.
- Then apply the normal PIT percentile machinery; higher is riskier.

### P1.12 Top10 contribution concentration — weight 1.0
- Universe = PIT ordinary-equity universe with valid market cap and daily return.
- Prior-session market-cap weights `w_i` normalized across valid firms.
- Daily absolute contribution `c_i = abs(w_i * r_i)`.
- Top10 = ten largest prior-session market caps.
- raw = `sum(c_i for Top10) / sum(c_i for all valid firms)`; NA if denominator=0.
- Higher concentration is riskier; daily PIT percentile.

### P1.13 leader dependence — weight 1.0
- Leader = TSMC 2330 while it is valid/listed; otherwise NA.
- `R20_cap = 20D return of TAIEX`.
- `R20_ex2330 = 20D return of a PIT market-cap-weighted ordinary-equity basket excluding 2330`, weights fixed from prior session and rebalanced daily.
- raw = `abs(R20_cap - R20_ex2330)`.
- Higher dependence is riskier; daily PIT percentile.

### P1.14 leader fragility — weight 0.5
- Leaders = top 10 PIT market-cap ordinary equities determined using prior-session market cap.
- For each valid leader require 50-session own-price history.
- raw risk = `1 - (# leaders Close>MA50 / # valid leaders)`; require >=5 valid leaders, else NA.
- Higher is riskier; daily PIT percentile.

### P3.10 cross-asset disorder — weight 1.5
Components: SOX, Nasdaq Composite, USD/TWD, USD/JPY, US 2Y yield.
- For each component compute its 1-session absolute shock: abs(log return) for price/FX indices; abs(level change) for US2Y.
- Convert each shock independently to its own normal daily PIT percentile using the existing daily percentile window.
- Require >=2 valid components.
- raw risk = `sqrt(mean(component_shock_percentile^2))` over valid components.
- Do not reuse already directional P2/P3 risk scores; use raw component shocks to avoid sign/double-count ambiguity.

### P4.1 US inflation reacceleration — weight 2.0
Use first-release/vintage Core PCE and Core CPI only.
For each series X:
- `Accel_X = annualized_3M_log_inflation(X) - 12M_log_inflation(X)`.
- `annualized_3M_log_inflation = 4*(log(X_t)-log(X_{t-3}))`.
- `12M_log_inflation = log(X_t)-log(X_{t-12})`.
- raw risk = `0.60*Accel_CorePCE + 0.40*Accel_CoreCPI`.
- Available only from the first vintage that contained the observation; actual release/vintage date -> next Taiwan tradable open.
- Higher is riskier; monthly/release PIT percentile.

### P4.8 broad financial conditions / NFCI — weight 2.0
- Source = Chicago Fed NFCI first-available historical vintage via ALFRED where possible.
- raw = NFCI level; higher/tighter is riskier.
- For each observation use the earliest ALFRED vintage containing that value; `available_at = next Taiwan tradable open after that vintage/release date`.
- Do not use today's revised historical path for past decisions.
- Weekly/release PIT percentile.

### P5.3 margin breadth — weight 1.5
- PIT ordinary-equity universe with current and previous-quarter operating margin both available by decision time.
- `improving_i = 1` iff operating margin_q > operating margin_q-1.
- breadth = mean(improving_i) across valid firms; require >=50 valid firms and >=20% PIT-universe coverage, else NA.
- raw risk = `-breadth`; lower breadth is riskier; quarterly/release PIT percentile.

### P5.5 export orders — weight 1.5
- Use official Taiwan export-order monthly first-release value.
- `YoY_t = X_t/X_{t-12}-1`.
- `Accel_t = YoY_t - YoY_{t-1}`.
- raw risk = `-(0.60*YoY_t + 0.40*Accel_t)`.
- Release date/time -> next Taiwan tradable open; monthly/release PIT percentile.

### P5.8 FCF/capex ROI mismatch — weight 1.0
For PIT firms with TTM values available:
- `CapexGrowth = TTM_Capex / lag12M_TTM_Capex - 1` (use positive cash-out capex magnitude).
- `FCFGrowth = TTM_FCF / abs(lag12M_TTM_FCF) - sign-adjusted baseline`, implemented as ordinary growth only when both current and lag FCF are positive; otherwise use OperatingCashFlowGrowth if both current/lag OCF positive; if neither comparison valid -> firm NA.
- firm mismatch = `CapexGrowth - FCFGrowth_or_OCFGrowth`.
- sensor raw = market-cap-weighted median/weighted mean is prohibited ambiguity: freeze **market-cap-weighted mean** across valid firms, weights normalized on valid firms.
- Higher mismatch is riskier; quarterly/release PIT percentile.

### P6.2 export momentum — weight 1.5
Already formula-complete; freeze explicitly:
- Source = official MOF monthly exports first-release total export value.
- `ExportYoY = X_t/X_{t-12}-1`.
- `Accel = ExportYoY_t-ExportYoY_{t-1}`.
- raw risk = `-(0.60*ExportYoY + 0.40*Accel)`.
- Use original release page/attachment and PostDate/release date; next Taiwan tradable open.

### P6.3 retail sales — weight 1.0
- Source = official MOEA monthly retail sales first-release total retail-sales value/index, one homogeneous series only; if definition/splice changes, document and splice only if officially reconcilable, otherwise NA across incompatible segment.
- `RetailYoY = X_t/X_{t-12}-1`.
- `Accel = RetailYoY_t-RetailYoY_{t-1}`.
- raw risk = `-(0.70*RetailYoY + 0.30*Accel)`.
- Original release -> next Taiwan tradable open.

### P6.5 payroll/wage — weight 1.0
Use the already-acquired original DGBAS monthly earnings release package.
- `EmploymentGrowth = EmployeeCount_t/EmployeeCount_{t-12}-1`, using the total industry/employee-count series from the same release family; no month-over-month alternative.
- `NominalRegularWageGrowth = RegularEarnings_t/RegularEarnings_{t-12}-1`.
- `CPI_YoY_asof = latest Taiwan CPI YoY value whose release was public by the DGBAS earnings release timestamp/date`; never use a later CPI release.
- `RealWageGrowth = NominalRegularWageGrowth - CPI_YoY_asof`.
- raw risk = `-(0.50*EmploymentGrowth + 0.50*RealWageGrowth)`.
- If either employment, regular earnings, or as-of CPI is missing -> sensor NA for that release.
- Earnings release PostDate -> next Taiwan tradable open.

### P7 shared market-aggregation convention
Unless a sensor below says otherwise, P7.1/P7.3/P7.4/P7.5/P7.7/P7.8 use the PIT TWSE+TPEx ordinary-equity universe. P7.9 is TWSE-only because MI_QFIIS is a TWSE source. Coverage must be reported.

### P7.1 market valuation — weight 1.5
Use PIT per-stock P/E and P/B observations only.
- For valid positive P/E firms, aggregate earnings yield `EY = sum(w_i*(1/PE_i))`; `MarketPE = 1/EY` if EY>0.
- For valid positive P/B firms, aggregate book yield `BY = sum(w_i*(1/PB_i))`; `MarketPB = 1/BY` if BY>0.
- `w_i` = same-date PIT market-cap weights normalized separately on each valid subset.
- raw risk = `0.60*PIT_pct(MarketPE)+0.40*PIT_pct(MarketPB)`.
- Require >=50 valid firms and >=20% universe market-cap coverage for each component used.

### P7.2 equity risk premium — weight 1.0
- `ERP = 1/MarketPE - TW10YGovYield` using P7.1 MarketPE and official CBC 10-year government-bond yield.
- CBC documents the 10Y yield as the weighted average yield on the most actively traded 10-year government bonds and daily/next-business-day dissemination.
- raw risk input = `-ERP`; lower ERP is riskier; PIT percentile.

### P7.3 Top10 concentration — weight 1.0
- `Top10Share = sum(market_cap of 10 largest PIT firms) / TotalMarketCap`.
- raw = Top10Share; higher is riskier; monthly PIT percentile using last valid trading day of month or daily if complete daily shares exist.
- TSMC share must also be emitted as diagnostic metadata but is not an extra additive score.

### P7.4 sector concentration — weight 0.5
- Use PIT dated industry classification.
- `SectorShare_s = sum(mcap_i in sector s)/TotalMarketCap`.
- raw HHI = `sum(SectorShare_s^2)` across valid sectors.
- Higher is riskier; monthly PIT percentile.

### P7.5 margin leverage — weight 1.0
- `raw = TotalMarginPurchaseBalance / TotalMarketCap` using same-market/same-date convention.
- Prefer TWSE+TPEx only if both margin balances and market caps are available consistently; otherwise compute TWSE-only and label scope explicitly rather than mixing scopes.
- Higher is riskier; daily PIT percentile; velocity V20.

### P7.7 IPO/speculative activity — weight 0.5
- Event universe = first listing of ordinary common equities on TWSE/TPEx only; transfers are not new IPOs.
- `IPO_count_60D` = count first-listing events in prior 60 Taiwan trading days.
- For each new listing with 20 valid sessions, `first20D_turnover = mean(daily traded shares / PIT issued shares)` across first 20 tradable sessions.
- `Turnover60D = median(first20D_turnover)` among eligible listings inside the rolling 60D set; NA if no eligible listing.
- Convert IPO_count and Turnover60D separately to PIT percentiles; raw risk = `0.50*Pct(IPO_count_60D)+0.50*Pct(Turnover60D)` when both valid; one-valid fallback uses the valid component only.

### P7.8 unprofitable-stock mania — weight 0.5
- PIT financial universe: latest filed TTM EPS available at decision time.
- Cross-sectional `Return60` computed from price history.
- `hot_i = 1` iff TTM_EPS_i < 0 AND Return60_i >= PIT-universe 90th percentile Return60 on that date.
- raw = `sum(mcap_i for hot_i)/sum(mcap_i for all valid PIT firms)`.
- Require >=50 valid firms and >=20% universe market-cap coverage; higher is riskier; monthly PIT percentile.

### P7.9 foreign crowding — weight 0.5
- Scope = TWSE ordinary common equities only because source is TWSE MI_QFIIS.
- `ForeignOwn_i = ForeignHeldShares_i / IssuedShares_i` from same-date official MI_QFIIS fields.
- `raw = sum(MarketCap_i*ForeignOwn_i)/sum(MarketCap_i)` over valid TWSE firms.
- MarketCap_i = official same-date close * issued shares available that date.
- Higher is riskier; monthly PIT percentile; monthly change velocity.

## 2. Sensors intentionally left NA / optional in final Job 1 G
Do NOT invent them merely to reach coverage.
- P2.3 homogeneous global funding splice unavailable.
- P2.4 SLOOS vintage package not yet PIT-safe.
- P2.7 official delinquency/default publication-time history unavailable.
- P3.9 historical TAIFEX position route is manual-application-only for this foundation.
- P4.4b historical forward policy trajectory/SEP remains optional NA.
- P5.2 analyst EPS revisions source unresolved.
- P5.4 guidance/orders NLP taxonomy/source unresolved.
- P5.6 semiconductor utilization source-combination unresolved.
- P5.7 standalone capex growth direction is intentionally not scored because high capex is not monotonic risk; P5.8 owns overbuild mismatch.
- P5.9 customer/vendor financing taxonomy unresolved.
- P6.6 consumer composite would duplicate/require extra confidence source; leave NA.
- P6.7 household delinquency exact official homogeneous series unresolved.
- P6.8 bankruptcy/SME stress homogeneous source unresolved.
- P7.6 short-dated/options-warrant second component remains definition/source gap.
- P7.10 funding-mismatch thresholds/taxonomy remain unresolved.

## 3. Final Codex acquisition/materialization scope

Use all existing local caches first. Then in ONE execution attempt every remaining feasible path:

1. P2.5 MI_MARGN: resume 724 valid cached responses; use slow sequential/backoff, current TWSE RWD CSV/JSON and any official CSV download path. Partial panel may be materialized only over an explicitly contiguous valid interval if the source/PIT contract accepts sub-intervals; never pretend it covers the full period.
2. P3.8 T86: acquire official daily T86 and use a denominator with exactly matching TWSE market scope. Prefer official same-date TWSE turnover; if FMTQIK is total TWSE market turnover and matches numerator scope under contract, document that proof before use.
3. P4.1: acquire ALFRED first-release Core PCE/Core CPI vintages and apply frozen formula above.
4. P4.8: acquire ALFRED NFCI first-vintage history and apply frozen release mapping above.
5. P5.3/P5.8: materialize only if PIT filing data already in repo/source catalog can support the frozen formulas without current-report backfill.
6. P5.5: acquire official MOEA export-order original releases and materialize frozen formula.
7. P6.1: use official MOEA industrial-production monthly archive; browser-readable archive is authoritative. If direct CLI is Cloudflare-blocked, use official linked downloadable monthly report/table URLs discovered from archive HTML/browser route; cache original attachments.
8. P6.2: finish the already-cached 128 MOF monthly release pages, acquire their original statistical-table attachments (Excel/ODF), parse total exports, apply frozen formula.
9. P6.3: same strategy as P6.1 using MOEA retail-sales archive and original downloadable tables; apply frozen formula.
10. P6.5: parse the already-cached 108 DGBAS earnings PDFs/releases and materialize frozen formula above using P4.7 CPI as-of joins.
11. P1.6/P1.12-P1.14 and P1.7-P1.11/P1.15: materialize if the existing official OHLC + audited listing/termination chain + any obtainable official constituent/share data satisfy the frozen formulas. Do not block final freeze if constituent-wide official history still cannot be certified; keep those sensors NA with exact reason.
12. P7.1-P7.5/P7.7-P7.9: materialize using the shared PIT universe and newly frozen denominators if official data is obtainable. Official evidence already verified: TWSE BWIBBU historical data since 2005-09-01; MI_QFIIS since 2004-02-11; CBC publishes official 10Y government-bond yield semantics/timing. P7.9 may remain TWSE-only by contract.

## 4. Final validation / freeze rule

This is the last source/formula closure pass for TW-G Job 1.

After materialization:
- regenerate the deterministic 2,194-date ledger;
- report per-sensor terminal status and per-pool/per-year actual coverage;
- report Green/Yellow/Orange/Red, every Red date and route, P1xP3 coupling, Pressure, Recovery Wave1/Wave2 counts;
- explicitly inspect the current single Red event and state whether its route mechanically satisfies the frozen contract; do not tune thresholds based on it;
- run focused tests, full repo suite, deterministic replay/hash, diff check, ownership audit, Rule Audit.

If implementation integrity, PIT, deterministic replay and tests pass, canonicalize TW-G Job 1 foundation as `FROZEN_FOR_JOB1_RESEARCH` even if optional sensors above remain NA. Freeze means formulas/state engine/source manifest for Job 1 research are fixed; it does NOT open 2026 and does NOT authorize Job2. If a true integrity/PIT defect remains, return one consolidated BLOCKED report listing all blockers; do not open another incremental source round automatically.

No threshold/cap optimization. No 2026 outcomes. No Monster50/Rapid20 tuning in this job.
