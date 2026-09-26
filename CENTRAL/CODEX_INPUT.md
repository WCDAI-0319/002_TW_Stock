status: COMPLETE
task_id: JOB4-G-CONDITIONED-RECURSIVE-OPTIMIZATION-20260925
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 9685a1e8c451065d15d63f2ede1a0f4a8a0192bd
dispatch_parent_commit: 09eb106d0d3988049b1805d470a05741a9f7c925
mainline_job: JOB4
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB4FINAL
ingress: DATA/Download/JOB4_ONE_SHOT_PLAN_20260925.md
required_skills: SKILLS/research/SKILL.md,SKILLS/data/SKILL.md,SKILLS/validation/SKILL.md,SKILLS/performance/SKILL.md,SKILLS/profit_sum/SKILL.md,SKILLS/backup/SKILL.md,SKILLS/rule_audit/SKILL.md,SKILLS/workspace-hygiene/SKILL.md
use_skills: SKILLS/research/SKILL.md,SKILLS/data/SKILL.md,SKILLS/validation/SKILL.md,SKILLS/performance/SKILL.md,SKILLS/profit_sum/SKILL.md,SKILLS/backup/SKILL.md,SKILLS/rule_audit/SKILL.md,SKILLS/workspace-hygiene/SKILL.md

objective:
Execute the user-authorized Job4 G-conditioned recursive optimization exactly through FOUNDATION, two bounded optimization rounds, validation, and a final decision package. Operate only within the active Job4 Contract and the canonical plan; retain the current frozen composition unless the user later elects a Freeze.

incremental_read:
1. README.md
2. CENTRAL/CURRENT_STATUS.md
3. CENTRAL/ACTIVE_JOB_CONTRACT.json
4. declared ingress
5. docs/superpowers/plans/2026-09-25-job4-execution-plan.md
6. only the exact baseline and source pointers required by the active foundation block

terminal_behavior:
Hold one ROADMAP_JOB lock through all contract blocks. A branch failure is recorded and followed by the next authorized causal path. Do not Freeze, start Job5, or read 2026 strategy outcomes. Terminalize only through the active contract's permitted dispositions and final decision package.
