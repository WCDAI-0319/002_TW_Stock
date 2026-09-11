---
name: cleanup-research-artifacts
description: Use for an explicitly approved Run Two cleanup after the Temporary Sweep; never use it to tune strategy rules or silently remove evidence.
---

# Cleanup Research Artifacts

Use only in two phases. Phase 1 produces a plan with affected paths, retained authority, backup location, reference scan, and Temporary Sweep status. Phase 2 may move, archive, delete cache, or slim only after explicit user approval (`APPROVE CLEANUP`, `run cleanup`, `cleanup and checkpoint`, `archive this branch`, or `slimdown now`).

Before execution, read `CENTRAL/CURRENT_STATUS.md` and the active dispatch-branch `TEMPORARY/MANIFEST.csv` through its Git-object/runtime copy. Resolve every task-owned temporary entry to `PROMOTED`, `SUPERSEDED`, or `DISCARDABLE`, preserving lineage and unique evidence; any unresolved item blocks execution. Create the required scoped backup and manifest, repair active references, verify protected Run One and canonical authority are untouched, and report remaining decisions. This skill never opens 2026 or crosses Job ownership.
