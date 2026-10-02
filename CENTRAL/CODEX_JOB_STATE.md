status: RUNNING
task_id: GOV-ACTION-OWNER-INVALIDATION-LEAN-ROUTING-20261002
task_class: governance_repair
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: bb59b9187005e5694000ffb3bc3479f8687acf49
dispatch_parent_commit: 0ce06142cf43f8a6c2877bd178505e2bedd2efbd
mainline_job: JOB4_5
reopen_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOVLEANROUTE2
ingress: DATA/Download/GOV-ACTION-OWNER-INVALIDATION-LEAN-ROUTING-20261002.md
recommended_level: LEVEL_4
recommended_runtime_display: GPT-6.1 Sol / XHigh
recommended_profile: SOL_XHIGH
recommended_profile_reason: cross-cutting governance routing, rollback-minimization and terminal receipt-invalidation architecture
execution_profile: SOL_XHIGH
runtime_model: gpt-6.1-sol
runtime_reasoning_effort: xhigh
executor_thread_id: 01a0f154-2339-7241-9c66-3f0c503c2df4
execution_checkout: C:/Users/User/Desktop/OPEN_AI/TW_Stock
input_path: CENTRAL/CODEX_INPUT.md
input_hash_or_blob: c62109f982ac621b1f6059616013bc293a94d4ab
scope_paths: CENTRAL/WORKSPACE_POLICY.md, CENTRAL/SKILL_ROUTING_POLICY.json, CENTRAL/DISPATCH_CONTRACT.md, SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/data/SKILL.md, tools/skill_router.py, tools/workflow_policy_projection.py, tools/execution_readiness.py, tools/do_job_preflight.ps1, tools/finalize_dispatch.ps1, .github/workflows/governance.yml, tests/test_lean_validation.py, tests/test_skill_router_architecture_review.py, tests/test_workflow_skill_integration_v2.py, tests/test_execution_recovery_guards.py, tests/test_skill_routing_minimality.py, RESULTS/GOV-ACTION-OWNER-INVALIDATION-LEAN-ROUTING-20261002.md

skill_route_class: governance_repair
resolved_skill_chain: SKILLS/workspace-hygiene/SKILL.md|SKILLS/rule_audit/SKILL.md|SKILLS/backup/SKILL.md
governance_stage_bundle: workspace-hygiene>rule_audit>backup>rule_audit>workspace-hygiene
execution_scope: ROADMAP_JOB
executor_status: ACTIVE
executor_note: RUNNING lock acquired; executor continues in the current control flow
running_main_base: bb59b9187005e5694000ffb3bc3479f8687acf49
running_input_blob: c62109f982ac621b1f6059616013bc293a94d4ab
