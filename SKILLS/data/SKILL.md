---
name: data
description: Procedure for data after selection by CENTRAL/WORKSPACE_POLICY.md.
---

# Data Skill

Read-only data/evidence access is not invocation. The policy selects this procedure for actual data/source/provenance/PIT semantic mutation or an explicit data readiness/certification action. A manual readiness receipt binds the exact evidence hashes and task scope; unchanged evidence is consumed rather than relabeled as a fresh evaluation.

Once selected by WORKSPACE_POLICY, perform the task-scoped data/catalog/feature/PIT/source procedure below.

A policy-selected governance data scope is limited to the named DATA-lane meaning, provenance, owner or readiness question. Generic file inventory and movement belong to workspace-hygiene and cleanup. Existing PIT/source ratings remain unchanged unless the task explicitly authorizes a source decision with evidence.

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

## Complete procedure and completion evidence

Invocation and dependency selection belong solely to `CENTRAL/WORKSPACE_POLICY.md`.

1. Read only: Exact data request, catalog/source/trust rows and contemporaneous source/PIT evidence. Hash and inspect bounded rows first; never infer source truth from realized performance.
2. Record scoped pre-check authority, protected boundaries, inputs and blockers; do not convert an unsupported assumption into PASS.
3. Perform this Skill's procedure above and retain exact reproducible output/evidence pointers. Another selected Skill retains its own HOW; do not duplicate it here.
4. Run the Skill-owned checks below. At a policy-defined major node, include `major_checks`; these are part of this procedure, not generic lifecycle work. Domain-only procedures with no universal command use the named manual result covering the full applicable package.
5. Record every executable exit/result and the named manual observations with exact task/input/base/status, scoped evidence path/hash, relevant source identities and unresolved findings. Missing/failed/skipped work cannot claim COMPLETE; FAILED/BLOCKED retains its exact reason and partial results. Stop on a violated guard, preserve evidence and restore only when the authorized rollback procedure requires it.

```skill-postchecks
{
  "checks": [],
  "major_checks": [],
  "manual_checks": [
    "source_inventory_pit_and_rebuild"
  ],
  "owner": "SKILLS/data/SKILL.md"
}
```
