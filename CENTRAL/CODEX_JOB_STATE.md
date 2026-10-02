status: RUNNING
task_id: GOV-SLIMMING-INCIDENT-MODEL-EQUIVALENCE-20261002
task_class: governance_repair
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 460f6f8b568f0e4d71eea6cb362e453e674a1acd
dispatch_parent_commit: a23f052218e4268f6c4c0d091117789eaf8cc008
mainline_job: JOB4_5
reopen_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOVSLIMMODELEQV
ingress: DATA/Download/GOV-SLIMMING-INCIDENT-MODEL-EQUIVALENCE-20261002.md
recommended_level: LEVEL_4
recommended_runtime_display: GPT-6.1 Sol / XHigh
recommended_profile: SOL_XHIGH
recommended_profile_reason: reserved-action governance repair plus cross-module deterministic behavioral equivalence validation
execution_profile: SOL_XHIGH
runtime_model: gpt-6.1-sol
runtime_reasoning_effort: xhigh
executor_thread_id: 01a0f154-2339-7241-9c66-3f0c503c2df4
execution_checkout: C:/Users/User/Desktop/OPEN_AI/TW_Stock
input_path: CENTRAL/CODEX_INPUT.md
input_hash_or_blob: d96183bafc6d0581d4461aedab5a66d490b75b56
scope_paths: CENTRAL/WORKSPACE_POLICY.md, CENTRAL/CURRENT_STATUS.md, CENTRAL/MAINLINE_AUTHORIZATION.json, CENTRAL/ACTIVE_JOB_CONTRACT.json, CENTRAL/DISPATCH_CONTRACT.md, MODEL/LATEST_MODEL.md, MODEL/modules/**, CODE/research/run_job4_capital_priority.py, DATA/derived/gov_slimming_incident_model_equivalence_20261002/**, DATA/derived/job4_v3_capital_priority_coverage_20260928/**, RESULTS/GOV-SLIMMING-INCIDENT-MODEL-EQUIVALENCE-20261002.md, tools/**, tests/**

skill_route_class: governance_repair
resolved_skill_chain: SKILLS/workspace-hygiene/SKILL.md|SKILLS/rule_audit/SKILL.md|SKILLS/backup/SKILL.md|SKILLS/validation/SKILL.md|SKILLS/data/SKILL.md
governance_stage_bundle: workspace-hygiene>rule_audit>backup>rule_audit>workspace-hygiene
execution_scope: ROADMAP_JOB
executor_status: ACTIVE
executor_note: RUNNING lock acquired; executor continues in the current control flow
running_main_base: 460f6f8b568f0e4d71eea6cb362e453e674a1acd
running_input_blob: d96183bafc6d0581d4461aedab5a66d490b75b56
