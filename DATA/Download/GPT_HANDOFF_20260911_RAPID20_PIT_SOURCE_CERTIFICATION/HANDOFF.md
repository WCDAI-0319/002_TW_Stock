# GPT Handoff — Rapid20 PIT Source Certification

Task target: `JOB1-RAPID20-PIT-SOURCE-CERTIFICATION-20260911-25`

Purpose: replace Rapid20's current inherited/legacy `PIT_PROXY_RESEARCH_ONLY` market-source status with a reproducible official 2017-2025 TWSE+TPEx raw-market/PIT source foundation. This is SOURCE CERTIFICATION ONLY. Do not retune thresholds, do not select a new generator, do not run D32/D36 optimization, exits, PnL, NAV, or 2026 outcomes.

## 0. Frozen Rapid20 authority

Canonical generator: `RAPID20-D93-8-GENERATED-SCANNER`.
Benchmark: `0050`.
Signal decision time: after close on session t; any downstream entry remains next tradable open t+1.
2026: sealed.

Frozen features:
- `ret60 = close_t / close_{t-60} - 1`
- `ret10 = close_t / close_{t-10} - 1`
- `ret20 = close_t / close_{t-20} - 1`
- `vol20 = std(daily_close_return, 20 sessions)`
- `vol5_20 = mean(volume,5) / mean(volume,20)`
- `rs20 = stock_ret20 - benchmark_0050_ret20`

Frozen signal gate:
`pit_valid == true AND training_end < signal_date AND lane == RAPID_ONLY_V2 AND ca_quarantine_clean == true AND ret60>=T_ret60 AND ret10>=T_ret10 AND vol20>=T_vol20 AND vol5_20>=T_vol5_20 AND rs20>=T_rs20`.

The five annual threshold values are recovered model parameters. They are NOT to be reoptimized or replaced because official-source features differ from the legacy proxy.

## 1. Frozen recovered threshold chain

Proof SHA256 from recovered Run One authority: `465cfb0d294c4571481be25f26e4638f1e26b289627a30db496aa85d3b2bf205`.
Method label: `PIT_PRIOR_CALENDAR_YEARS`.

Columns in each row: `[ret60, ret10, vol20, vol5_20, rs20, training_start, training_end]`.

- 2018: `[0.36477905511856096, 0.11320757865905762, 0.048567749653011555, 2.0386333107948307, 0.37784796357154893, 2017-01-03, 2017-12-31]`
- 2019: `[0.32068967819213867, 0.11423850655555708, 0.051356258336454685, 2.0248446464538574, 0.3846159386634828, 2017-01-03, 2018-12-31]`
- 2020: `[0.3297872543334961, 0.11191332340240479, 0.0492927560582757, 2.027970933914184, 0.36214978098869266, 2017-01-03, 2019-12-31]`
- 2021: `[0.3862302005290985, 0.1297280192375183, 0.05356277246028185, 2.0395633578300476, 0.4037366956472397, 2017-01-03, 2020-12-31]`
- 2022: `[0.4145640373229964, 0.13784985542297312, 0.05561681911349292, 2.0511594772338855, 0.44144685983657844, 2017-01-03, 2021-12-31]`
- 2023: `[0.39215683937072754, 0.13409960269927979, 0.05514700207859252, 2.0474663853645314, 0.42862506866455075, 2017-01-03, 2022-12-31]`
- 2024: `[0.39929330348968506, 0.13364052772521973, 0.05450301319360729, 2.0567120552062983, 0.42837557315826147, 2017-01-03, 2023-12-31]`
- 2025: `[0.37881212681531895, 0.12918932437896727, 0.053888507149219505, 2.053958535194397, 0.41036108599090576, 2017-01-03, 2024-12-31]`

For each signal in calendar year Y, use the frozen Y row. Assert `training_end < signal_date` for every emitted signal. Do not derive 2026 thresholds or inspect 2026 outcomes.

