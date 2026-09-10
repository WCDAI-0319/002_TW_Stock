# Current Status

Status: JOB_1_M50_DATA_FOUNDATION_READY_FOR_GPT_REVIEW

## Current Phase

Job 1 remains open. Monster50 and Rapid20 are independent alpha branches and must be tuned separately. Job 2 remains unauthorized. 2026 remains sealed.

The completed Monster50 data-foundation audit is:
`RESULTS/JOB_1_M50_DATA_FOUNDATION_AUDIT_20260910.md`.

The fixed-rule feature correction rebuilt the research-proxy baseline to 3,098
executable trades and documented 74 holding-path corporate-action crossings.
All-trade results remain `PATH_CA_CONVENTION_PENDING`; the next gate is GPT/user
review of a certified adjusted-price/cash-distribution convention or an explicit
path-clean-only research scope. No follow-on work is authorized.

## Monster50 current baseline — PRE_CA_SAFE provisional evidence

Current research evidence uses `ONE_ACTIVE_POSITION_PER_CODE`:
- 9,410 total triggers;
- 3,073 executable trades;
- 6,282 active-position retriggers preserved for future Job 2;
- mean +1.51%, median -2.08%, win 41.72%, PF 1.27.

Existing non-frozen RET60 Q20/Q40/Q60 results remain historical comparison anchors only until a CA-safe baseline is regenerated.

### Confirmed feature-sequence defect

`apply_post_event_quarantine()` marks an ex-right/ex-dividend event date and following 60 sessions as unsafe. Current Monster50 `build_research_proxy_snapshot()` removes these rows before computing `pct_change(20/60)`, volatility and rolling-volume features. This compresses the per-code timeline and permits the first post-quarantine clean rows to reference pre-event clean rows through the deleted interval.

Correct contract:
1. preserve the full chronological sequence;
2. compute stock rolling features on that full sequence;
3. exclude unsafe signal rows only after stock features exist;
4. compute same-date industry/market aggregates from clean feature-valid constituents only;
5. emit only clean decision-time rows.

Off-by-one: event session t0 through t+60 are ineligible; t+61 is first potentially eligible, and its ret60 must reference t+1 rather than a pre-event price.

All existing Monster50 candidate/tier/performance conclusions remain useful as `PRE_CA_SAFE_DIAGNOSTIC` evidence, not the final research baseline.

## Monster50 architecture after baseline sanitation

The current Run Two D31-style proxy is not a semantic replacement for Run One because Run One D31 consumed future-informed D23 preselected pools. Run Two removed D23 and applied D31-style quantile shapes to a broad universe. Current tier mix is ~97.6% `STRONG_BROAD`, showing the intended tier structure has effectively collapsed.

The next Monster50 architecture therefore requires a fresh PIT-safe upstream quality/ignition layer replacing the role of D23. D31/D36 remains lineage/challenger evidence, not the mandatory architecture center.

Approved search order after CA-safe baseline exists:
- full mother-set PIT-safe feature materialization;
- GOOD-environment alpha/quality discovery;
- Select/ranking architecture validation;
- Entry confirmation refinement;
- Profit/Exit state-machine refinement;
- constrained STRESS parameter surface under the same architecture;
- final all-year candidate frontier.

Preferred final candidate roles remain BALANCED / HIGH_PRECISION / HIGH_CAPTURE, with fewer returned if evidence supports fewer.

## Regime research contract

Research-only opportunity proxies:
- warm-up: 2017;
- GOOD/high-opportunity: 2020, 2021, 2023, 2024, 2025;
- BRIDGE: 2019;
- STRESS: 2018, 2022.

Calendar identity may never be a live rule. A branch may expose common architecture with GOOD and STRESS parameter endpoints and a constrained/interpolated NEUTRAL state. Job 2/G later supplies the decision-time regime severity used to select/interpolate surfaces.

Good-year architecture should be established before weak-year repair so poor environments do not flatten the alpha engine into one mediocre universal parameter set.

## 2017

Available research OHLCV begins in 2017 and the current Monster50 protocol requires 252 prior sessions. Therefore 2017 remains warm-up. Full 2017 scoring requires 2016-or-earlier warm-up data; do not lower the history rule merely to create 2017 trades.

## Rapid20 — independent prerequisites before tuning

Rapid20 remains a separate branch.

### Active-position semantics

Current D46 replay iterates every entry independently and contains no same-code active-position suppression. Therefore the reported 9,599 trades / +0.97% mean / PF 1.13 are not yet position-semantically comparable to corrected Monster50.

Before Rapid20 tuning:
- preserve every trigger;
- apply `ONE_ACTIVE_POSITION_PER_CODE`;
- retain suppressed triggers separately for future Job 2 research;
- recompute aggregate/yearly performance.

### Benchmark corporate-action risk

Rapid20 correctly computes stock rolling features on the full chronological sequence before filtering stock `ca_quarantine_clean`. However its `rs20` construction currently merges the 0050 benchmark `ret20` without requiring the benchmark row itself to be corporate-action clean.

If the raw 0050 price series contains a dividend/corporate-action discontinuity, contaminated benchmark return can propagate into every stock's `rs20` on that date. The Rapid20 correction contract must fail closed when the benchmark return is not clean/valid under the same raw-price convention.

Monster50 and Rapid20 sanitation/tuning must remain separate tasks and separate evidence chains.

## Formal source/PIT state

Research remains proxy-only. Formal freeze still requires certified full-period market/0050 provenance and adjusted/corporate-action price convention. Dated industry intervals do not close those remaining source gates. Run One remains read only.

## Next genuinely execution-dependent facts

Further reasoning alone cannot determine:
- numerical impact of the Monster50 CA-safe feature correction;
- the regenerated Monster50 candidate/trigger/trade baseline after that correction;
- full-universe new feature/candidate search results;
- Rapid20 exact overlap magnitude and corrected performance;
- empirical impact of Rapid20 benchmark CA sanitation.

No Codex execution is currently authorized.
