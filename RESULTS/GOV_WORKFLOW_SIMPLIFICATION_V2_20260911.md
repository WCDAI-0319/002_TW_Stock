# GOV-WORKFLOW-SIMPLIFICATION-V2

Status: `GOV_WORKFLOW_SIMPLIFICATION_V2_COMPLETE`

- `gpt-dispatch` is the sole owner of active controls, ingress, and temporary artifacts; main no longer tracks a control pair or transient artifacts.
- Preflight validates only the current main SHA, an independently committed dispatch transaction, and a feasibility proof bound to that same main SHA; no ancestry, merge, rebase, or sync rule remains.
- Watcher launcher/script and watcher-facing documentation were retired. `do job` is the sole normal executor entry; the ignored runtime-copy directory remains implementation detail only.
- BLOCKED ACK now requires a task-named, BLOCKED, committed main evidence package; it cannot acknowledge a bare status string.
- Backup, Rule Audit, Workspace Hygiene, and the deterministic ownership check have distinct responsibilities. Performance remains trade-level/non-stacked; Profit Sum remains stacked-trade aggregate.

The Job34 29-materialized/40-pending TW-G checkpoint and all research/model/data truth were not changed.
