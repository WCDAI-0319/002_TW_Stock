# Job 1 Monster50 Free PIT Industry Reconstruction Contract

Status: `DISPATCH_CONTRACT`

## Purpose

Repair the primary Monster50 source blocker by reconstructing a 2017-2025 point-in-time industry-membership interval table from **free, public, official sources** where possible.

This is a **data reconstruction / source certification job only**. Do not run Monster50 model research, Select/Entry tuning, replay/backtest, optimization, Stage A/B/C, Job 2, or 2026 work.

## Governing Principle

Do **not** attempt to download daily industry snapshots for every date unless required. Use the minimum sufficient PIT reconstruction:

`baseline snapshot + dated industry-change events + listing/market-entry events + ending snapshot reconciliation -> valid_from/valid_to intervals`

The objective is not to reproduce today's taxonomy backward. The objective is to reconstruct what classification was effective at each historical decision date.

## Scope

- Market: Taiwan listed and OTC stocks needed by the Monster50 universe.
- Period: 2017-01-01 through 2025-12-31 only.
- Run One: read only.
- Run Two: write allowed.
- 2026: sealed.
- No commercial/paid source purchase in this job.

## Official Source Priority

Use official/public sources in this order unless a source is unavailable for a required record:

1. TWSE official announcements / historical company-basic data / listing records.
2. TPEx official announcements / historical company-basic data / listing records.
3. Taiwan government open-data portals that reproduce official TWSE/TPEx company-basic or industry data.
4. Other official regulator/exchange publications only if required to close a specific conflict.

Do not use blogs, current broker classifications, Wikipedia, finance portals, or present-day industry mappings as source truth.

## Reconstruction Design

### A. Baseline

Obtain the earliest credible 2017 baseline classification snapshot for the required universe.

Required baseline fields:

- `code`
- `market`
- `industry_code` when available
- `industry_name`
- `snapshot_date`
- `source_url_or_official_id`
- `retrieved_at`
- `source_type`

If a 2017-01-01 exact snapshot is unavailable, use the earliest 2017 official snapshot and explicitly flag stocks requiring listing/event backfill before that snapshot.

### B. Change-event ledger

Search official TWSE/TPEx sources for 2017-2025 industry-classification change events.

Each event row must include:

- `code`
- `market`
- `old_industry_code/name` if published
- `new_industry_code/name`
- `announcement_date`
- `effective_date`
- `source_url_or_official_id`
- `source_type`
- `event_confidence`
- `notes`

The effective date controls `valid_from`. Announcement date controls `available_at` / PIT evidence. Never replace effective date with retrieval date.

### C. Listing / market-entry events

For stocks entering the required universe after the baseline, capture the industry classification effective on first eligible trading/listing date.

Required fields:

- `code`
- `market`
- `listing_or_entry_date`
- `industry_code/name_at_entry`
- `announcement_or_source_date`
- `source_url_or_official_id`

Delisted names must remain in historical intervals; do not drop them because they are absent today.

### D. Ending snapshot reconciliation

Obtain a credible official 2025 ending snapshot and compare the reconstructed final classification for each surviving code against that snapshot.

Every code must receive one reconciliation state:

- `MATCH`
- `MATCH_AFTER_DOCUMENTED_CHANGE`
- `END_SNAPSHOT_MISSING`
- `RECONSTRUCTION_MISSING`
- `SOURCE_CONFLICT`
- `REQUIRES_MANUAL_REVIEW`

Do not silently overwrite a reconstructed chain to force the 2025 snapshot to match.

## Final Interval Schema

Create:

`DATA/derived/MONSTER50_PIT_INDUSTRY_RECONSTRUCTION_2017_2025/industry_intervals_2017_2025.csv`

Required columns:

- `code`
- `market`
- `industry_code`
- `industry_name`
- `valid_from`
- `valid_to`
- `announcement_date`
- `available_at`
- `source_url_or_official_id`
- `source_type`
- `pit_status`
- `reconciliation_status`
- `notes`

Interval rules:

- intervals for one code must not overlap;
- `valid_to` is exclusive unless explicitly documented otherwise;
- change event at effective date D closes prior interval before D and opens new interval at D;
- no future announcement may affect classification before its effective date;
- current/static mapping backfill is forbidden;
- missing classification remains missing, never imputed by nearest/current industry.

## Required Supporting Artifacts

Create all of the following:

