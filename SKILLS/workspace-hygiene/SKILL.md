---
name: workspace-hygiene
description: Procedure for workspace-hygiene after selection by CENTRAL/WORKSPACE_POLICY.md.
---

# Workspace Hygiene Skill

Use this skill to inspect the Run Two repo without changing research state.

## Scope

Workspace hygiene is an audit, not cleanup.

It may report:

- Git status and untracked files.
- Ignored cache/temp files.
- Oversized generated artifacts.
- Folder-role drift against `README.md` and `CENTRAL/WORKSPACE_POLICY.md`.
- Empty placeholder folders or scaffolds without a stated policy reason.
- Missing backup manifests for governance/structure changes.
- Stale recovery pointers relative to `README.md` and `CENTRAL/CURRENT_STATUS.md`; a missing root `HANDOFF.md` is not itself a defect.
- Actual selected-skill paths, router projection, local runtime/cache/quarantine inventory inside the governed workspace, and backup coverage.
- Unexpected files in retired or wrong-role locations.

It must not:

- Move files.
- Delete research evidence.
- Modify model rules.
- Tune strategy parameters.
- Promote releases.
- Mutate Run One.
- Push to remote.

## Output

Report:

- `OK`: clean or expected.
- `WARN`: needs user or later cleanup decision.
- `ACTIONABLE`: specific cleanup/policy fix recommended.

If cleanup is needed, pass exact paths and observations to rule_audit for classification, then the authorized cleanup executor. Do not decide or execute the disposition here.

## Complete procedure and completion evidence

Invocation and dependency selection belong solely to `CENTRAL/WORKSPACE_POLICY.md`.

1. Read only: README folder roles, literal checkout Git metadata and the current task-owned path inventory. Inspect ignored runtime/cache metadata only when needed; retain unknown files without disposition.
2. Record scoped pre-check authority, protected boundaries, inputs and blockers; do not convert an unsupported assumption into PASS.
3. Perform this Skill's procedure above and retain exact reproducible output/evidence pointers. Another selected Skill retains its own HOW; do not duplicate it here.
4. Run the Skill-owned checks below. At a policy-defined major node, include `major_checks`; these are part of this procedure, not generic lifecycle work. Domain-only procedures with no universal command use the named manual result covering the full applicable package.
5. Record every executable exit/result and the named manual observations with exact task/input/base/status, scoped evidence path/hash, relevant source identities and unresolved findings. Missing/failed/skipped work cannot claim COMPLETE; FAILED/BLOCKED retains its exact reason and partial results. Stop on a violated guard, preserve evidence and restore only when the authorized rollback procedure requires it.

```skill-postchecks
{
  "checks": [
    {
      "id": "workspace_diff",
      "argv": [
        "git",
        "diff",
        "--check"
      ],
      "sources": []
    }
  ],
  "manual_checks": [
    "workspace_disposition"
  ],
  "major_checks": [],
  "owner": "SKILLS/workspace-hygiene/SKILL.md"
}
```
