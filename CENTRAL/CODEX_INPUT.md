status: COMPLETE
task_id: JOB4-TARGET-WEIGHT-SEMANTIC-REPAIR-20260926
task_class: code_workflow
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 941926b062789f415c2c32e2fcbed69956cd828a
dispatch_parent_commit: b3a77b63b7a92d42521e4f6f27b220f2bab3f791
mainline_job: JOB4
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB4TARGETWEIGHT
ingress: DATA/Download/JOB4_TARGET_WEIGHT_SEMANTIC_REPAIR_20260926.md
canonical_plan: docs/superpowers/plans/2026-09-26-job4-target-weight-semantic-repair.md
use_skills: SKILLS/research/SKILL.md,SKILLS/data/SKILL.md,SKILLS/validation/SKILL.md,SKILLS/performance/SKILL.md,SKILLS/profit_sum/SKILL.md,SKILLS/backup/SKILL.md,SKILLS/rule_audit/SKILL.md,SKILLS/workspace-hygiene/SKILL.md
architecture_review_triggers: roadmap_phase

objective:
Audit and repair the mismatch between the user's canonical G?I?M full-portfolio target-weight semantics and the current residual-capacity Block G execution engine. Build a separate target-weight engine, prove semantics with focused tests, replay 2017-2025 with upstream rules fixed, redo leader exposure attribution, and inventory evidence for the subsequent add/reduce algorithm task.

incremental_read:
README -> CURRENT_STATUS -> ACTIVE_JOB_CONTRACT -> canonical_plan -> exact Allocation/Sizing/Block-G/Run1 semantic pointers named by the plan.
No broad repo rescan.

terminal_outcomes:
JOB4_TARGET_WEIGHT_BASELINE_REBUILT__AWAITING_ALGORITHM_TUNE
JOB4_TARGET_WEIGHT_SEMANTICS_BLOCKED__EXACT_MISSING_AUTHORITY
