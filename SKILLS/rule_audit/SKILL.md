---
name: rule_audit
description: Use after Run Two governance, management-rule, workflow, authority-map, repository-structure, local-tooling, or file/folder architecture changes to detect stale or conflicting repo rules before checkpoint/finalization.
---

# Rule Audit Skill

Run this skill for repository-level governance, rule, workflow, local-tooling, or file-architecture changes after the Backup Skill requirement has been satisfied where applicable.

## Authority Inputs

Read the current task, then use:

- `README.md` as the human-facing responsibility and navigation map.
- `AGENTS.md` as the thin agent operating contract and protected constraints.
- `CENTRAL/WORKSPACE_POLICY.md` as the authoritative owner for management rules, workflow, commands, backup, cleanup, dispatch, checkpoint, and release semantics.
- `DATA/FOUNDATION_REFERENCE_MANIFEST.csv` when current model/reference-data generation, containment, or source/PIT foundation can be affected.
- Current job state files when the task changes gate status.

Anything that conflicts with `AGENTS.md`, conflicts with `CENTRAL/WORKSPACE_POLICY.md`, violates the README responsibility map, mutates Run One, bypasses the 2026 holdout, or leaves current model/reference-data owners on mixed generations is NG.

## Lifecycle

For governance / management-rule / file-architecture changes:

1. `SCAN`
2. `CLASSIFY`
3. `BACKUP` if repair touches governance files, governance/workflow rules, or file/folder architecture
4. `REPAIR`
5. `RE-SCAN`
6. `FOUNDATION CHECK` when the change crosses model/data authority, job freeze/transition, current-generation pointers, source/PIT classification, or reproducibility boundaries
7. `PASS` only when both Rule Audit unresolved count and applicable Foundation Integrity unresolved count are `0`

Do not broaden the Backup Skill trigger. Ordinary research/model/DATA/CODE/test work does not require backup unless it also changes governance/rules/file architecture.

## Required Scan Surface

Inspect the repo as a system, not as a keyword checklist. Classify at least:

- an actual top-level inventory of each governed folder, not only textual references;
- `CENTRAL/`: active authority/control and concise current recovery aids only; completed audits, historical logs, and unclassified dated Job deltas are wrong-location artifacts;
- `tools/`: operational tooling only; model/research runners are wrong-location artifacts;
- `CODE/`: model/research implementation and branch-local runners;
- `RESULTS/`: reports/completed audit evidence, never active governance authority;
- `HISTORY/`: archived decisions/logs/superseded evidence/ingress/backups;
- `DATA/Download/`: temporary ingress only, never canonical truth, and empty before substantive work and final checkpoint;
- deterministic ownership-audit output when the repository provides a helper for it;

- semantic/logical conflicts
- conflicts with `AGENTS.md`
- conflicts with `CENTRAL/WORKSPACE_POLICY.md`
- README responsibility violations
- duplicate authority/rule ownership
- stale or superseded statements
- legacy residues presented as current
- wrong-location truth artifacts
- version/generation confusion
- dead or stale references
- orphan/redundant governance artifacts
- assumptions present only in logs
- obsolete workflow instructions
- unexpected governance conflicts

## Foundation Integrity Subcheck

When applicable, do not infer foundation health from a successful result file or from CURRENT_STATUS alone.

1. Read `DATA/FOUNDATION_REFERENCE_MANIFEST.csv`.
2. Confirm every affected current model/data owner is synchronized to the same generation.
3. Confirm every current dependency is either a repository-relative tracked file or explicit `EXTERNAL_HASHED_NOT_REPO_CONTAINED` reference with retained immutable hash/provenance.
4. Run `python tools/foundation_integrity_audit.py --repo . --json`.
5. Perform an independent reverse pass over active authority/reference surfaces for stale-generation markers, machine-local dependency paths, dead pointers, duplicate current owners, and unregistered current artifacts.
6. Historical cold evidence may retain old local paths or superseded generations only when it is clearly cold/provenance and cannot be selected as current truth.

A transition/freeze/source-reclassification task is NG if the model/status layer advances but `DATA_CATALOG`, `SOURCE_MANIFEST`, lane-level current definitions, module contracts, roadmap, or foundation index remains on an older active generation.

## Report Format

Every audit report must include counts for:

- Semantic Conflicts
- Logic Conflicts
- AGENTS Conflicts
- WORKSPACE_POLICY Conflicts
- README Responsibility Violations
- Rule/Authority Duplications
- Responsibility Overlaps
- Legacy Residues
- Wrong-location Artifacts
- Version/Generation Conflicts
- Dead/Stale References
- Missing Registrations/Documentation
- Orphan/Redundant Artifacts
- Unexpected Conflicts
- Repairs Applied
- User Decisions Required
- Foundation Integrity Unresolved (when applicable)
- Total Unresolved
- Status

`Status` is `PASS` only when `Total Unresolved` is `0` and any applicable Foundation Integrity audit also reports `0`; otherwise it is `NG`.
