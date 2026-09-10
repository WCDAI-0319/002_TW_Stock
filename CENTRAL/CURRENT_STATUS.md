# Current Status

Status: JOB_1_M50_CA_FEATURE_AUDIT_READY

## Current Phase

Job 1 remains open. Monster50 and Rapid20 are independent alpha branches and must be tuned separately. Job 2 remains unauthorized. 2026 remains sealed.

GPT completed the current architecture/regime prework in `CENTRAL/DISCUSSION_BRIEF.md`. The next executable work is deliberately narrow: correct/audit Monster50 corporate-action feature-window semantics before any further model tuning.

## Monster50 current baseline — provisional pending CA feature audit

Current research evidence uses `ONE_ACTIVE_POSITION_PER_CODE`:
- 9,410 total triggers;
- 3,073 executable trades;
- 6,282 active-position retriggers preserved for future Job 2;
- mean +1.51%, median -2.08%, win 41.72%, PF 1.27.

Existing non-frozen RET60 challengers remain historical comparison anchors only.

### Newly identified feature-window defect risk

`apply_post_event_quarantine()` correctly marks an ex-right/ex-dividend event date and following 60 sessions as unsafe. However the current Monster50 `build_research_proxy_snapshot()` first removes the quarantined rows and only then computes `pct_change(20/60)`, volatility and rolling-volume features on the compressed clean-row sequence.

This can bridge directly from a post-quarantine row to pre-event prices through the deleted gap, defeating the intended rule that a technical window must not cross a corporate-action event.

Rapid20's feature builder does not have this exact ordering problem: it computes rolling features on the full chronological rows first and filters `ca_quarantine_clean` later in Entry generation.

Therefore all existing Monster50 candidate/tier/performance conclusions remain useful diagnostic evidence but must be treated as provisional until the corrected feature sequence is replayed.

## Monster50 architecture prework after the audit

The current Run Two D31-style proxy is not a semantically faithful replacement for Run One because Run One D31 consumed future-informed D23 preselected pools. Run Two removed D23 and applied D31-style quantile shapes to a broad universe. Current tier mix is ~97.6% `STRONG_BROAD`, indicating the intended structure has collapsed.

After the CA feature audit, the next Monster50 research architecture is a fresh PIT-safe upstream quality/ignition pool replacing D23, followed by independent quality ranking, Entry confirmation and Profit/Exit refinement. D31/D36 remains lineage/challenger evidence rather than the mandatory architecture center.

## Regime research contract

Current research-only partitions:
- warm-up: 2017;
- alpha/high-opportunity: 2020, 2021, 2023, 2024, 2025;
- bridge/neutral: 2019;
- stress: 2018, 2022.

Calendar identity may never be a live rule. A branch may eventually expose up to three parameter surfaces (GOOD / NEUTRAL / STRESS) under one common architecture. Job 1 reports surfaces separately; Job 2/G later selects/interpolates them using decision-time observable regime state.

## 2017

Available legacy/research OHLCV begins in 2017 and the current protocol requires 252 prior sessions. Therefore 2017 is warm-up. Full 2017 scoring would require a new 2016-or-earlier warm-up source; do not lower the history rule simply to manufacture 2017 trades.

## Rapid20

Rapid20 remains separate. Its D46 replay currently iterates every entry independently and contains no same-code active-position suppression, so the reported 9,599 trades / +0.97% mean / PF 1.13 are not yet position-semantically comparable to corrected Monster50. The actual overlap magnitude requires a later Rapid20-specific ledger audit before Rapid20 tuning.

## Formal source/PIT state

Research remains proxy-only. Formal freeze still requires certified full-period market/0050 provenance and adjusted/corporate-action price convention. Run One remains read only.
