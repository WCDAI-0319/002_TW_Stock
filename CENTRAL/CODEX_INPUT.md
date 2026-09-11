status: READY
watcher_execution: MANUAL
task_id: GOV-WORKFLOW-SIMPLIFICATION-V2-20260911-35
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 202ec71cef314dc074870ebc96ffe6bfe0dd2355
ingress: DATA/Download/GPT_HANDOFF_20260911_GOV_WORKFLOW_SIMPLIFICATION_V2/HANDOFF.md
use_skills: SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md
feasibility_status: FEASIBLE
feasibility_ref: TEMPORARY/GOV_WORKFLOW_SIMPLIFICATION_V2_FEASIBILITY_20260911.md

authority: current README/AGENTS/WORKSPACE_POLICY/tools/skills plus the read-only duplication/conflict audit.
target: simplify dispatch/governance by deleting stale watcher/ancestry logic, unifying control/transient ownership, minimizing recovery reads, enforcing genuine terminal BLOCKED semantics, and de-duplicating audit responsibilities.
delta: implement the complete GOV-WORKFLOW-SIMPLIFICATION-V2 handoff as one governance job; prefer deletion/merging over new guards; preserve Performance vs Profit Sum as distinct trade-level vs stacked-aggregate skills.
boundaries: governance/tooling only; preserve Job34 TW-G 29/40 checkpoint and all Monster50/Rapid20/model/data truth; no 2026, Job2, allocation, sizing, NAV, optimization, or strategy-result changes.
completion: GOV_WORKFLOW_SIMPLIFICATION_V2_COMPLETE | GOV_WORKFLOW_SIMPLIFICATION_V2_BLOCKED
