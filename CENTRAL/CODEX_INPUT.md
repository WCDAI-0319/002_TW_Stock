status: READY
task_id: JOB3-INFORMATION-EXPANSION-T86-PIT-GATE-20260925
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: c1c2706e96e3996052035e383799dcacda7f1cba
dispatch_parent_commit: 8b87be87723a4cc602feaf5e48d28b05d978c3db
mainline_job: JOB3
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: TASK
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB3T86GATE
ingress: DATA/Download/JOB3_INFORMATION_EXPANSION_T86_PIT_GATE_20260925.md
use_skills: SKILLS/research/SKILL.md,SKILLS/data/SKILL.md,SKILLS/validation/SKILL.md,SKILLS/performance/SKILL.md,SKILLS/profit_sum/SKILL.md,SKILLS/backup/SKILL.md,SKILLS/rule_audit/SKILL.md,SKILLS/workspace-hygiene/SKILL.md
additional_skills: global:diagnosing-bugs,global:tdd,global:implement,global:code-review

objective:
Execute the user-authorized bounded Job3 Information Expansion T86 PIT gate. First certify or fail closed on the official TWSE T86 forward-PIT chain under DATA/PROJECT_DATA_TRUST_POLICY.md. Only if forward certification succeeds, reconstruct 2017-2025 historical T86 and verify historical eligibility. Only if that succeeds, test bounded institutional-flow information value and pure-ranking stateful NAV versus the existing ret20 incumbent. This task must not reopen Job3 Rescue, promote a model, start Job4, or inspect/use 2026 strategy outcomes.

incremental_read:
1. README.md
2. CENTRAL/CURRENT_STATUS.md
3. CENTRAL/ACTIVE_JOB_CONTRACT.json
4. DATA/PROJECT_DATA_TRUST_POLICY.md
5. declared ingress
6. RESULTS/JOB3_RESCUE_EXHAUSTIVE_REACHABLE_ENVELOPE_20260925.md
7. DATA/derived/job3_rescue_20260924/t86_source_gate_20260925.json
8. exact source/data/code pointers needed for T0-T5
No broad repo rescan.

terminal_behavior:
Run T0-T5 continuously under this one TASK lock.
Do not stop at source capture, historical reconstruction, separability, or a single ablation.
Terminalize only at one declared ingress terminal conclusion, or a genuine external dependency with exact blocker evidence.
Do not start Job4.
Do not inspect or use 2026 strategy outcomes.
