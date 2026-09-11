status: FEASIBLE
task_id: GOV-WORKFLOW-SIMPLIFICATION-V2-20260911-35
evaluated_main_commit: 202ec71cef314dc074870ebc96ffe6bfe0dd2355

# Feasibility

Read-only audit confirmed this is an internal governance/tooling simplification with no external data dependency. The affected surfaces exist and are locally editable: README.md, AGENTS.md, CENTRAL/WORKSPACE_POLICY.md, tools dispatch scripts, repository ownership audit, watcher scripts/launcher, dispatch tests, TEMPORARY/Download ownership rules, and Performance/Profit Sum skill boundaries.

Confirmed conflicts to repair:
- gpt-dispatch owns the control plane, while main still retains an allowed legacy control pair.
- transient ingress/TEMPORARY ownership is inconsistent between branch policy and main-side rules/artifacts.
- current preflight/write-scope still couples gpt-dispatch ancestry to main.
- BLOCKED semantics require genuine evidence, while ack_dispatch currently validates only the status string.
- Backup, Rule Audit, and Workspace Hygiene overlap responsibility.
- watcher remains documented and implemented although do job is the actual execution path.
- normal recovery read order is broader than the token-minimization policy requires.

Implementation is feasible using existing Git/PowerShell/Python tooling. Governance backup is required before main mutation, followed by focused/full tests and Rule Audit with Total Unresolved = 0. This task must preserve the Job34 TW-G 29-materialized/40-pending checkpoint and all model/data contracts.
