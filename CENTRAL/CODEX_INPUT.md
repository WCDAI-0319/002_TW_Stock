status: READY
task_id: JOB4-LEADER-AUTOPSY-PIPELINE-TUNE-20260926
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: c362f803bf9b5c37421525b9e1bd9c314c832860
dispatch_parent_commit: ee8365ec33d4666da2a332d0e33fc4314bcde3a3
mainline_job: JOB4
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB4LEADERAUTOPSY
ingress: DATA/Download/JOB4_LEADER_AUTOPSY_PIPELINE_TUNE_20260926.md
use_skills: SKILLS/research/SKILL.md,SKILLS/data/SKILL.md,SKILLS/optimize/SKILL.md,SKILLS/validation/SKILL.md,SKILLS/performance/SKILL.md,SKILLS/profit_sum/SKILL.md,SKILLS/backup/SKILL.md,SKILLS/rule_audit/SKILL.md,SKILLS/workspace-hygiene/SKILL.md

objective:
Perform identity/lot-level leader autopsy for 2019/2024/2025 across the entire decision/capital/lifecycle pipeline, then sequentially tune every material repairable leakage stage with year-agnostic decision-time rules and full 2017-2025 stateful ablation before the Job4 Freeze decision.

incremental_read:
README -> CURRENT_STATUS -> ACTIVE_JOB_CONTRACT -> ingress -> current Job4 finalist report/evidence -> Job3 reachability/conversion evidence -> exact module/engine pointers needed by the funnel.
No broad repo rescan.

continuous_execution:
Acquire one ROADMAP_JOB lock. Run every ordered block in ACTIVE_JOB_CONTRACT continuously. Do not stop after attribution, one stage, one candidate, or one failed tune. Resume SAME task/lock after environment interruption.

boundaries:
No automatic Freeze. No Job5/Job6. No 2026 outcomes. No G definition/cap change. Diagnostic hindsight never enters live rules.
