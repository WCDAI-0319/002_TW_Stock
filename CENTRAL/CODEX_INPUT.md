status: COMPLETE
task_id: GOV-GOVERNANCE-RECONCILE-RETENTION-CLEANUP-20261001
task_class: repository_cleanup
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 6c37f408baf1846d7003bda6a41d7bf260ac8749
dispatch_parent_commit: 558754cf1d9c64e0ffc79e1de02536a890a9e5e6
mainline_job: JOB4_5
reopen_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOVRECONCILECLEANUP
ingress: DATA/Download/GOV-GOVERNANCE-RECONCILE-RETENTION-CLEANUP-20261001.md
execution_profile: SOL_XHIGH
runtime_model: gpt-6.1-sol
runtime_reasoning_effort: xhigh
executor_thread_id: 01a0f154-2339-7241-9c66-3f0c503c2df4
execution_checkout: C:/Users/User/Desktop/OPEN_AI/TW_Stock
use_skills: SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/backup/SKILL.md, SKILLS/cleanup/SKILL.md
required_skills: SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/backup/SKILL.md, SKILLS/cleanup/SKILL.md

# One-shot governance reconciliation and repo retention cleanup

authority:
The user explicitly approved the reviewed V2 reconciliation/retention plan and ordered GO after the prior cancelled governance task reached durable FAILED ACK. This authorization is task-bound and one-shot. It authorizes deletion/compaction only for exact manifest rows proven rebuildable, superseded or redundant and not unique evidence. Unique-evidence deletion remains prohibited.

target:
Execute the attached ingress plan exactly: preserve verified execution correctness, roll back speculative/noncritical governance expansion, add anti-self-expansion and retention boundaries, and clean repository byproducts/obsolete governance/redundant backups using an exact file-level retention manifest.

boundaries:
No research/model/baseline/KPI/G/holdings/2026/Freeze/production change; no replay; no Job transition; no Git-history rewrite; no new generic framework/service; no Astra/Pro. NEEDS_REVIEW is kept. Do not create a follow-on governance task. Noncritical findings become BACKLOG.

completion:
One task only. Perform retention classification, authorized cleanup, governance simplification, minimal regressions and exactly one independent review. Critical correctness defects may be repaired inside this same task; noncritical hardening/capability findings do not spawn tasks. Finish with required CI/terminal ACK and research eligibility only. Re-read canonical authority at terminal before stating current Job/baseline/next research.

recovery:
Use original TW_9 and the original desktop checkout. Verify exact main/dispatch/input/checkout before mutation. If a genuine reserved user decision or ambiguous unique-evidence deletion is encountered, fail closed for that row and continue other independent authorized rows; do not broaden scope.
