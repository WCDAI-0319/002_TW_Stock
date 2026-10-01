status: RUNNING
task_id: GOV-REPO-GITHUB-SLIMMING-20261002
task_class: repository_cleanup
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: ccd22f4375d3233f2261aa22a47f4a7837e0317e
dispatch_parent_commit: 3f845c361135b575c8613a2a1f0fee16e5240f40
mainline_job: JOB4_5
reopen_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: REPOSLIM20261002
ingress: DATA/Download/TW_Stock_Repository_GitHub_Slimming_Plan_20261002.txt
recommended_level: LEVEL_4
recommended_runtime_display: GPT-6.1 Sol / XHigh
recommended_profile: SOL_XHIGH
recommended_profile_reason: destructive whole-repo cleanup plus Git history rewrite and cross-owner canonical-reference validation
execution_profile: SOL_XHIGH
runtime_model: gpt-6.1-sol
runtime_reasoning_effort: xhigh
executor_thread_id: 01a0f154-2339-7241-9c66-3f0c503c2df4
execution_checkout: C:/Users/User/Desktop/OPEN_AI/TW_Stock
input_path: CENTRAL/CODEX_INPUT.md
input_hash_or_blob: 7a2d159cad5afd4ddcda7c8d4be998515d1ef994
scope_paths: MODEL/**, CODE/**, DATA/**, HISTORY/**, RESULTS/**, docs/**, CENTRAL/**, SKILLS/**, tools/**, tests/**, .github/**, README.md, AGENTS.md

skill_route_class: repository_cleanup
resolved_skill_chain: SKILLS/workspace-hygiene/SKILL.md|SKILLS/rule_audit/SKILL.md|SKILLS/backup/SKILL.md|SKILLS/cleanup/SKILL.md|SKILLS/validation/SKILL.md|SKILLS/data/SKILL.md
governance_stage_bundle: workspace-hygiene>rule_audit>backup>cleanup>workspace-hygiene
execution_scope: ROADMAP_JOB
executor_status: ACTIVE
executor_note: RUNNING lock acquired; executor continues in the current control flow
running_main_base: ccd22f4375d3233f2261aa22a47f4a7837e0317e
running_input_blob: 7a2d159cad5afd4ddcda7c8d4be998515d1ef994
