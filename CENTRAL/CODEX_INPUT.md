status: COMPLETE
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

preflight_recovery_authorization:
The user explicitly authorizes one-time recovery from the failed preflight for THIS READY task.
Observed blockers: 146 untracked artifacts left by the completed prior Job4 block, and a stale local main at 1b16d6d61a11fd200584dd75a79fa2bf79f5bb07 while origin/main and this READY dispatch base are 9daa7a23c488b25990a1de7c04d9da70bf45bed6.
Remote ancestry has been coordinator-verified: 9daa7a23 is a pure descendant of 1b16d6d6 (ahead by 12, behind by 0).

Recovery is authorized BEFORE rerunning normal do-job preflight:
1. Inventory only the 146 preflight-blocking untracked paths from the prior Job4 block, with relative path, size, and SHA256 where practical.
2. Do not delete unique or ambiguous evidence. Do not touch tracked/staged files, prior terminal evidence, Job1/Job2/Job3 evidence, or existing quarantine.
3. Proven disposable runtime/cache may be removed only with manifest disposition. Proven replay/detail artifacts that are unique or ambiguous must be moved outside the repository to a NEW sibling quarantine directory dedicated to this recovery. Preserve relative paths and a manifest mapping source -> disposition -> SHA256/size.
4. Do not commit the replay/runtime payload merely to make the tree clean.
5. Verify tracked worktree is unchanged and the repository is clean after recovery.
6. Fetch origin and fast-forward the local main from 1b16d6d6 to the already-authorized origin/main 9daa7a23 using ff-only semantics. No reset --hard, force, rebase, merge commit, or branch rewrite. If origin/main is no longer exactly the dispatch base, STOP and report the new SHA rather than guessing.
7. Re-read CENTRAL/MAINLINE_AUTHORIZATION.json, CENTRAL/ACTIVE_JOB_CONTRACT.json, CENTRAL/CURRENT_STATUS.md and the READY pair after fast-forward. Require exact task/base/Job4 agreement.
8. Rerun the ordinary do job preflight once. Do not bypass/disable validators or fabricate a lock.
9. If preflight returns EXECUTE, acquire the single ROADMAP_JOB lock and continue the authorized Job4 Final Integrated Model Search. If it returns STOP for a new reason, report that exact blocker.

This authorization is scoped only to the stated preflight recovery and does not authorize broader workspace cleanup.