## 2. Official raw OHLCV source authority

### TWSE ordinary common stocks
Primary bulk daily route: TWSE Daily Trading Report / `MI_INDEX`, CSV/JSON daily market table, official exchange history. Parse the per-security trading table only.
Fallback validation route: TWSE `Individual Stock Day Trading Information` / STOCK_DAY, official history available since 2010-01-04, CSV; use it to spot-check bulk values and only as a fallback where bulk output is unavailable.
Required fields: security code, trade date, volume, open, high, low, close. Preserve official raw unadjusted values.

### TPEx ordinary common stocks
Primary route: TPEx `Daily Stock Quotes` / Mainboard daily quotes, official daily CSV, history available since 2007-01. Required fields: code, date, volume, open, high, low, close. Preserve official raw unadjusted values.
Per-stock fallback: TPEx `Daily Stock Info`, official history available since 1994-01.

### Session/presence rule
A security can contribute on date t only if:
1. it is an ordinary common equity on the appropriate TWSE/TPEx main board for t under the dated listing/delisting/transfer chain;
2. official daily market row exists for t;
3. close > 0 and volume >= 0;
4. no forbidden instrument type (ETF, ETN, warrant, preferred, TDR, fund, CB, non-common instrument).

Do NOT use the Monster50 448-code industry interval set as the Rapid20 market universe. Rapid20 needs an independent full-market ordinary-equity lifecycle. Official listing/delisting sources plus daily quote presence must be used. TWSE has yearly new-listing and delisted-company CSVs; TPEx has applying/listing information, delisted-company history, and annual Fact Book listing changes. Existing repo market/listing masters may be reused only after proving they reproduce these official lifecycle facts.

Transfers between TPEx and TWSE are continuous company identity but must close the old market interval and open the new market interval; never double-count the same code/date.

## 3. Corporate-action raw-price quarantine

The stock feature convention remains raw official close/volume, not back-adjusted vendor history. Therefore every price-discontinuity corporate action must be quarantined.

Official event families:

TWSE:
- ex-right/ex-dividend calculation result `TWT49U`, public history since 2003-05-05;
- capital-reduction resumption reference price `TWTAUU`, public history since 2011-01-01;
- change-of-par-value resumption reference price `TWTB8U`;
- any additional official common-stock split/merge/resumption event that mechanically changes the price scale must enter the same event ledger.

TPEx:
- ex-right/ex-dividend calculation result, public history since 2008-01-02;
- capital-reduction reference price, public history since 2013-01;
- change-of-par-value reference price;
- capital increase/reduction common-share announcements where needed to reconcile the above event dates.

### Exact quarantine semantics
For a stock event on trading session e, mark `ca_quarantine_clean=false` on session e and the NEXT 60 trading sessions for that code. This is intentionally 61 rows including e. Reason: on e+60, a `ret60` window still begins on the event session; the first session whose 60-session raw-price window no longer spans e is e+61.

This matches the current `apply_post_event_quarantine(..., sessions=60)` behavior and should be frozen explicitly, not treated as an off-by-one bug.

If an event is known but its required event date cannot be uniquely mapped, fail closed for that code/window. Do not infer adjusted prices.

## 4. Benchmark 0050 source and corporate-action convention

Benchmark identity is frozen as ETF code `0050`; do not replace it with TAIEX/Taiwan50 index.

Official source: TWSE official 0050 daily history (STOCK_DAY or ETF Daily Trading Data). 2017-2025 is within official coverage.

0050 cash distributions mechanically gap the raw close and would distort `rs20` market-wide. Do NOT simply use raw `0050 close.shift(20)` across a distribution event.

