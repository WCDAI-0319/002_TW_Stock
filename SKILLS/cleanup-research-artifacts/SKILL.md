---
name: cleanup-research-artifacts
description: Remove or archive superseded research artifacts without changing research truth.
---

# Cleanup Research Artifacts

This skill owns HOW only. Follow ownership/lifecycle rules in `CENTRAL/WORKSPACE_POLICY.md`.

1. Classify each target as active/retained, superseded-with-provenance-value, or discardable/generated.
2. Protect canonical contracts, active evidence, and unique source/provenance material.
3. Move superseded evidence that still matters to `HISTORY/`; delete tracked governance/config duplicates when Git history is sufficient.
4. Repair active references and exact pointers.
5. Run targeted tests plus `python tools/governance_audit.py` when governance/retrieval surfaces changed.

No mandatory physical backup, Temporary manifest, watcher state, or re-arm is part of this procedure.