status: READY
task_id: GOV-GOVERNANCE-SEMANTIC-CLEANUP-20260911-36
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 4db3e8aa929ed82ff28ba5d30bdbc17a74e61984
ingress: DATA/Download/GPT_HANDOFF_20260911_GOV_SEMANTIC_CLEANUP/HANDOFF.md
use_skills: SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md
feasibility_status: FEASIBLE
feasibility_ref: TEMPORARY/GOV_GOVERNANCE_SEMANTIC_CLEANUP_FEASIBILITY_20260911.md

authority: Job35 result/audit plus current backup/rule_audit/workspace-hygiene skills and governance tooling.
target: remove residual governance responsibility overlap and make Rule Audit PASS machine-evidence-backed.
delta: clean Backup/Rule Audit/Workspace Hygiene boundaries, fix stale control/transient semantics, add eight zero-count semantic checks, and preserve the simplified Job35 architecture.
boundaries: governance/skills/tooling only; preserve Job34 TW-G 29/40 checkpoint, Monster50/Rapid20/model/data truth, Performance vs Profit Sum separation, 2026 holdout, and Job2 gate.
completion: GOV_GOVERNANCE_SEMANTIC_CLEANUP_COMPLETE | GOV_GOVERNANCE_SEMANTIC_CLEANUP_BLOCKED
