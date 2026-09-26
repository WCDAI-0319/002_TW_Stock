status: COMPLETE
task_id: JOB4-IM-ADDREDUCE-LIFECYCLE-OPTIMIZATION-20260926
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 03efb04aff4b254dd41b11d60366da6ff8217077
dispatch_parent_commit: bfc14f43acf620f068adfad06c35a5dafc796ba3
mainline_job: JOB4
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB4IMARLIFE
ingress: DATA/Download/JOB4_IM_ADDREDUCE_LIFECYCLE_OPTIMIZATION_20260926.md
canonical_plan: docs/superpowers/plans/2026-09-26-job4-im-addreduce-lifecycle.md
use_skills: SKILLS/research/SKILL.md,SKILLS/data/SKILL.md,SKILLS/optimize/SKILL.md,SKILLS/validation/SKILL.md,SKILLS/performance/SKILL.md,SKILLS/profit_sum/SKILL.md,SKILLS/backup/SKILL.md,SKILLS/rule_audit/SKILL.md,SKILLS/workspace-hygiene/SKILL.md
architecture_review_triggers: roadmap_phase

objective:
On the corrected full-cohort target-weight engine, recover/rebuild decision-time I×M, then optimize add/reduce execution and turnover around fixed targets, then optimize winner lifecycle/40BD, then integrate and validate 2017-2025. Preserve layer-by-layer causality and keep 2026 sealed.

incremental_read:
1. README.md
2. CENTRAL/CURRENT_STATUS.md
3. CENTRAL/ACTIVE_JOB_CONTRACT.json
4. canonical_plan
5. RESULTS/JOB4_TARGET_WEIGHT_SEMANTIC_REPAIR_20260926.md
6. exact semantic ownership / evidence inventory / corrected-engine pointers
7. targeted HISTORY/DATA pointers only for I/M lineage recovery
No broad repo rescan.

continuous_execution:
Acquire one ROADMAP_JOB lock and run IM_LINEAGE_RECOVERY -> IM_TARGET_WEIGHT_REPLAY -> ADD_REDUCE_OPTIMIZATION -> WINNER_LIFECYCLE_OPTIMIZATION -> INTERACTION_INTEGRATION -> FINAL_VALIDATION -> FINAL_PACKAGE.
Candidate/family failure is not a stop.
If interrupted, resume the same task/lock from durable checkpoint.

terminal_outcomes:
JOB4_INTEGRATED_FINAL_CANDIDATE__AWAITING_USER_FREEZE
JOB4_INTEGRATED_TRADEOFF_CANDIDATES__AWAITING_USER_DECISION
JOB4_IM_ADDREDUCE_LIFECYCLE__NO_ROBUST_IMPROVEMENT
