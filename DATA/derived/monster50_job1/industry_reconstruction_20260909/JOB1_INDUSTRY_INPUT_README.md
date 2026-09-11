# Job 1 Industry Reconstruction Input Package

Status: `USER_APPROVED_VERSIONED_PIT_RECONSTRUCTION_INPUT`

Purpose: provide the exact industry-side source inputs needed to rebuild dated historical industry membership for Monster50 Job 1 without using present-day/static backfill.

## Use as source truth

1. `industry_anchor_2025_immutable_compact.csv`
   - Immutable MOPS company-master anchors captured from Internet Archive.
   - TWSE anchor date: 2025-08-16.
   - TPEx anchor date: 2025-04-13.
   - Fields: market, anchor_date, code, industry_code.
   - This is the anchor for industry classification state.

2. `industry_code_name_map_2025.csv`
   - Market-specific industry code -> category-name mapping for decoding the immutable anchors.

3. `industry_change_events_2017_2025_audited_compact.csv`
   - 206 dated industry reclassification events.
   - Preserve `evidence_grade`.
   - 167 rows are official-primary and 39 are secondary-corroborated in the audited source set.
   - User explicitly approved this versioned reconstruction package for Job 1 execution; do not relabel secondary evidence as official-primary.

4. `listing_initial_industry_2017_2025_compact.csv`
   - 448 post-2017 market listing segments, including recovered round-trip / market-transfer segments.
   - Provides listing date and initial classification seed where a security/market segment begins after the 2017 boundary.

5. `tpex_termination_2017_2025_compact.csv`
   - TPEx 2017-2025 termination ledger for survivorship/round-trip integrity checks.
   - Trading presence should ultimately be clipped by the approved raw OHLCV/universe source, not by blindly extending classification intervals.

6. Audit files:
   - `industry_change_event_coverage_audit_2017_2025.csv`
   - `listing_initial_industry_2017_2025_audit.csv`

## Critical PIT correction

Do NOT treat industry labels returned by TWSE/TPEx historical-date PE/category query endpoints as historical industry truth.

Those endpoints use the requested date for trading/valuation data, but industry membership can reflect later/current classification. A concrete sanity example is TPEx 7718: an official 2026 announcement changes it from Steel to Electrical Machinery effective 2026-06-01, yet the historical-date endpoint can already show the later category for a 2025 date.

Therefore any previously generated:
- `industry_snapshot_2017_reconstructed.csv`
- `industry_snapshot_2025_reconciled.csv`
that used historical-date PE/category-query industry labels are superseded for classification truth.

They may be used only as auxiliary historical-presence diagnostics if the implementation independently verifies that use.

## Required reconstruction semantics

- Build industry state from immutable 2025 anchor + dated change events, reversing events for earlier dates.
- For listing segments after the 2017 boundary, use listing date/initial industry and apply subsequent events.
- Normalize label-only aliases without inventing a classification transition:
  - `其他業` == `其他`
  - `觀光事業` == `觀光餐旅` for stable grouping identity across taxonomy wording change
  - `電子商務` == `電子商務業` as a label alias only; do NOT collapse `電子商務` into `數位雲端` unless a dated event says so.
  - `金融保險/金融業` must resolve market-specifically (TWSE=`金融保險`, TPEx=`金融業`).
- Build `industry_intervals_2017_2025.csv` with `valid_from` / `valid_to`.
- Validate no interval gaps/overlaps per market+code and no event-chain conflicts after documented label normalization.
- Join against the approved raw OHLCV/universe and report any tradable security-date lacking industry membership.
- Closure target: `missing_historical_tradable_security_date_industry = 0`.
- Do not use 2026 strategy outcome data.
- Do not use present-day/static industry backfill.

## Job 1 implication

This package removes the old “no dated-industry source supplied” blocker by explicit user authorization of this versioned reconstruction chain. It does not waive verification: Codex must materialize intervals, check raw-OHLCV coverage, preserve evidence grades, then run Monster50 source-generated Job 1 validation.

No Job 2 work is authorized.
