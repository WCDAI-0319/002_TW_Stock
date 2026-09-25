status: COMPLETE
task_id: JOB3-T86-INFORMATION-VALUE-TEST-20260925
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: f56fb883a4753a19ba170537cae6ad1367e3091f
dispatch_parent_commit: 56aacff8501df0f649a647f079685f7b98d623ce
mainline_job: JOB3
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: TASK
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB3T86VALUE
ingress: DATA/Download/JOB3_T86_INFORMATION_VALUE_TEST_20260925.md
use_skills: SKILLS/research/SKILL.md,SKILLS/data/SKILL.md,SKILLS/validation/SKILL.md,SKILLS/performance/SKILL.md,SKILLS/profit_sum/SKILL.md,SKILLS/backup/SKILL.md,SKILLS/rule_audit/SKILL.md,SKILLS/workspace-hygiene/SKILL.md
additional_skills: global:diagnosing-bugs,global:tdd,global:implement,global:code-review

objective:
Measure whether trust-qualified reconstructed T86 institutional-flow data adds decision-time information beyond the incumbent ret20 ranking. Compare ret20, T86-only, and ret20+T86 through diagnostic separability and pure-ranking 2017-2025 stateful YEARLY_RESET NAV while holding all non-ranking modules fixed. Do not reopen Job3 Rescue, promote a model, start Job4, or inspect/use 2026 strategy outcomes.

incremental_read:
1. README.md
2. CENTRAL/CURRENT_STATUS.md
3. CENTRAL/ACTIVE_JOB_CONTRACT.json
4. DATA/T86_OBSERVED_VERSION_CONTRACT.md
5. declared ingress
6. RESULTS/JOB3_T86_TIMING_REVISION_HISTORICAL_REBUILD_20260925.md
7. RESULTS/JOB3_RESCUE_EXHAUSTIVE_REACHABLE_ENVELOPE_20260925.md
8. exact ret20 / leader / T86 normalized pointers needed by T0-T6
No broad repo rescan.

terminal_behavior:
Run T0-T6 continuously under this one TASK lock.
Do not stop after feature construction, separability, a rejected score, or one NAV.
Terminalize only as T86_NO_INCREMENTAL_INFORMATION_VALUE, T86_INCREMENTAL_SEPARABILITY_NO_NAV_VALUE, or T86_INCREMENTAL_INFORMATION_AND_NAV_VALUE_SUPPORTED.
Do not reopen Rescue, promote a model, start Job4, or inspect/use 2026 strategy outcomes.
