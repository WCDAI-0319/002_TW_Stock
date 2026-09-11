---
name: workspace-hygiene
description: Inspect repository hygiene without changing research truth.
---

# Workspace Hygiene

This skill owns HOW to inspect hygiene. Folder roles and lifecycle rules are in `CENTRAL/WORKSPACE_POLICY.md`.

Check targeted scope for generated cache/temp residue, wrong-location artifacts, stale active references, unexpectedly large tracked outputs, and superseded material left in active retrieval. Prefer exact paths and Git metadata over full-content reads.

Return only `OK`, `WARN`, or `ACTIONABLE` with exact paths. Do not move/delete evidence, tune models, promote releases, mutate Run One, or publish terminal state.