# Monster50 Research Label Contract

Status: `FROZEN_FOR_RESEARCH_ONLY_PENDING_PRICE_CERTIFICATION`

## Purpose

This contract defines the historical Monster50 mother-set label for Run Two research. It is evaluation truth only. It never becomes a Select, Entry, rank, source-gate, or live feature input.

## Frozen Development Convention

| Item | Contract |
| --- | --- |
| Signal date | Trading-day close on `t`; no information after that close is available to Select/Entry. |
| Entry reference | Next tradable session open, `open[t+1]`. |
| Horizon | The next 20 trading sessions, `t+1` through `t+20`; this is the current development meaning of one month. |
| Outcome | `max(high[t+1:t+20]) / open[t+1] - 1 >= 0.50`. |
| First hit | The earliest session in the complete horizon whose intraday high reaches `open[t+1] * 1.50`. |
| Completeness | A label is valid only when all 20 future sessions are observable. |
| Duplicate events | Each `(date, code)` is an independent research observation. Overlapping positive windows are retained for research recall; no live trade ledger is implied. |
| Development window | `2017-01-01` through `2025-12-31`; 2026 rows and outcomes are rejected. |

## Price and Corporate-Action Boundary

The convention above is frozen from the latest recoverable current-lineage research code, which uses next-open and subsequent raw intraday-high fields. The corporate-action-adjusted or raw-price source convention is not yet certified. Therefore every output is `RESEARCH_LABEL_ONLY_PENDING_PRICE_CERTIFICATION`; it must not make a formal performance claim or certify `raw_market_and_benchmark` / `corporate_action_price_convention`.

When an official price/corporate-action source is materialized, the same declared convention must be applied consistently to `open` and `high`. Splits, capital reductions, rights issues, suspensions, listings, and delistings require event evidence. A missing session, unavailable reference open, non-positive price, or incomplete future window produces no valid label.

## Alternatives Considered

| Alternative | Disposition |
| --- | --- |
| Calendar-month horizon | Not selected: current recoverable implementation specifies sessions, not calendar boundaries. |
| 10 trading sessions | Diagnostic alternative only; it is not the current one-month convention. |
| 40 trading sessions | Extended diagnostic outcome only; it is not the mother-set definition. |
| Close-to-close return | Not selected: current recoverable implementation explicitly uses next tradable open as the entry reference. |

## Leakage Rule

`label_hit_50pct`, `label_max_forward_return`, `label_first_hit_session`, future highs, and future-window completeness may exist only in label-truth or evaluation tables. Feature snapshot and candidate-generator modules must reject them, together with MFE, MAE, PnL, NAV, accepted legacy trades, D20 fields, and 2026 records.

## Evidence

Targeted read-only evidence: `C:\Users\User\Desktop\OPEN_AI\飆股\CODE\n100_replay\monster50_label_first_selection.py`, function `label_next_open_target_windows`. The old implementation is `NON_PIT_DIAGNOSTIC_ONLY`; this contract preserves its label semantics without promoting its diagnostic candidate-selection rules.
