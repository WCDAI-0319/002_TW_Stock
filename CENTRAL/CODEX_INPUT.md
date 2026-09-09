# Codex Input

Status: READY

## Task

`JOB_1_MONSTER50_FREE_PIT_INDUSTRY_RECONSTRUCTION_20260909`

## Purpose

Repair the current Monster50 primary source blocker by reconstructing a 2017-2025 PIT industry-membership interval source from free, public, official data.

This is a data-reconstruction/source-certification task only. Do not run Monster50 model research, replay/backtest, optimization, Stage A/B/C, Job 2, or 2026 work.

## Primary Contract

Read first and execute exactly:

`RESULTS/JOB_1_MONSTER50_FREE_PIT_INDUSTRY_RECONSTRUCTION_CONTRACT_20260909.md`

## Required Method

Use the minimum sufficient reconstruction:

`2017 baseline snapshot + official 2017-2025 industry-change events + listing/market-entry events + 2025 ending snapshot reconciliation -> valid_from/valid_to intervals`

Do not attempt current/static classification backfill.

## Official Source Rule

Use official/public sources only, prioritized as:

1. TWSE official announcements/data/listing records
2. TPEx official announcements/data/listing records
3. Taiwan government open-data reproducing official TWSE/TPEx records
4. other official regulator/exchange publications only for specific unresolved conflicts

Do not use blogs, broker classifications, Wikipedia, finance portals, or present-day mappings as source truth.

## Required Outputs

Create/update exactly the artifacts required by the contract, including:

- `baseline_snapshot_2017.csv`
- `industry_change_events_2017_2025.csv`
- `listing_entry_events_2017_2025.csv`
- `end_snapshot_2025.csv`
- `industry_intervals_2017_2025.csv`
- `source_manifest.csv`
- final reconstruction report
- mandatory fresh-operator self-check report

## Hard PIT Rules

- `effective_date` controls `valid_from`.
- announcement/release date is evidence for `available_at`.
- intervals for one code must not overlap.
- delisted historical names remain in historical intervals.
- missing classifications remain missing; never infer from current/nearest industry.
- any conflict is fail-closed.
- 2017-2025 only; 2026 sealed.

## Monster50 Join Test

Measure whether every historical Monster50 signal date that needs `industry_rs20` / `stock_vs_ind20` can join to a reconstructed PIT interval.

This is a source coverage/integrity test only. Do not calculate strategy performance.

## Mandatory Self-Check Before Check And Push

After reconstruction stops, re-read the final artifacts as a fresh operator and create:

`RESULTS/JOB_1_MONSTER50_FREE_PIT_INDUSTRY_RECONSTRUCTION_SELF_CHECK_20260909.md`

Required self-check pass marker:

`SELF_CHECK_PASS__FREE_PIT_INDUSTRY_RECONSTRUCTION_EVIDENCE_CONSISTENT`

If official-source traceability, effective-date semantics, interval non-overlap, signal-date join coverage, or conflict handling cannot be verified, self-check must not PASS.

Only after self-check PASS may Codex execute `check and push`.

## Allowed Final States

Exactly one:

- `JOB_1_MONSTER50_FREE_PIT_INDUSTRY_SOURCE_RECONSTRUCTED__AWAITING_CENTRAL_REVERIFICATION`
- `JOB_1_MONSTER50_FREE_PIT_INDUSTRY_SOURCE_PARTIAL__USER_DECISION_REQUIRED`
- `JOB_1_MONSTER50_FREE_PIT_INDUSTRY_SOURCE_FAILED__USER_DECISION_REQUIRED`

A reconstructed-source PASS does not authorize model replay, Job 1 freeze, or Job 2. Stop after `check and push` for Central verification.
