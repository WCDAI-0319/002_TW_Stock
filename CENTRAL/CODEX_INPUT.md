status: READY
task_id: JOB3-GENERAL-SOLUTION-GXM-CONCENTRATION-20260927
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: bccdba098c417a1ffa80b98595167e281a94f242
dispatch_parent_commit: 1f4430ebeb34b4bcefa4be300348f806931bffce
mainline_job: JOB3
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB3GENERAL
ingress: DATA/Download/JOB3_GENERAL_SOLUTION_GXM_CONCENTRATION_20260927.md
canonical_plan: docs/superpowers/plans/2026-09-27-job3-general-solution-gxm-concentration.md
use_skills: SKILLS/research/SKILL.md,SKILLS/data/SKILL.md,SKILLS/optimize/SKILL.md,SKILLS/validation/SKILL.md,SKILLS/performance/SKILL.md,SKILLS/profit_sum/SKILL.md,SKILLS/backup/SKILL.md,SKILLS/rule_audit/SKILL.md,SKILLS/workspace-hygiene/SKILL.md
architecture_review_triggers: roadmap_phase

objective:
Find a year-agnostic GENERAL_SOLUTION_V1 on the corrected target-weight engine by separating G participation from I/M discrimination/concentration and loser dilution, then testing only supported interactions and lifecycle. Add/Reduce/action-count optimization is deferred to Job3.5.

incremental_read:
1. README.md
2. CENTRAL/CURRENT_STATUS.md
3. CENTRAL/ACTIVE_JOB_CONTRACT.json
4. CENTRAL/ROADMAP.md Job3-Job4 section
5. canonical_plan
6. RESULTS/JOB4_TARGET_WEIGHT_SEMANTIC_REPAIR_20260926.md
7. RESULTS/JOB4_IM_ADDREDUCE_LIFECYCLE_OPTIMIZATION_20260926.md
8. exact G/I/M/leader-exposure evidence pointers named by the plan
No broad repo rescan.

continuous_execution:
Acquire one ROADMAP_JOB lock and run all ordered blocks continuously.
Failed family/candidate/cell is a checkpoint, not a user-facing stop.
Do not start Job3.5 or later Jobs; do not read 2026; do not automatically Freeze.

terminal_outcomes:
JOB3_GENERAL_SOLUTION_V1__AWAITING_USER_GATE
JOB3_GENERAL_SOLUTION_TRADEOFFS__AWAITING_USER_DECISION
JOB3_GENERAL_SOLUTION_SEARCH_BUDGET_EXHAUSTED__NO_ROBUST_WINNER
