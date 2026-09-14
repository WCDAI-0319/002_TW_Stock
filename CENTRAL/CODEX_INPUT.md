status: COMPLETE
task_id: GOV62R-README-RECOVERY-CONSOLIDATION-20260914
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: fc3e6e04e0c938e4f8fe611626cbf2dfa1e8595e
dispatch_parent_commit: a82d0447f2cf50fe46ead2d2c09af590ae9c775c
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOV62R

use_skills: SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- README.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md
- AGENTS.md
- HANDOFF.md
- SKILLS/backup/SKILL.md

 target:
Implement the user-approved option B first step only: make README.md the single stable recovery entry and deprecate HANDOFF.md as a normal recovery layer, without deleting HANDOFF.md in this task. Preserve current mainline state and the JOB61R blocker unchanged.

readme_delta:
- README.md must clearly own the stable recovery entry/start-here role.
- Normal recovery remains minimal: README -> CURRENT_STATUS -> active gpt-dispatch control pair when active -> only exact authority/evidence needed for the current gate.
- Explicitly state that RESULTS is cold evidence/history: do not read result files by default; follow a result pointer only when the active gate requires the underlying evidence.
- Explicitly state that CURRENT_STATUS owns concise current conclusions/blockers and should point to evidence rather than require historical result rereads.
- Mark HANDOFF.md as DEPRECATED_RECOVERY_AID / pending audited removal. It must not appear as a required or normal recovery read.
- Do not copy HANDOFF's stale TW-G/Monster50 state into README.
- README may retain a short note that HANDOFF exists temporarily for legacy compatibility until a later targeted dependency audit/removal task.

scope_and_safety:
- Before mutation, follow the backup skill for README.md and any other governance file actually changed.
- Do not delete or rewrite HANDOFF.md in this task.
- Do not change ROADMAP, module/model contracts, Job1/Job4 ownership, executor-yield rules, CURRENT_STATUS slimming policy, dispatch skill policy, or any other governance issue; those are the user's explicitly deferred next step.
- Do not change mainline research/model/data/code, JOB61R evidence, G/F1, Monster50 logic, Rapid20, Job2+, or 2026 holdout.
- If terminal status synchronization requires a CURRENT_STATUS edit, make it governance-only and preserve the exact JOB61R mainline blocker/next action unchanged.
- Perform a targeted stale-pointer/authority-conflict check after the README edit; no full repo rescan.

acceptance:
- README alone is sufficient to tell a fresh executor where to start and what not to read by default.
- RESULTS is explicitly cold/on-demand evidence, not part of normal recovery reading.
- HANDOFF is explicitly deprecated and non-required, but remains physically present for now.
- No mainline state, blocker, model, data, or execution semantics change.
- Backup, targeted rule audit, workspace hygiene, and terminal current-status synchronization pass or exact blockers are reported.
- Terminal recommendation is exactly GOV_README_RECOVERY_CONSOLIDATION_COMPLETE or GOV_README_RECOVERY_CONSOLIDATION_BLOCKED.

completion: GOV62R_README_RECOVERY_CONSOLIDATION_COMPLETE | GOV62R_README_RECOVERY_CONSOLIDATION_BLOCKED | GOV62R_README_RECOVERY_CONSOLIDATION_FAILED
