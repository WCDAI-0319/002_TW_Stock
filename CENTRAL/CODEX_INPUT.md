status: COMPLETE
task_id: GOV-CODEX-EXECUTION-PLANNER-20261002
task_class: governance_repair
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 116cc3d4f9498d1acd69bc9b223605c4c9e59477
dispatch_parent_commit: 7000b8cc5740b6514f21c6c088f2b192990fa736
mainline_job: JOB4_5
reopen_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOVEXECPLANNER1
ingress: DATA/Download/GOV-CODEX-EXECUTION-PLANNER-20261002.md
recommended_level: LEVEL_4
recommended_runtime_display: GPT-6.1 Sol / XHigh
recommended_profile: SOL_XHIGH
recommended_profile_reason: governance architecture migration introducing a mandatory Codex-side execution-plan compiler with dynamic selective invalidation
execution_profile: SOL_XHIGH
runtime_model: gpt-6.1-sol
runtime_reasoning_effort: xhigh
executor_thread_id: 01a0f953-5512-7d02-afad-80fd2b960e33
execution_checkout: C:/Users/User/Desktop/OPEN_AI/TW_Stock
task_actions: GOVERNANCE_SEMANTICS
use_skills: SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md
required_skills: SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md
scope_paths: CENTRAL/WORKSPACE_POLICY.md, CENTRAL/SKILL_ROUTING_POLICY.json, CENTRAL/DISPATCH_CONTRACT.md, SKILLS/execution-planner/SKILL.md, tools/execution_planner.py, tools/skill_router.py, tools/work_unit_router.py, tools/job_controller.py, tools/jev_checkpoints.py, tools/execution_readiness.py, tools/do_job_preflight.ps1, tools/set_executor_status.ps1, tools/finalize_dispatch.ps1, .github/workflows/governance.yml, tests/test_execution_planner.py, tests/test_execution_recovery_guards.py, tests/test_lean_validation.py, tests/test_workflow_skill_integration_v2.py, tests/test_dispatch_content_compliance.py, tests/test_dispatch_running_lock.py
read_paths: CENTRAL/AI_RUNTIME_LEVELS.json, tools/runtime_levels.py, tools/retry_guard.py, SKILLS/backup/SKILL.md, SKILLS/cleanup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/profit_sum/SKILL.md, SKILLS/release/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

# Codex Execution Planner governance migration

authority:
Implement the exact user-authorized ingress as one same-Job governance repair using the pre-task governance contract.

target:
Create the Codex-side mandatory Execution Planner/general-contractor layer, thin GPT intent contract, fixed library call graph, Jev-bounded optimization, uniqueness enforcement and dependency-based selective redo/replan.

boundaries:
Governance only. The new Planner cannot self-authorize this migration and activates only for subsequent tasks after terminal PASS/CI/ACK. No model/data/research semantics, replay, Capital Rotation, 2026, Job transition, Freeze/production or destructive Git action.

completion:
Machine-enforced Planner architecture and tests satisfy the ingress, existing lean invalidation/CI behavior remains green, exact-SHA CI passes and matching ACK completes.
