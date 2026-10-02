---
name: backup
description: Procedure for backup after selection by CENTRAL/WORKSPACE_POLICY.md.
---

# Backup Skill

WORKSPACE_POLICY solely selects this procedure. Complete the scoped rollback snapshot before the first authorized affected-owner mutation.

## Procedure

1. Create one timestamped folder under `HISTORY/backup/`.
2. Copy every pre-change file in scope into that folder, preserving relative paths where practical.
3. Record a manifest with source path, backup path, action, and pre-change hash or provenance note.
4. Record purpose, scope, rollback note, and post-change verification status.
5. Maintain `HISTORY/backup/BACKUP_HISTORY.md` as a thin index when backups become recurring.
6. After changes, verify manifest coverage, source/destination hashes, and byte-for-byte rollback reachability; report missing coverage to rule_audit.

Backup verifies that every listed source can be restored byte-for-byte. Governance meaning, audit PASS, and cleanup disposition belong to rule_audit and cleanup; backup reports coverage and rollback only.

Current pre-lock/aborted external snapshots and canonical post-lock backups remain distinct. A validator grants no movement authority. For approved redundant-backup deduplication, exact retained bytes and a pinned Git rollback may replace another physical copy; retain the row inventory and raw-byte verification. Other governance edits keep the scoped originals and manifest.

## Complete procedure and completion evidence

Invocation and dependency selection belong solely to `CENTRAL/WORKSPACE_POLICY.md`.

1. Read only: Exact classified mutation paths and the task/base/input identity. Snapshot only existing affected originals before mutation, extend the same snapshot before an additional owner is changed, and preserve raw bytes through Git attributes/readback.
2. Record scoped pre-check authority, protected boundaries, inputs and blockers; do not convert an unsupported assumption into PASS.
3. Perform this Skill's procedure above and retain exact reproducible output/evidence pointers. Another selected Skill retains its own HOW; do not duplicate it here.
4. Run the Skill-owned checks below. At a policy-defined major node, include `major_checks`; these are part of this procedure, not generic lifecycle work. Domain-only procedures with no universal command use the named manual result covering the full applicable package.
5. Record every executable exit/result and the named manual observations with exact task/input/base/status, scoped evidence path/hash, relevant source identities and unresolved findings. Missing/failed/skipped work cannot claim COMPLETE; FAILED/BLOCKED retains its exact reason and partial results. Stop on a violated guard, preserve evidence and restore only when the authorized rollback procedure requires it.

```skill-postchecks
{
  "checks": [
    {
      "id": "raw_rollback_coverage",
      "argv": [
        "python",
        "SKILLS/backup/check.py",
        "--repo",
        "{repo}",
        "--manifest",
        "{terminal_manifest}"
      ],
      "sources": [
        "SKILLS/backup/check.py"
      ]
    }
  ],
  "major_checks": [],
  "manual_checks": [
    "backup_scope_and_rollback"
  ],
  "owner": "SKILLS/backup/SKILL.md"
}
```