1. `DATA/derived/MONSTER50_PIT_INDUSTRY_RECONSTRUCTION_2017_2025/baseline_snapshot_2017.csv`
2. `DATA/derived/MONSTER50_PIT_INDUSTRY_RECONSTRUCTION_2017_2025/industry_change_events_2017_2025.csv`
3. `DATA/derived/MONSTER50_PIT_INDUSTRY_RECONSTRUCTION_2017_2025/listing_entry_events_2017_2025.csv`
4. `DATA/derived/MONSTER50_PIT_INDUSTRY_RECONSTRUCTION_2017_2025/end_snapshot_2025.csv`
5. `DATA/derived/MONSTER50_PIT_INDUSTRY_RECONSTRUCTION_2017_2025/industry_intervals_2017_2025.csv`
6. `DATA/derived/MONSTER50_PIT_INDUSTRY_RECONSTRUCTION_2017_2025/source_manifest.csv`
7. `RESULTS/JOB_1_MONSTER50_FREE_PIT_INDUSTRY_RECONSTRUCTION_20260909.md`
8. `RESULTS/JOB_1_MONSTER50_FREE_PIT_INDUSTRY_RECONSTRUCTION_SELF_CHECK_20260909.md`

## Source Manifest Requirements

For every downloaded/retrieved source record or file, record:

- official source owner
- title/identifier
- URL or official record id
- retrieval time
- covered date(s)
- market scope
- whether source is snapshot/event/listing/reference
- local artifact path if materialized
- SHA256 where file bytes exist locally
- parse status
- PIT relevance

## PIT Certification Classes

Use only these classifications:

- `PIT_CERTIFIED_OFFICIAL_EVENT_CHAIN`
- `PIT_CERTIFIED_OFFICIAL_SNAPSHOT_PLUS_EVENTS`
- `PIT_AMBER_PARTIAL_EVENT_CHAIN`
- `SOURCE_CONFLICT`
- `SOURCE_MISSING`

Do not invent stronger labels.

## Acceptance Gates

A reconstruction can be declared usable for Monster50 source repair only if all critical gates pass:

1. No overlapping intervals within any code.
2. No interval begins before the effective date that justifies it.
3. Every interval has traceable official source evidence.
4. No current/static mapping backfill is used.
5. Listed/delisted historical names are preserved when in scope.
6. 2025 end-state reconciliation has no unresolved conflict for any code actually required by Monster50 historical candidate generation; unresolved out-of-scope codes may be reported separately.
7. Every historical Monster50 signal date requiring `industry_rs20` / `stock_vs_ind20` can be joined to an interval, or the missing rate is explicitly measured and judged blocking.
8. Any source ambiguity is fail-closed, not guessed.

## Coverage Metrics

The final report must state at minimum:

- unique codes in required Monster50 universe
- unique codes with reconstructed intervals
- signal-date join coverage %
- codes/signals missing industry at decision time
- number of industry-change events found
- number of listing-entry events used
- number of end-snapshot mismatches
- number of source conflicts
- number of manual-review cases
- coverage by year 2017-2025

## No Model Work

This job must not calculate or compare strategy return, hit rate, PnL, MFE, MAE, ranking quality, D31 performance, D36 performance, or 0050 outperformance.

It may perform only data-integrity tests required to certify interval reconstruction.

## Mandatory Self-Check Before Check And Push

After reconstruction is complete, stop implementation and re-read the final artifacts as a fresh operator.

Create:

`RESULTS/JOB_1_MONSTER50_FREE_PIT_INDUSTRY_RECONSTRUCTION_SELF_CHECK_20260909.md`

The self-check must verify:

- official-source-only rule;
- baseline/event/listing/end-snapshot chain completeness;
- interval non-overlap and effective-date semantics;
- source manifest traceability;
- Monster50 signal-date join coverage;
- no current/static backfill;
- no 2026 use;
- no model research/backtest/optimization;
- no silent conflict resolution;
- final PASS/PARTIAL/FAIL state is evidence-consistent.

Only if self-check status is exactly:

`SELF_CHECK_PASS__FREE_PIT_INDUSTRY_RECONSTRUCTION_EVIDENCE_CONSISTENT`

may Codex execute repository `check and push`.

## Allowed Final States

Exactly one:

- `JOB_1_MONSTER50_FREE_PIT_INDUSTRY_SOURCE_RECONSTRUCTED__AWAITING_CENTRAL_REVERIFICATION`
- `JOB_1_MONSTER50_FREE_PIT_INDUSTRY_SOURCE_PARTIAL__USER_DECISION_REQUIRED`
- `JOB_1_MONSTER50_FREE_PIT_INDUSTRY_SOURCE_FAILED__USER_DECISION_REQUIRED`

A PASS means the reconstructed source is ready for Central re-verification only. It does **not** authorize Monster50 replay, model validation, Job 1 freeze, or Job 2.

## Stop Rule

After self-check passes and `check and push` completes, stop. Central will independently verify the source reconstruction before any model work resumes.
