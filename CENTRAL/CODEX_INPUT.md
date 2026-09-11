status: COMPLETE
task_id: GOV-GOVERNANCE-SEMANTIC-CLEANUP-20260911-36
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 6fdcd156e448b64f2e51e7b5198339a6ec4fda1d
dispatch_parent_commit: acffc645d67ccc4e5af58a3b92d401278b9e69c1
rearm_reason: prior Job36 was rejected at preflight as stale; no substantive Job36 work ran; scope expanded by user request
ingress: DATA/Download/GPT_HANDOFF_20260911_GOV_SEMANTIC_CLEANUP/HANDOFF.md
use_skills: SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md
feasibility_status: FEASIBLE
feasibility_ref: TEMPORARY/GOV_GOVERNANCE_SEMANTIC_CLEANUP_FEASIBILITY_20260911.md
mainline_job: JOB1
uses_2026_outcomes: false

authority: Job35 result plus current governance/tools/skills/model-authority metadata and the read-only institutional risk audit.
target: complete Job36 as one consolidated institutional-hardening job, removing residual semantic overlap and all identified workflow/governance failure modes.
delta: implement the full handoff in one execution; prefer deletion/merging and machine-verifiable ownership over new prose-only guards; keep Job34 research/data checkpoint unchanged.
boundaries: governance/tooling/authority-metadata/CI/local-backup durability only; no strategy formula, alpha, Monster50/Rapid20/TW-G research truth, 2026 outcome, Job2, allocation, sizing, NAV, or optimization changes.
completion: GOV_GOVERNANCE_SEMANTIC_CLEANUP_COMPLETE | GOV_GOVERNANCE_SEMANTIC_CLEANUP_BLOCKED
