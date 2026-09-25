status: COMPLETE
task_id: GOV-CODEX-RUNTIME-UPGRADE-GPT6-ASTRA-20260925
task_class: code_workflow
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: e7ad2ec11a840b16e199ddc9946993329440f522
dispatch_parent_commit: ec28b503c7e2f2f122ccdd8d931cf52462171b68
mainline_job: JOB3
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: TASK
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: CODEXASTRA
ingress: DATA/Download/CODEX_RUNTIME_MODEL_UPGRADE_GPT6_ASTRA_20260925.md
use_skills: SKILLS/backup/SKILL.md,SKILLS/workspace-hygiene/SKILL.md
additional_skills: global:implement,global:tdd,global:code-review

objective:
Configure future Codex sessions for TW_Stock to use GPT-6 Astra with High reasoning when the installed runtime and current account support it. Verify the exact supported runtime/config mechanism first, back up any external config before mutation, change only model/reasoning fields, and fail closed rather than silently falling back. Do not perform deferred prompt/skill/governance slimming or alter strategy research.

incremental_read:
1. README.md
2. CENTRAL/CURRENT_STATUS.md
3. CENTRAL/ACTIVE_JOB_CONTRACT.json
4. declared ingress
5. exact local Codex runtime/config pointers only
No broad repo rescan.

terminal_behavior:
Run discovery -> scoped backup -> configuration -> verification -> terminal evidence continuously.
Terminalize only as CODEX_GPT6_ASTRA_HIGH_CONFIGURED or CODEX_GPT6_ASTRA_BLOCKED.
Do not silently fall back to another model.
Do not start Job4 or inspect/use 2026 strategy outcomes.
