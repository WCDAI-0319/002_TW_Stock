status: RUNNING
executor_status: INTERRUPTED
executor_note: Exact-SHA governance workflow 37001154828 is pending for published main 6c83fd318491d3e4bc6cff2cc906c430035006ca; same-lock external verification wait
executor_checkpoint: 6c83fd318491d3e4bc6cff2cc906c430035006ca
executor_handoff_grant: DATA/Download/GOV-CODEX-EXECUTION-PLANNER-20261002/executor-handoff.json
executor_handoff_previous_thread_id: 01a0fc0f-7277-7201-9151-b3f635c12761
executor_handoff_claimant_thread_id: 01a0f953-5512-7d02-afad-80fd2b960e33
executor_handoff_grant_consumed: true
executor_handoff_claim_parent: 0d6881fddcf04e64d273fd7377765a32aa5ef49c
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
input_path: CENTRAL/CODEX_INPUT.md
input_hash_or_blob: 7172f181aac7e986434820ec7559a83325162059
task_actions: GOVERNANCE_SEMANTICS
scope_paths: CENTRAL/WORKSPACE_POLICY.md, CENTRAL/SKILL_ROUTING_POLICY.json, CENTRAL/DISPATCH_CONTRACT.md, SKILLS/execution-planner/SKILL.md, tools/execution_planner.py, tools/skill_router.py, tools/work_unit_router.py, tools/job_controller.py, tools/jev_checkpoints.py, tools/execution_readiness.py, tools/do_job_preflight.ps1, tools/set_executor_status.ps1, tools/finalize_dispatch.ps1, .github/workflows/governance.yml, tests/test_execution_planner.py, tests/test_execution_recovery_guards.py, tests/test_lean_validation.py, tests/test_workflow_skill_integration_v2.py, tests/test_dispatch_content_compliance.py, tests/test_dispatch_running_lock.py
read_paths: CENTRAL/AI_RUNTIME_LEVELS.json, tools/runtime_levels.py, tools/retry_guard.py, SKILLS/backup/SKILL.md, SKILLS/cleanup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/profit_sum/SKILL.md, SKILLS/release/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

skill_route_class: governance_repair
resolved_skill_chain: SKILLS/workspace-hygiene/SKILL.md|SKILLS/rule_audit/SKILL.md
governance_stage_bundle: workspace-hygiene>rule_audit>rule_audit>workspace-hygiene
execution_scope: ROADMAP_JOB
running_main_base: 116cc3d4f9498d1acd69bc9b223605c4c9e59477
running_input_blob: 7172f181aac7e986434820ec7559a83325162059
