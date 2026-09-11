---
name: workspace-hygiene
description: Use for Run Two workspace audits of git status, untracked files, ignored cache/temp files, oversized artifacts, folder-role drift, backup manifests, and checkpoint readiness. Do not use to move files, cleanup, tune strategy rules, or release models.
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
- Stale `HANDOFF.md` checkpoint state.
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

If cleanup is needed, hand off to a later approved cleanup task.
