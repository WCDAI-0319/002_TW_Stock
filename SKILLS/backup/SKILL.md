---
name: backup
description: Procedure for backup after selection by CENTRAL/WORKSPACE_POLICY.md.
---

# Backup Skill

WORKSPACE_POLICY solely selects this procedure. Prove the smallest exact rollback before the first authorized affected-owner mutation. Ordinary reachable Git edits do not create a physical backup generation.

## Procedure

1. Verify exact reachable base commits/blobs and the raw representation of the affected originals. Use Git rollback directly when sufficient.
2. For a selected protected case, record one scoped rollback manifest with exact task/base/input, source blob, raw bytes/SHA256, representation and reachability. It may live with the exact task-named terminal receipts; no folder generation is required for Git pins.
3. Try exact Git reconstruction, including compact raw representation metadata. Copy only unique bytes that those retained objects and metadata cannot reproduce; put necessary physical originals in one scoped rollback folder.
4. Record purpose, rollback/restore instructions and readback verification. Extend the same manifest before another affected original is changed.
5. Maintain a thin backup index only when a physical generation actually exists. Do not create an index or snapshot simply because the task is governance repair.
6. Verify coverage, raw reconstruction hashes and retained-object reachability through the owned check; never infer reserved action permission from a rollback proof.

Backup verifies that every listed source can be restored byte-for-byte. Governance meaning, audit PASS, and cleanup disposition belong to rule_audit and cleanup; backup reports coverage and rollback only.

Current pre-lock/aborted external snapshots and canonical post-lock backups remain distinct. A validator grants no movement authority. Exact retained bytes and a verified Git rollback may replace redundant physical copies only within the authorized disposition; preserve unique evidence and the raw restore proof.

A pinned row uses `rollback_mode: PINNED_GIT`, its exact base `git_blob`, raw
byte count/SHA256, and `raw_representation: GIT_BYTES`, `LF_TO_CRLF`, or
`EOL_LAYOUT` with sorted unique zero-based `crlf_lines`. The latter restores a
mixed line-ending layout from the exact normalized Git blob without copying its
file content. The owned
post-check reconstructs and hashes the raw original from that exact base object;
it never accepts an unverified external path. Mixed raw bytes that cannot be
reconstructed keep a physical scoped original. This index is the current task's
rollback artifact, not another copy of retired backup generations.

When an authorized history rewrite removes the original base from remote refs,
the same current rollback index may bind one `base_archive`: an exact Git pack
containing the original base commit/tree and originals missing from the retained
canonical tree. Bind its repo-relative path, byte count/SHA256, exact `base_tree`
and `history_boundary` (the unchanged task base). A large pack is one serialized
archive in ordered `parts`, each with its own path/bytes/SHA256 and a combined
bytes/SHA256 binding; do not retain an additional unsplit pack. Retained canonical Git objects
supply the other tree payloads. The selected Backup procedure may explicitly run
`check.py --restore-base` before the normal check in a fresh recovery checkout.
It verifies the binding, restores Git objects, bounds that original commit as a
shallow root, checks connectivity, and changes no branch/control ref or authority.
The full earlier history remains in the verified external pre-slim snapshot.
Normal tasks keep the existing exact-base fetch. This mechanism preserves raw
rollback checks without retaining obsolete ancestor history on GitHub.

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
      ],
      "inputs": ["@rollback_manifest", "@mutation_paths"]
    }
  ],
  "major_checks": [],
  "manual_checks": [
    "backup_scope_and_rollback"
  ],
  "owner": "SKILLS/backup/SKILL.md"
}
```
