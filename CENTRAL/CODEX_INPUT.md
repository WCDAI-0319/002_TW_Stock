status: COMPLETE
task_id: JOB53-GOV-AGENT-REUSE-FIRST-20260913
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 02e5c7f71441c52de79fd9873e2f969844caccb5
dispatch_parent_commit: 9cce339d33c09706e0527c7aa4acee0da39d768d
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB53

use_skills: SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- AGENTS.md
- CENTRAL/WORKSPACE_POLICY.md
- RESULTS/GOV_EXECUTOR_TOKEN_EFFICIENCY_20260912.md
- RESULTS/GOV_ARCHITECTURE_REFACTOR_20260912.md
- CENTRAL/CURRENT_STATUS.md

target:
Add a concise Reuse-First Agent Policy to the existing orchestration governance so subagents are reused rationally when possible, parallel agents are created only for genuinely independent work, and repeated context initialization is minimized without suppressing useful delegation or independent review.

delta:
- Treat CENTRAL/WORKSPACE_POLICY.md as the sole detailed owner of this policy. Add a focused Agent Reuse and Parallel Dispatch section; do not duplicate the full rule elsewhere.
- Add only a concise pointer in AGENTS.md directing agent delegation/reuse to that WORKSPACE_POLICY section.
- Define reuse operationally: when the runtime supports resuming an existing child agent/thread and the new work is the same task lineage plus the same problem domain, resume that existing agent/thread before spawning a replacement.
- Continuation instructions to a reused agent should be delta-only: goal, method, new constraints/delta, and exact artifact/state pointers. Do not resend the full project/task history unless the prior context is demonstrably insufficient.
- If an existing agent cannot be resumed because the runtime does not support it, the agent failed, its context is no longer trustworthy, or an intentional context reset is required, create a replacement using a compact baton/state artifact rather than broad history replay.
- New agents are justified for genuinely independent problem domains, independent review/validation, intentional context reset, or failed/unavailable prior agent. Do not spawn a new agent merely because a stage, fold, candidate, or small substep changed within the same domain.
- When two or more new independent agents are needed and can run without shared-state/sequential dependency, dispatch them in one parallel wave rather than serially creating equivalent-context agents.
- Agent count is not a primary optimization target. Optimize repeated-context ratio: reuse useful existing agents, keep each agent scope focused, and give each new agent only the minimum self-contained context needed for its domain.
- Do not require a heavyweight persistent global agent registry. If agent/thread handles or reusable lineage state must be recorded for a long task, use the smallest task-local compact baton/manifest needed for recovery and remove/supersede it under existing temporary-artifact rules.
- Preserve the existing principle that parallel agents are appropriate only for independent non-overlapping scopes; related/shared-state work should stay with one owner or execute sequentially.
- Preserve coordinator authority: coordinator owns decomposition, shared definitions, integration, conflict detection, and deciding reuse-vs-new-agent; workers do not independently broaden scope or spawn cascades without task need.
- Include explicit token-efficiency intent: reuse-first reduces repeated initialization/context transfer but must never trade away PIT/safety/verification/independent-review requirements.
- Before governance mutation, create the scoped backup required by Backup Skill. Run focused rule audit and workspace hygiene after the change.
- Update CURRENT_STATUS only at terminal with a concise governance note and a correct JOB53 Next Gate; no research/model state changes.

boundaries:
- Governance/orchestration policy only.
- Do not modify research models, data, TW-G, Monster50, Rapid20, 2026, Job2, allocation, sizing, NAV, performance, or release artifacts.
- Do not create a mandatory always-on registry, watcher, daemon, or background service.
- Do not claim runtime thread-resume capability when unavailable; policy must branch cleanly between RESUME and compact-baton REPLACEMENT.
- Do not duplicate the detailed policy across AGENTS.md, README, HANDOFF, or other authority files.

acceptance:
- WORKSPACE_POLICY contains one clear authoritative Reuse-First Agent Policy covering resume, replacement, parallel-wave dispatch, minimum context, independent-review exception, coordinator ownership, and compact baton fallback.
- AGENTS.md contains only a concise pointer to that policy, with no duplicate detailed rule text.
- The policy explicitly says stage/fold/candidate/substep changes alone do not justify spawning a new agent in the same domain.
- The policy explicitly says multiple independent new agents should be dispatched in one parallel wave when possible.
- The policy explicitly optimizes repeated-context ratio rather than minimizing raw agent count.
- No mandatory global agent registry or watcher is introduced.
- Scoped backup exists; focused rule audit reports Total Unresolved = 0 and workspace hygiene is OK, or precise blockers are reported.
- CURRENT_STATUS/Next Gate synchronize to JOB53 before terminal ACK.
- Push terminal checkpoint to main and publish matching gpt-dispatch terminal ACK.

completion: JOB53_GOV_AGENT_REUSE_FIRST_COMPLETE | JOB53_GOV_AGENT_REUSE_FIRST_BLOCKED | JOB53_GOV_AGENT_REUSE_FIRST_FAILED
