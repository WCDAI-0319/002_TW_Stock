---
name: rule_audit
description: Use after Run Two governance, management-rule, workflow, authority-map, repository-structure, local-tooling, or file/folder architecture changes to detect stale or conflicting repo rules before checkpoint/finalization.
---

# Rule Audit Skill

Run a read-only classification before backup and governance mutation. After the scoped Backup Skill requirement is satisfied, repair authorized governance defects and run the final rule audit.

Rule Audit classifies governance semantics and owns task-authorized governance repair. It does not execute evidence movement; cleanup does. For each proposed disposition, identify canonical owner, live references, duplicate or unique status, guard, and rollback requirement before backup/cleanup acts.

## Authority Inputs

Read the current task, then use:

- `README.md` as the human-facing responsibility and navigation map.
- `AGENTS.md` as the thin agent operating contract and protected constraints.
- `CENTRAL/WORKSPACE_POLICY.md` as the authoritative owner for management rules, workflow, commands, backup, cleanup, dispatch, checkpoint, and release semantics.
- Current job state files when the task changes gate status.

Anything that conflicts with `AGENTS.md`, conflicts with `CENTRAL/WORKSPACE_POLICY.md`, violates the README responsibility map, mutates Run One, or bypasses the 2026 holdout is NG.

An accepted Module migration requires a recorded pre-check/readiness decision, a
durable rollback checkpoint, post-check evidence, and no unresolved authority
conflict. A partial or failed migration left current after a rollback-required
NG is a governance failure.

For active authority/recovery signposts, verify that each destination exists,
its label matches its actual role, routing is one-directional toward canonical
owners, and no circular, bidirectional, stale, or duplicate navigation path
creates competing truth. Report Navigation/Signpost Violations separately.

## Lifecycle

For governance / management-rule / file-architecture changes:

1. `SCAN`
2. `CLASSIFY`
3. `BACKUP` if repair touches governance files, governance/workflow rules, or file/folder architecture
4. `REPAIR`
5. `RE-SCAN`
6. `PASS` only when `Total Unresolved` is `0`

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
- `DATA/FOUNDATION_REFERENCE_MANIFEST.csv`: every active model/data foundation pointer is either tracked and valid or explicitly external-hashed; frozen pins, current-generation markers, and active-path portability must pass `tools/foundation_integrity_audit.py` when present;
- deterministic ownership-audit output when the repository provides a helper for it;
- active project settings/configuration and defaults for superseded current-state claims;
- `MODEL/ARCHITECTURE.md` as the sole active architecture authority and
  `MODEL/LATEST_MODEL.md` as its composition/pointer counterpart; verify their
  declared Architecture Version is consistent and that functional lanes are
  not promoted to top-level version units;
- responsibility boundaries among `CENTRAL`, `MODEL`, `DATA`, `CODE`, `tools`,
  `SKILLS`, `RESULTS`, `HISTORY`, `docs`, `tests`, and `.github`, including
  wrong-location truth artifacts and files whose present role cannot be
  explained by an active responsibility map;
- overlapping authorities, validators, checkers, registries, or workflow
  entrypoints; distinguish an intentional complementary check from a
  second-source-of-truth risk;
- stale references to retired authorities and names (including former
  `MODEL/MODULE_CONTRACTS.md`), obsolete skills/tools/tests/docs, stale CI
  wiring, unnecessary scaffolding, and legacy material presented as current;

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
- Total Unresolved
- Status

`Status` is `PASS` only when `Total Unresolved` is `0`; otherwise it is `NG`.
