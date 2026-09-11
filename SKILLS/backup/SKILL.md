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
6. After changes, scan for architecture conflicts, stale pointers, duplicate authority, dead references, and backup coverage gaps.

`CENTRAL/WORKSPACE_POLICY.md` owns when backup is required. This skill owns the default procedure.
