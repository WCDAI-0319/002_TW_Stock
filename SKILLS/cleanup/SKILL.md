---
name: cleanup
description: Procedure for cleanup after selection by CENTRAL/WORKSPACE_POLICY.md.
---

# Cleanup

Execute a disposition already classified by rule_audit under `CENTRAL/WORKSPACE_POLICY.md`. Cleanup does not decide authority or alter research conclusions.

1. Read the exact approved scenario and disposition rows. Require canonical owner, current references, source size/SHA256, unique-evidence status, and rollback location for each affected path. Stop an ambiguous row for classification while continuing independent authorized rows.
2. Complete the task-owned Temporary Sweep when cleanup execution requires it. Resolve each managed entry to `PROMOTED`, `SUPERSEDED`, or `DISCARDABLE`; keep unique evidence recoverable.
3. Verify the policy-selected rollback proof before MOVE/MERGE/ARCHIVE/SLIM. Reachable tracked originals use exact Git base/blob pins and a restore mapping; make physical copies only for protected state Git plus reconstruction metadata cannot recover. A preauthorized guarded scenario suffices; request the user only for an action outside it. `DELETE_CANDIDATE` and `REBUILDABLE-CLEANUP_CANDIDATE` are classifications, never deletion authority. KEEP unresolved or unique evidence; IGNORE labels generated runtime copies without moving them.
4. Execute only the recorded disposition, preserving relative paths where practical. Repair exact live pointers toward the canonical owner. Keep a SHA256 inventory and restore path for moved files.
5. Verify destination hashes, active canonical files, no broken current references, backup restore mapping, and protected research/model/2026 boundaries. Hand the post-check to workspace-hygiene and governance conflicts to rule_audit.

For allowlisted pre-lock/aborted-snapshot relocation assessment, use `tools/relocation_validation.py` with the exact task approval hash, complete current reference-owner inventory, source inventory and bounded external restore locations. STOP_ROW isolates an ambiguous row; VALIDATED is read-only evidence and grants no MOVE/delete authority. Canonical post-lock backups remain task-owned and included at terminal handoff.

## Complete procedure and completion evidence

Invocation and dependency selection belong solely to `CENTRAL/WORKSPACE_POLICY.md`.

1. Read only: Only approved file-level retention rows, canonical references, raw hashes, uniqueness, approval and restore inventories. A full repository disposition still classifies every affected file; unknown evidence is retained.
2. Record scoped pre-check authority, protected boundaries, inputs and blockers; do not convert an unsupported assumption into PASS.
3. Perform this Skill's procedure above and retain exact reproducible output/evidence pointers. Another selected Skill retains its own HOW; do not duplicate it here.
4. Run the Skill-owned checks below. At a policy-defined major node, include `major_checks`; these are part of this procedure, not generic lifecycle work. Domain-only procedures with no universal command use the named manual result covering the full applicable package.
5. Record every executable exit/result and the named manual observations with exact task/input/base/status, scoped evidence path/hash, relevant source identities and unresolved findings. Missing/failed/skipped work cannot claim COMPLETE; FAILED/BLOCKED retains its exact reason and partial results. Stop on a violated guard, preserve evidence and restore only when the authorized rollback procedure requires it.

```skill-postchecks
{
  "checks": [
    {
      "id": "cleanup_protections",
      "argv": [
        "python",
        "-m",
        "unittest",
        "tests.test_relocation_validation"
      ],
      "sources": [
        "tests/test_relocation_validation.py"
      ]
    }
  ],
  "major_checks": [],
  "manual_checks": [
    "file_retention_and_restore"
  ],
  "owner": "SKILLS/cleanup/SKILL.md"
}
```
