---
name: data
description: Use for Run Two data requests, raw/cleaned/derived data handling, source manifests, SHA/provenance, available_at rules, and PIT certification. Do not use to judge alpha quality or tune strategy parameters.
---

# Data Skill

Use this skill when work requires new data, catalog changes, feature-table construction, PIT certification, source integrity checks, or source/PIT prerequisite repair.

For a governance cleanup, participate only when a DATA-lane item's meaning, provenance, owner, or readiness is in scope. Generic file inventory and movement belong to workspace-hygiene and cleanup. Existing PIT/source ratings remain unchanged unless the task explicitly authorizes a source decision with evidence.

## Data Authority

Data Skill judges whether data is clean, available, historically valid, and point-in-time usable. It does not judge whether a feature has alpha.

## Data States

Use only these states:

- `RAW`
- `CLEANED`
- `PIT_UNVERIFIED`
- `PIT_AMBER`
- `PIT_CERTIFIED`
- `DEPRECATED`

`PIT_UNVERIFIED` data may not support formal performance claims.

## Data Request Format

Central must provide:

- Purpose
- Required fields
- Frequency
- Period
- Modules that will consume it
- Required PIT standard
- Allowed source files or external sources
- Expected output location

## Required Catalog Fields

Each source or generated table must record:

- Source
- Path
- Period
- Frequency
- Schema
- `available_at` rule
- Revision risk
- PIT status
- SHA256 or provenance reference
- Known limitations

## PIT Rules

- Development range is 2017-01-01 through 2025-12-31.
- 2026 strategy outcomes are locked unless explicitly opened by the user at Job 5.
- Historical universe must come from contemporaneous observed market rows or dated source membership.
- Thresholds for test year Y train only on `<Y`.
- Monthly revenue period M is conservatively usable on M+1/11 unless better official evidence exists.
- Current/static industry mapping is not historical PIT-certified taxonomy.
- Corporate-action heuristic quarantine is not official corporate-action truth.
- Missing taxonomy, multiplier, or source truth must not be inferred from downstream performance labels.

## Output Discipline

Use the Run Two data contract:

- `DATA/REQUESTS/`: data requests, PIT requests, and source recovery briefs.
- `DATA/<ID>.md`: human-readable finding, freeze record, gate record, or cleanup record.
- `DATA/derived/<ID>/*.csv`: table evidence supporting a finding.
- `RESULTS/<ID>/*.json`: compact machine-readable report, manifest, hashes, or validation summary.
- `DATA/raw/` and `DATA/cleaned/`: local working data, not tracked by default unless explicitly approved.

Do not put model specs in `DATA/`; use `MODEL/` for model and module contracts.
