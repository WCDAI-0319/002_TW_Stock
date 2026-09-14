# Monster50 D31/D36 Outcome-Independent Research Protocol

Date: 2026-09-14

Status: `FROZEN_RESEARCH_ONLY_PROTOCOL`

## Problem Brief

The formal Monster50 source lane remains blocked: the current dependency manifest still requires `PIT_CERTIFIED` market/0050 and corporate-action foundations, and `fresh_select_entry_generator` remains unresolved. User policy permits only free, censored 2017-2025 research. The recovered D23 pool identities, D30 thresholds, and D36 exclusions were outcome-selected and remain archival/diagnostic only.

This protocol creates one bounded candidate-stream hypothesis, not a deployed Select/Entry rule. Its primary scope is a deterministic decision-time stream; its secondary scope is exactly one post-freeze descriptive label diagnostic on CA-admissible paths. Profit/Exit, G/F1, Rapid20, allocation, NAV, and 2026 are frozen and outside scope.

## Authority And Status

This protocol operates only under `MODEL/Monster50/MONSTER50_FREE_ONLY_RESEARCH_BOUNDARY.md`. Formal gate ownership remains exclusively with `CURRENT_REBUILT_DEPENDENCY_MANIFEST.json`; CA economics and fail-closed meanings remain exclusively with `MONSTER50_CA_PATH_CONVENTION.md`. This document neither changes a formal dependency nor resolves `fresh_select_entry_generator`.

Every stream row and diagnostic is labeled:

`RESEARCH_ONLY — PIT_PROXY_RESEARCH_ONLY — CA_CENSORED — OUTCOME_INDEPENDENT_CANDIDATE_STREAM`

`PIT_AMBER` route probes are not substituted into this replay. The retained full-period source is only `PIT_PROXY_RESEARCH_ONLY`; it is not formal validation, production, freeze, release, unbiased-performance, full-universe, or CA-safe evidence.

## Frozen Protocol Identity

| Field | Value |
| --- | --- |
| Protocol ID | `M50-R2-D31D36-RESEARCH-PROTOCOL-V1` |
| Generator module | `CODE/monster50/d31_d36_research_protocol.py` |
| Range | `2017-01-01` through `2025-12-31`, inclusive |
| 2026 handling | reject before candidate generation or diagnostic join |
| Canonical configuration JSON | `{"max_candidates_per_day":5,"min_history_rows":252,"min_history_sessions":252,"strong_industry_rs20_quantile":0.75,"strong_stock_vs_ind20_quantile":0.75,"strong_vol20_quantile":0.5,"weak_ret20_quantile":0.5,"weak_ret60_quantile":0.5,"weak_vol5_20_quantile":0.5}` |
| Configuration SHA-256 | `a1558bc14d73587958093d8c8e3c14e677b155c16867cd8f6e94ad1f35163b54` |

The generator must canonicalize exactly that JSON (sorted ASCII keys and compact separators) before hashing. A mismatch fails replay rather than silently changing the protocol.

## Decision-Time Input Contract

The generator accepts exactly these attested decision-time fields: `date`, `code`, `industry_rs20`, `stock_vs_ind20`, `vol20`, `ret60`, `vol5_20`, `ret20`, and `decision_time_only`.

- All feature values are finite numeric values calculated from information available no later than the signal-date close.
- Dated industry membership is the preserved dated `PASS` reconstruction; no static backfill is permitted.
- The candidate generator accepts no corporate-action-path, label, forward-return, MFE, MAE, PnL, NAV, accepted-trade, D20, or other unlisted column. It rejects any such input rather than ignoring it.
- No monthly revenue input is used. No 0050/market source is relabelled or promoted.

## Outcome-Independent Rule

The rule was fixed in this document before any label outcome is joined. It uses the complete already-materialized D31 decision-time technical feature schema, but does not reuse D23 pools, D30 numeric thresholds, or D36 exclusions. It is a transparent new research hypothesis chosen by structural simplicity, not by a historical hit rate, return, MFE/MAE, PnL/NAV, legacy-accepted trade, or label search.

For each signal date, every threshold is calculated from rows strictly before that date. The first row on a date carries the threshold forward to all rows on that date; same-date values never enter their own thresholds. A row is eligible only after at least 252 prior rows and 252 prior sessions.

| Tier | Decision-time condition | Non-outcome rationale |
| --- | --- | --- |
| `STRONG_RESEARCH` | `industry_rs20 >= prior 75th percentile` AND `stock_vs_ind20 >= prior 75th percentile` AND `vol20 <= prior median` | Equal, explicit relative-strength conditions plus a median volatility constraint form one simple high-strength / non-extreme-volatility hypothesis. The values are distributional landmarks, not fit parameters. |
| `WEAK_RESEARCH` | `ret60 >= prior median` AND `ret20 >= prior median` AND `vol5_20 >= prior median` | Equal, explicit medium/short observed-return and volume-ratio conditions form a broader decision-time hypothesis. Medians avoid a searched numeric cut-off. |

The feature directions, tier conditions, quantiles, 252-session warmup, and five-candidate cap were selected once for transparent symmetry and bounded research throughput. No alternatives are generated or outcome-ranked in this task.

## D31/D36 Stream Assembly

`STRONG_RESEARCH` precedes `WEAK_RESEARCH` for an overlapping `(date, code)`. Then de-duplicate on `(date, code)`, keep the stronger tier, sort by tier precedence and ascending code, and retain at most five candidates per date. Code is only a deterministic tie-break; no return, price, label, or outcome ranks candidates after tier assignment. There are no D36 historical exclusions: all recovered D36 exclusions remain diagnostic-only because their adoption was outcome-selected.

Missing, non-finite, non-attested, out-of-range, or unlisted inputs are rejected before generation. The output includes the protocol ID/configuration SHA, decision-time attestation, source-PIT label, and the research/censor label above.

## Corporate-Action Separation

Candidate generation and ranking cannot receive a CA censor field or learn that a future source-missing corporate action will occur. After the candidate stream is durably materialized, a separate evaluation-only operation applies the strict entitlement window `entry_date < event_date <= horizon_end`.

All crossings of the existing 111 `CA_SOURCE_MISSING_FAIL_CLOSED` events are excluded. The known global residual framework remains 70 strict trade paths and 250 strict label paths; this protocol reports its own candidate-label intersection rather than changing either global count. No event term, economic return, or label is inferred for a censored path. Censor status is never an entry feature.

## One-Shot Post-Freeze Diagnostic

Only after the protocol/configuration SHA and candidate artifact are durably written may the frozen research-label contract be joined to uncensored candidate-label paths. The single diagnostic may report candidate counts, per-year density, admissible/censored counts, and research-label hit rate/recall. It must retain the visible research/PIT/censor label and cannot alter this protocol in JOB67R. Any formula-family or parameter change requires a separately authorized task that freezes its protocol before inspecting its own outcomes.

## Formal Boundary

This protocol must not mark `fresh_select_entry_generator` resolved, promote a proxy or amber row to `PIT_CERTIFIED`, trigger a source acquisition, use a paid route, authorize Job 2+, or make a formal performance/release claim. A poor or attractive diagnostic is research evidence only and cannot retune this protocol.
