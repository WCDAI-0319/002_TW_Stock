status: COMPLETE
task_id: JOB3-T86-TIMING-REVISION-HISTORICAL-REBUILD-20260925
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 48ea55df186a152dc88e1ec4303e380d179e1a66
dispatch_parent_commit: e9894d4b9b7eedf4b07ad8c675f1ef53c51f65ca
mainline_job: JOB3
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: TASK
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB3T86REBUILD
ingress: DATA/Download/JOB3_T86_TIMING_REVISION_HISTORICAL_REBUILD_20260925.md
use_skills: SKILLS/research/SKILL.md,SKILLS/data/SKILL.md,SKILLS/validation/SKILL.md,SKILLS/backup/SKILL.md,SKILLS/rule_audit/SKILL.md,SKILLS/workspace-hygiene/SKILL.md
additional_skills: global:diagnosing-bugs,global:tdd,global:implement,global:code-review

objective:
Resolve the exact free TWSE T86 publication/available-at and revision/overwrite evidence blocker without weakening the project trust policy. If forward PIT becomes certifiable, immediately reconstruct and validate 2017-2025 T86 in the same task. Do not perform alpha/backtest work, start Job4, or inspect/use 2026 strategy outcomes.

incremental_read:
1. README.md
2. CENTRAL/CURRENT_STATUS.md
3. CENTRAL/ACTIVE_JOB_CONTRACT.json
4. DATA/PROJECT_DATA_TRUST_POLICY.md
5. declared ingress
6. RESULTS/JOB3_INFORMATION_EXPANSION_T86_PIT_GATE_20260925.md
7. DATA/derived/job3_t86_pit_gate_20260925/t86_forward_gate_20260925.json
8. exact T86 capture/source authority pointers required by T0-T6
No broad repo rescan.

terminal_behavior:
Run T0-T6 continuously under this one TASK lock.
Do not stop after source probes, captures, forward certification, or historical download.
If forward certification passes, rebuild 2017-2025 directly without a new user gate.
Terminalize only as T86_FORWARD_TIMING_REVISION_BLOCKED, T86_FORWARD_CERTIFIED__HISTORICAL_REBUILD_FAILED, or T86_FORWARD_CERTIFIED__HISTORICAL_REBUILD_VERIFIED.
Do not start Job4 or inspect/use 2026 strategy outcomes.
