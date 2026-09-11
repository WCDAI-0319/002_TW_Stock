# Job 1 Monster50 Source and Generator Plan

Status: `FRESH_GENERATOR_GUARDS_IMPLEMENTED_SOURCE_GATE_BLOCKED`

## Current Work

The research label contract is frozen at `MODEL/Monster50/MONSTER50_RESEARCH_LABEL_CONTRACT.md`. The label is a 20-trading-session, next-open-to-subsequent-intraday-high +50% historical outcome. It is restricted to research truth.

## Current Source State

| Dependency | Status | Current action |
| --- | --- | --- |
| Raw market and 0050 | `PENDING_PROVENANCE` | Build a source-manifest validator before materializing historical source batches. |
| Dated industry membership | `PIT_AMBER` | Defer from fresh generator unless a tested feature explicitly consumes it. |
| Corporate-action convention | `PIT_UNVERIFIED` | Keep labels and price features research-only until official event truth is reconciled. |
| Fresh Select/Entry generator | `GUARDS_IMPLEMENTED_SOURCE_UNCERTIFIED` | Label, snapshot, and fixed-rule candidate modules exist with leakage guards; actual certified inputs are still absent. |

## Materialized Source Probe

`M50-0050-TWSE-202501` materializes the official TWSE `STOCK_DAY` response for 0050 in January 2025. The raw response has 15 rows and SHA256 `F1AB65D11E093F4C51FAD8FDADFDF702F1DD9A4F9654D2A4602B72AA99F735FC`. Its local manifest was evaluated by `source_provenance.validate_source_manifest` and remains `BLOCKED` solely because it explicitly declares `PIT_AMBER`.

This demonstrates the acquisition and hash path. It does not provide 2017-2025 coverage, universe OHLCV, a historical availability record, or a corporate-action convention, so it cannot close `raw_market_and_benchmark`.

## Recovery Decision

The old D31 outcome-selected thresholds are not recoverable as a live formula. Run Two will build a new, explicitly labeled candidate generator using only decision-time technical snapshots. It is a candidate implementation, not recovered legacy truth.

## Implemented Checkpoint

- `CODE/monster50/research_label.py` builds the 20-session research label and emits no raw future-price field.
- `CODE/monster50/feature_snapshot.py` builds `ret10`, `ret20`, `vol20`, and volume-ratio features from same-or-earlier observations only. It rejects future labels, MFE/MAE, first-hit fields, return/PnL/NAV fields, accepted trades, revenue radar, D20, and 2026.
- `CODE/monster50/select_entry_generator.py` applies an explicit fixed technical rule and emits only candidate identity plus a canonical rule hash; it performs no label-driven ranking or parameter search.
- `CODE/monster50/source_provenance.py` certifies a source only from complete, explicit provenance fields and `PIT_CERTIFIED` status.

These modules have synthetic guard coverage only. They do not materialize, certify, or evaluate a historical market source.

## Promotion Boundary

No formal scanner, live model, return claim, Job 1 freeze, or Job 2 work is authorized by this checkpoint. Promotion requires certified sources, source-provenance validation, leakage guards, and progressive 2017-2025 validation.
