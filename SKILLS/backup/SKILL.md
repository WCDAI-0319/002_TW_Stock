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

Current pre-lock/aborted external snapshots and canonical post-lock backups remain distinct. A validator grants no movement authority. For approved redundant-backup deduplication, exact retained bytes and a pinned Git rollback may replace another physical copy; retain the row inventory and raw-byte verification. Other governance edits keep the scoped originals and manifest.
