status: READY
task_id: GOV-SINGLE-RESPONSIBILITY-LEAN-VALIDATION-20261002
task_class: governance_repair
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 8b69268780bd47aa244b14b13c47b402528d9339
dispatch_parent_commit: 8deb3728f83d194be3f6d4b8640b29b3018c45b8
mainline_job: JOB4_5
reopen_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOVLEANVALIDATION
ingress: DATA/Download/GOV-SINGLE-RESPONSIBILITY-LEAN-VALIDATION-20261002.md
recommended_level: LEVEL_4
recommended_runtime_display: GPT-6.1 Sol / XHigh
recommended_profile: SOL_XHIGH
recommended_profile_reason: multi-surface governance trigger/validation architecture refactor
execution_profile: SOL_XHIGH
runtime_model: gpt-6.1-sol
runtime_reasoning_effort: xhigh
executor_thread_id: 01a0f154-2339-7241-9c66-3f0c503c2df4
execution_checkout: C:/Users/User/Desktop/OPEN_AI/TW_Stock
use_skills: SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/backup/SKILL.md
required_skills: SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/backup/SKILL.md

# Single Responsibility / Lean Validation Refactor

authority:
The user explicitly authorizes this one governance repair. Responsibility uniqueness, trigger uniqueness, Skill-first procedure ownership, minimum reads/tokens, clear responsibility cuts, and semantic consistency are mandatory design constraints.

target:
Refactor the active execution/terminal validation chain as defined by the ingress. Build the trigger-ownership interaction matrix first, then remove unconditional domain post-checks from the global terminal/CI path and make domain validation skill/profile-driven. Repair Rule Audit so trigger conflicts and redundant/no-op validation cannot pass unnoticed.

boundaries:
Governance/workflow architecture only. Preserve CAS/single-writer/exact SHA/ACK, retry/MISS_MODEL/runtime levels/Jev boundaries, Job4.5/V4, MODEL/DATA/research truth, 2026 seal and all user gates. No follow-on governance READY.

completion:
One task. Produce a single-owner responsibility/trigger matrix, minimal universal gate, profile-driven domain validation, verification-only lightweight path, scoped read behavior, Rule Audit trigger-conflict detection, focused regressions and one independent terminal review. The current task may cross the legacy terminal path once while replacing it. Exact-main CI and matching COMPLETE ACK remain required.

recovery:
Incremental read only. Do not perform broad repository scans unless the selected skill and exact active question require them. Critical defects in this refactor may be repaired within the same task; unrelated findings are EVIDENCE_ONLY and nonblocking.
