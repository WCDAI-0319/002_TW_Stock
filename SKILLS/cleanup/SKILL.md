---
name: cleanup
description: Use when an approved TW_Stock scenario requires classified governance or research artifact MOVE, MERGE, ARCHIVE, SLIM, or separately authorized deletion.
---

# Cleanup

Execute a disposition already classified by rule_audit under `CENTRAL/WORKSPACE_POLICY.md`. Cleanup does not decide authority or alter research conclusions.

1. Read the exact approved scenario and disposition rows. Require canonical owner, current references, source size/SHA256, unique-evidence status, and rollback location for each affected path. Stop an ambiguous row for classification while continuing independent authorized rows.
2. Complete the task-owned Temporary Sweep when cleanup execution requires it. Resolve each managed entry to `PROMOTED`, `SUPERSEDED`, or `DISCARDABLE`; keep unique evidence recoverable.
3. Require the scoped backup manifest before any MOVE/MERGE/ARCHIVE/SLIM. A preauthorized guarded scenario suffices; request the user only for an action outside it. `DELETE_CANDIDATE` is classification, never deletion authority.
4. Execute only the recorded disposition, preserving relative paths where practical. Repair exact live pointers toward the canonical owner. Keep a SHA256 inventory and restore path for moved files.
5. Verify destination hashes, active canonical files, no broken current references, backup restore mapping, and protected research/model/2026 boundaries. Hand the post-check to workspace-hygiene and governance conflicts to rule_audit.

For allowlisted pre-lock/aborted-snapshot relocation assessment, use `tools/relocation_validation.py` with the exact task approval hash, complete current reference-owner inventory, source inventory and bounded external restore locations. STOP_ROW isolates an ambiguous row; VALIDATED is read-only evidence and grants no MOVE/delete authority. Canonical post-lock backups remain task-owned and included at terminal handoff.
