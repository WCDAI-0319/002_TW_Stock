status: COMPLETE
watcher_execution: MANUAL
task_id: GOV-DISPATCH-BRANCH-MIGRATION-20260911-33
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 2a6aca4601f3169de58b15122876bb4012904203
ingress: DATA/Download/GPT_HANDOFF_20260911_DISPATCH_BRANCH_MIGRATION/HANDOFF.md
use_skills: SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
feasibility_status: FEASIBLE
feasibility_ref: TEMPORARY/DISPATCH_BRANCH_MIGRATION_FEASIBILITY_20260911.md

authority: CENTRAL/WORKSPACE_POLICY.md; current watcher/preflight/tests; existing Skill-First contract.
target: migrate GPT dispatch control plane from main to gpt-dispatch and enforce feasibility-before-READY.
delta: Codex backs up and modifies main governance/tooling/tests; remote dispatch is read without merge; add safe transaction ACK; retire stale main Job32 READY.
boundaries: governance/control-plane only; no TW-G research/data/model truth; no 2026/Job2.
completion: DISPATCH_BRANCH_MIGRATION_COMPLETE | DISPATCH_BRANCH_MIGRATION_BLOCKED
