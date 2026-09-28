status: COMPLETE
task_id: JOB4-BASELINE-AUTONOMY-EVIDENCE-CORRECTION-20260929
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 5d76266016657438d1bd6a3237c528093478a99b
dispatch_parent_commit: f6c17f700af57f8176c15749cd6908d27fce0f99
mainline_job: JOB4
reopen_job: JOB4
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB4AUTOBL
ingress: DATA/Download/JOB4-BASELINE-AUTONOMY-EVIDENCE-CORRECTION-20260929.md
use_skills: SKILLS/backup/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/rule_audit/SKILL.md

authority:
User's 2026-09-29 explicit autonomy-envelope correction authorizes same-Job research baseline adoption after deterministic guards and terminal Jev, and authorizes a subsequent separate Job4.5 transition. This dispatch is Job4-only; it cannot enter Job4.5.

delta:
Correct the terminal registry/evidence SHA inconsistency with an auditable erratum preserving the independent review's original bytes. Reconcile exact source and current registry content, terminal manifest, and non-regression. Recheck lawful candidate guards and the terminal Jev candidate ranking. If the latest lawful candidate satisfies the authorized research-only conditions, adopt it as the next Job4 research baseline and pre-execution finalist, preserving V3 and Select075 as prior evidence. Do not rerun closed mechanism research.

boundaries:
No Freeze, production, Job4.5 execution, Job5/6, 2026 outcomes, source or hard-guard change, parameter search, deletion of unique evidence, or rewrite of prior independent reviewer testimony. Keep PIT_PROXY_RESEARCH_ONLY and execution/cost/OOS limitations explicit.

completion:
Publish a bounded Job4 terminal correction/adoption record, aligned registry/manifest/status/contract/authorization, deterministic audits and exact-SHA governance CI, then terminal ACK. The separately authorized Job4.5 transition requires its own subsequent governance transaction.
