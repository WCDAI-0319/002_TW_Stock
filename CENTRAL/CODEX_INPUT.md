status: COMPLETE
task_id: GOV-PRIOR-JOB-REOPEN-PATH-20261002
task_class: governance_repair
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: e50450b610793ddb2e52de6325cd05630fb495e2
dispatch_parent_commit: 78ba902d6196486b8334671e30c5501e9230792a
mainline_job: JOB4_5
reopen_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOVPRIORJOBREOPEN
ingress: DATA/Download/GOV-PRIOR-JOB-REOPEN-PATH-20261002.md
recommended_level: LEVEL_4
recommended_runtime_display: GPT-6.1 Sol / XHigh
recommended_profile: SOL_XHIGH
recommended_profile_reason: bounded governance authority-path repair
execution_profile: SOL_XHIGH
runtime_model: gpt-6.1-sol
runtime_reasoning_effort: xhigh
executor_thread_id: 01a0f154-2339-7241-9c66-3f0c503c2df4
execution_checkout: C:/Users/User/Desktop/OPEN_AI/TW_Stock
use_skills: SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/backup/SKILL.md
required_skills: SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/backup/SKILL.md

# Prior-Job Reopen Path Repair

authority:
User explicitly decided current Capital Rotation/model-tuning work must return from Job4.5 to Job4. This task repairs only the missing lawful authority path; it does not run research.

target:
Extend the existing governance flow minimally so an explicitly user-authorized reopen of the immediately previous Roadmap Job can pass fail-closed checks. Preserve same-Job reopen and normal forward transition semantics. No new lifecycle state/controller.

boundaries:
Governance/tooling/tests only. Preserve all research/model/data truth, V4, KPI, G, <=15 holdings, 2026 seal, Freeze/production and Job5/6 gates. Do not publish Capital Rotation research READY here. Do not perform file/repo slimming.

completion:
Focused implementation and regression proving Job4.5 -> Job4 explicit prior-Job reopen is lawful only with exact user-bound metadata while invalid/non-adjacent/stale/reserved cases fail closed. One focused independent review, selected governance CI and matching COMPLETE ACK.

recovery:
Incremental read only. Use exact current authority and directly coupled tooling/tests. Do not broaden to unrelated governance.
