status: READY
watcher_execution: MANUAL
task_id: JOB1-INDUSTRY-LIFECYCLE-20260910-01
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input

## Job 1 — Monster50 residual industry lifecycle closure

### Objective
Fix the dated market/industry materialization chain and rerun Job 1 coverage until:

`missing_historical_tradable_security_date_industry = 0`

This is the only completion gate for this dispatch.

### Scope
Work only on Job 1 Monster50 dated industry reconstruction and the minimum tests/data materialization required for it.

Do **not** start Job 2, tune Monster50/Rapid20, replay trades, alter model authority, or touch 2026 holdout data.

### Read first
Read current project authority in normal order, then:

- `CODE/monster50/materialize_industry_intervals.py`
- `CODE/monster50/industry_intervals.py`
- `DATA/derived/monster50_job1/industry_intervals_2017_2025_audit.json`
- `DATA/derived/monster50_job1/industry_reconstruction_20260909/listing_initial_industry_2017_2025_compact.csv`
- `DATA/derived/monster50_job1/industry_reconstruction_20260909/industry_change_events_2017_2025_audited_compact.csv`
- `DATA/derived/monster50_job1/industry_reconstruction_20260909/tpex_termination_2017_2025_compact.csv`
- `DATA/derived/monster50_job1/industry_reconstruction_20260909/industry_anchor_2025_immutable_compact.csv`

Run One remains read-only evidence. Its hashed official dated industry seeds are relevant for pre-2017 listings:

- `DATA/raw/monster50_pit/seed_snapshots/TWSE_2017-01-03/`
- `DATA/raw/monster50_pit/seed_snapshots/TPEX_2017-01-03/`

### Root cause already established
Do not treat the old `112540 missing` number as data truth.

The current materializer has structural lifecycle defects:

1. `materialize_industry_intervals.py` does not consume `tpex_termination_2017_2025_compact.csv`.
2. `_coverage_gaps()` reduces market identity to `code -> one market`; codes that transfer TPEX -> TWSE become ambiguous and are marked unmapped.
3. The entity universe is effectively `2025 anchor ∪ post-2017 listing`, so pre-2017 companies terminated before the 2025 anchor can disappear even when historical source evidence exists.
4. Coverage must resolve market by **dated lifecycle interval**, not static code identity.

The old audit list actually contains 124 residual codes, not 120.

### Required architecture
Implement the minimum lifecycle-aware chain:

`presence(date, code)` → dated market lifecycle interval → dated industry interval → coverage audit

Do not use `code -> single market`.

For each `(code, market)` lifecycle:

- establish `valid_from` from window start or listing/transfer date;
- establish `valid_to` from termination/transfer/window end;
- seed industry from the dated 2017 official snapshot for securities already trading at the start of the window, or from the existing listing-initial table for later listings/transfers;
- apply `industry_change_events_2017_2025_audited_compact.csv` inside that lifecycle;
- split intervals exactly at effective dates;
- preserve source/evidence provenance;
- fail closed on overlap, uncovered tradable dates, unresolved market, or old-industry mismatch.

### Lifecycle evidence to consume
TPEx termination source already in repo covers most delisted/transfer residuals. It must become an actual materializer input, not dead data.

Also materialize/consume the official TWSE terminated-listing lifecycle for residual codes no longer in the 2025 anchor. Retain provenance.

Known special lifecycle cases that must be correct:

- `1597`: TPEX -> TWSE on `2020-12-23`; TWSE listing-initial industry `05 / 電機機械`.
- `6472`: TPEX listing `2017-04-19`, TPEX -> TWSE `2023-12-19`; industry `22 / 生技醫療業`.
- `6589`: TPEX listing `2019-06-28`, TPEX -> TWSE `2025-07-21`; industry `22 / 生技醫療業`.
- `8462`: TPEX -> TWSE `2019-03-15`; historical industry `16 / 觀光事業`, then `37 / 運動休閒` from `2023-07-03`.
- `6873`: not a TPEX transfer. TWSE Innovation Board first listing `2023-03-06`, industry `20 / 其他`, reclassified to `35 / 綠能環保` on `2023-07-03`, then Innovation Board -> Main Board on `2024-09-26` with market still TWSE.
- `3452` and `8913`: verify/materialize omitted TPEx termination lifecycle from official evidence.

### Historical industry event checks
At minimum verify these residual chains:

- `6107`: TPEX `電子零組件業 -> 電子通路業`, effective `2017-07-01`.
- `2358`: TWSE `電腦及週邊設備業 -> 其他`, effective `2017-07-01`.
- `4965`: TPEX `資訊服務業 -> 電子商務業`, effective `2018-03-12`.
- `2443`: TWSE `電子零組件業 -> 其他`, effective `2018-07-01`.
- `1592`: TWSE `電機機械 -> 汽車工業`, effective `2019-07-01`.
- `8420`: TPEX `其他 -> 運動休閒`, effective `2023-07-03`.
- `8476`: TPEX `其他 -> 綠能環保`, effective `2023-07-03`, then later TPEX -> TWSE.
- `5306`: TWSE `其他 -> 運動休閒`, effective `2023-07-03` after TPEX -> TWSE transfer.
- `6873`: TWSE `其他 -> 綠能環保`, effective `2023-07-03`.
- `8462`: TWSE `觀光事業 -> 運動休閒`, effective `2023-07-03`.
- `4712`: TPEX `食品工業 -> 其他`, effective `2024-06-03`.

### Tests required before rerun
Add/adjust focused tests first, then implementation. Tests must prove:

1. pre-2017 code terminated before 2025 still gets valid historical industry;
2. TPEX -> TWSE code resolves market by date rather than becoming ambiguous;
3. industry reclassification splits exact non-overlapping intervals;
4. transfer + later industry event works on the new market;
5. same-market board transfer (`6873`) creates no false TPEX lifecycle;
6. coverage fails closed on true gaps/overlaps;
7. 2026 remains sealed.

### Completion gate
Regenerate formal Job 1 industry intervals and audit against protected 2017-2025 presence.

Required:

- `missing_historical_tradable_security_date_industry = 0`
- `unmapped_codes = []`
- no lifecycle overlap
- no tradable-date gap
- no silent current-industry backfill
- no unresolved source conflict
- relevant tests pass
- 2026 holdout untouched

If non-zero, do **not** declare completion. Produce:

`code, date_range, expected_market, failure_class, missing_source_or_logic, evidence_checked, next_fix`

and continue only within this Job 1 lifecycle/industry scope until zero or a genuinely external blocker is proven.

### Output
On success report concisely:

- files changed/materialized;
- tests run/pass count;
- final interval count;
- final coverage metrics;
- explicit `missing_historical_tradable_security_date_industry = 0` and `unmapped_codes = []`;
- any source weaker than official-primary and why.

Do not advance to the next job without user approval.
