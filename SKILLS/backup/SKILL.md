---
name: backup
description: Use when Run Two work affects governance files, workflow rules, authority maps, repository structure, file/folder architecture, or other policy-owned project shape.
---

# Backup Skill

Use this skill before the first mutation in a task that changes governance, workflow, authority ownership, repository structure, file/folder architecture, or policy-owned project shape.

Do not trigger this skill for ordinary strategy research, ordinary candidate/model content edits, normal DATA/RESULTS generation, ordinary CODE/tests edits, or routine mission work unless those changes also touch governance, workflow, or structure.

## Procedure

1. Create one timestamped folder under `HISTORY/backup/`.
2. Copy every pre-change file in scope into that folder, preserving relative paths where practical.
3. Record a manifest with source path, backup path, action, and pre-change hash or provenance note.
4. Record purpose, scope, rollback note, and post-change verification status.
5. Maintain `HISTORY/backup/BACKUP_HISTORY.md` as a thin index when backups become recurring.
6. After changes, verify manifest coverage, source/destination hashes, and byte-for-byte rollback reachability; report missing coverage to rule_audit.

Backup verifies that every listed source can be restored byte-for-byte. Governance meaning, audit PASS, and cleanup disposition belong to rule_audit and cleanup; backup reports coverage and rollback only.

Current pre-lock/aborted external snapshots and canonical post-lock backups are distinct. `tools/relocation_validation.py` may verify full byte inventories and restore reachability for an explicitly approved external row; it grants no movement authority and never changes canonical backup ownership. Final handoff requires committed task-owned backups with exact task/input-bound stage scope, not untracked orphan copies.

`CENTRAL/WORKSPACE_POLICY.md` owns when backup is required. This skill owns the default procedure.
