status: COMPLETE
task_id: JOB4-JOB45-SKILL-ROUTER-COMPAT-REPAIR-20260929
task_class: code_workflow
skill_route_override: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: e0cf75bb9cb6ec6b84a710910f8325578e2ed5d3
dispatch_parent_commit: 183d2c69700397a94979553ceed6ce53d5ac6157
mainline_job: JOB4
reopen_job: JOB4
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB4ROUTER
ingress: DATA/Download/JOB4-JOB45-SKILL-ROUTER-COMPAT-REPAIR-20260929.md
use_skills: SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md

objective:
Repair only the skill_router fractional Job4.5 phase validation bug exposed by the STOP preflight. Preserve all authorization and safety guards, add focused tests and audit, publish exact-SHA CI and ACK. This remains Job4 and does not execute Job4.5.