Build a PIT-safe continuity benchmark series:
- ordinary day daily factor = `close_t / close_{t-1}`;
- official 0050 ex-dividend/ex-right event day daily factor = `close_t / official_event_reference_price_t` (or the mathematically identical official prior-close-minus-distribution reference where the official table supplies it);
- chain these factors into `benchmark_continuity_close` with arbitrary base 1.0;
- `benchmark_ret20 = benchmark_continuity_close_t / benchmark_continuity_close_{t-20} - 1`.

Use only official TWSE ETF dividend/ex-right/reference data known by the event date. No future distribution values. If an event cannot be reconciled to an official reference price, benchmark_ret20 is NA for every signal date whose 20-session benchmark window spans it.

Stock ret60/ret10/ret20 remain raw-price features plus stock-specific 60-session quarantine; only 0050 receives this continuity treatment because a benchmark distribution would otherwise contaminate every stock simultaneously.

## 5. Feature/PIT rules

All features are evaluated using data through signal close t only.
- no t+1 open/high/low/close in feature generation;
- no future labels, MFE/MAE, realized PnL, NAV, or future corporate actions;
- rolling windows count that security's valid trading sessions, not calendar days;
- no forward fill of suspended/missing closes or volume;
- `daily_return = close_t/close_{t-1}-1` only when both are consecutive valid observed trading rows for that security and the raw-price window is CA-clean;
- if denominator mean20(volume)==0, `vol5_20=NA`;
- `rs20` requires a valid same-date benchmark_ret20.

A signal row is eligible only after all five frozen features are finite, the stock CA flag is clean, the dated ordinary-equity lifecycle is valid, and the frozen threshold row for that calendar year exists.

## 6. Source-certification tests

Mandatory tests/audits:
1. source identity, retrieval path, raw-byte SHA256, schema and units for every acquired source family;
2. TWSE/TPEx date/code uniqueness after canonicalization;
3. OHLC integrity (`high>=max(open,close,low)`, `low<=min(open,close,high)`), positive close, nonnegative volume;
4. no duplicate same code/date across markets after transfer reconciliation;
5. ordinary-common-stock filtering proof with explicit excluded instrument counts;
6. listing/delisting/transfer interval validity on every retained code/date;
7. CA event ledger coverage for both markets and exact e..e+60 quarantine tests;
8. benchmark 0050 event-day continuity tests and proof that raw ex-dividend gap is not injected into rs20;
9. no 2026 market rows or outcomes;
10. annual threshold table loaded verbatim and hash/values compared to the recovered authority; no threshold search;
11. for every emitted candidate, `training_end < signal_date`;
12. deterministic replay/hash;
13. compare official rebuilt features against the legacy proxy on overlapping CA-clean rows: report feature deltas and signal-overlap diagnostics. Differences are diagnostic only and MUST NOT cause threshold retuning;
14. full repo tests, `git diff --check`, ownership audit, Rule Audit unresolved=0.

## 7. Required outputs

Produce a concise certification package containing:
- official source manifest and raw cache inventory;
- full-market lifecycle/universe audit;
- corporate-action event ledger and quarantine audit;
- 0050 continuity-source audit;
- certified 2017-2025 Rapid20 feature panel or reproducible materializer;
- frozen threshold table with provenance/hash and training boundaries;
- annual source coverage and candidate counts (2018-2025 only; no outcome performance);
- official-vs-legacy feature/signal overlap diagnostics;
- exact remaining source gaps, if any.

Do not promote D32/D36, exits, or portfolio behavior in this task.

## 8. Acceptance / completion

PASS only if official source lineage and PIT timing are reproducible, full-market ordinary-equity universe is fail-closed, corporate-action handling is complete enough for the retained valid intervals, 0050 benchmark corporate actions cannot contaminate rs20, frozen thresholds are unchanged, deterministic replay passes, and audits pass.

End exactly one:
- `RAPID20_PIT_SOURCE_CERTIFIED_READY_FOR_JOB1_REBUILD`
- `RAPID20_PIT_SOURCE_CERTIFICATION_BLOCKED`

Push and STOP. No automatic next job.