---
name: release
description: Procedure for release after selection by CENTRAL/WORKSPACE_POLICY.md.
---

# Release

Release requires explicit user approval, frozen candidate identity, PIT/regression checks, source manifests/hashes, comparison basis, known limitations, and a rollback record. Only an authorized release may update canonical `MODEL/` authority, then records the version, decision, result, commit, and tag.

Never release from a diagnostic result, mutate Run One, cross a Job gate, or use 2026 outcomes before Job 5. A failed gate remains a documented failed release; it is not hidden or repaired in place.

## Complete procedure and completion evidence

Invocation and dependency selection belong solely to `CENTRAL/WORKSPACE_POLICY.md`.

1. Read only: Exact explicit user approval, frozen identity and the completed policy-selected validation/data/performance receipts. Reconcile the full package, source/regression/benchmark evidence, known limitations and rollback; a receipt never creates promotion permission.
2. Record scoped pre-check authority, protected boundaries, inputs and blockers; do not convert an unsupported assumption into PASS.
3. Perform this Skill's procedure above and retain exact reproducible output/evidence pointers. Another selected Skill retains its own HOW; do not duplicate it here.
4. Run the Skill-owned checks below. At a policy-defined major node, include `major_checks`; these are part of this procedure, not generic lifecycle work. Domain-only procedures with no universal command use the named manual result covering the full applicable package.
5. Record every executable exit/result and the named manual observations with exact task/input/base/status, scoped evidence path/hash, relevant source identities and unresolved findings. Missing/failed/skipped work cannot claim COMPLETE; FAILED/BLOCKED retains its exact reason and partial results. Stop on a violated guard, preserve evidence and restore only when the authorized rollback procedure requires it.

```skill-postchecks
{
  "checks": [],
  "major_checks": [],
  "manual_checks": [
    "explicit_release_authority_and_full_acceptance"
  ],
  "owner": "SKILLS/release/SKILL.md"
}
```
