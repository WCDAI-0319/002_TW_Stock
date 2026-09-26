status: READY
task_id: JOB4-FINAL-INTEGRATED-MODEL-SEARCH-20260926
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 9daa7a23c488b25990a1de7c04d9da70bf45bed6
dispatch_parent_commit: 94803e5a36106fdeaa1ae9080285c11946416d24
mainline_job: JOB4
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB4FINALMODEL
ingress: DATA/Download/JOB4_FINAL_INTEGRATED_MODEL_SEARCH_20260926.md
canonical_plan: docs/superpowers/plans/2026-09-26-job4-final-integrated-search.md
use_skills: SKILLS/research/SKILL.md,SKILLS/data/SKILL.md,SKILLS/optimize/SKILL.md,SKILLS/validation/SKILL.md,SKILLS/performance/SKILL.md,SKILLS/profit_sum/SKILL.md,SKILLS/backup/SKILL.md,SKILLS/rule_audit/SKILL.md,SKILLS/workspace-hygiene/SKILL.md
architecture_review_triggers: roadmap_phase

objective:
Continue Job4 until a Final Integrated Model candidate or explicit bounded search-budget exhaustion. Attribute return leakage from selection through capital recycle, then run only evidence-backed bounded architecture repairs. The prior G-conditioned Job4 transaction is retained evidence, not the end of Job4.

incremental_read:
1. README.md
2. CENTRAL/CURRENT_STATUS.md
3. CENTRAL/ACTIVE_JOB_CONTRACT.json
4. CENTRAL/ROADMAP.md Job4-Job6 section
5. canonical_plan
6. MODEL/JOB2_LIFECYCLE_FREEZE_20260921.yaml
7. RESULTS/JOB4_FINAL_DECISION_PACKAGE_20260925.md
8. RESULTS/JOB3_RESCUE_EXHAUSTIVE_REACHABLE_ENVELOPE_20260925.md
9. RESULTS/JOB3_REVISION_0050_TOTAL_RETURN_RECONCILIATION_20260921.md
10. exact manifests/pointers required by the plan
No broad repo rescan.

continuous_execution:
Acquire one ROADMAP_JOB lock and run FOUNDATION_ACCOUNTING_PARITY -> RETURN_LEAKAGE_ATTRIBUTION -> BOTTLENECK_RANKING -> up to three TARGETED_ARCHITECTURE_REPAIR_WAVES -> FINALIST_INTEGRATION -> ROBUSTNESS_VALIDATION -> FINAL_PACKAGE.
A failed mechanism/family/wave is not a user-facing stop.
Resume the same task/lock after environment interruption.
Do not start Job5 or Job6, do not read 2026 strategy outcomes, and do not automatically Freeze a finalist.

terminal_outcomes:
JOB4_FINAL_MODEL_CANDIDATE__AWAITING_USER_FREEZE
JOB4_FINAL_MODEL_TRADEOFF_CANDIDATES__AWAITING_USER_DECISION
JOB4_FINAL_SEARCH_BUDGET_EXHAUSTED__NO_ROBUST_CANDIDATE
