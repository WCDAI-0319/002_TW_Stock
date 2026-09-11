# GOV-WORKFLOW-SIMPLIFICATION-V2

Task: `GOV-WORKFLOW-SIMPLIFICATION-V2-20260911-35`
Base main: `202ec71cef314dc074870ebc96ffe6bfe0dd2355`
Feasibility: `TEMPORARY/GOV_WORKFLOW_SIMPLIFICATION_V2_FEASIBILITY_20260911.md` = FEASIBLE.

## Goal
Do one governance/tooling simplification pass. Prefer deletion/merging over new guards. Remove duplicated responsibility, stale workflow, unnecessary rereads, and branch-coupling while preserving safety and all research/model/data truth.

## Required changes
1. Remove main<->gpt-dispatch ancestry/merge/rebase/sync requirements. Preflight must only require `dispatch_base_commit == current main HEAD`; feasibility must bind to the same main SHA. gpt-dispatch history must be independent of main.
2. Redesign `gpt_dispatch_write_scope.ps1` so it validates only the gpt-dispatch transaction delta, not main..dispatch ancestry.
3. Remove watcher architecture completely: `tools/watch_codex_input.ps1`, `start_watcher_sync.bat`, watcher-only tests/docs/heartbeat/polling semantics. `do job` is the sole normal executor entry. Do not rename runtime temp paths just for cosmetics.
4. Make gpt-dispatch the sole control-plane owner. Retire/remove main `CENTRAL/CODEX_INPUT.md` and `CENTRAL/CODEX_JOB_STATE.md`; update ownership audit/docs accordingly.
5. Make `gpt-dispatch/DATA/Download/**` the sole GPT->Codex ingress and `gpt-dispatch/TEMPORARY/**` the sole temporary lane. Main must not own an active Download/TEMPORARY lane. Preserve unique evidence before retiring main TEMPORARY artifacts.
6. Migrate TEMPORARY manifest semantics on gpt-dispatch to include at least `task_id`, `main_base_commit`, `status`, and `source_or_basis` while preserving useful lineage.
7. Codex execution semantics: after `do job`, continue through all authorized repair/implementation/test work until `COMPLETE` or genuine irreducible `BLOCKED`. IN_PROGRESS, runner-running, fixable tests, missing adapters, or ordinary remaining implementation are not terminal states. Do not create micro-jobs to continue the same authorized work.
8. Make BLOCKED semantics enforceable in existing ACK flow: a BLOCKED ACK must require and validate a concrete blocker evidence/package tied to the task and main checkpoint; do not accept a status string alone. Keep this minimal—do not add another parallel guard system.
9. Minimize normal recovery reads to `README -> HANDOFF -> CURRENT_STATUS -> HANDOFF-referenced evidence`. SPEC/ROADMAP/WORKSPACE_POLICY/OPEN_PROBLEMS/HISTORY are read only when the active task actually requires their authority.
10. De-duplicate audit ownership: Backup owns snapshot+manifest+rollback only; Rule Audit owns governance/workflow/authority conflicts; Workspace Hygiene owns workspace/checkpoint hygiene only; repository_ownership_audit remains a deterministic subcheck, not a third audit owner.
11. Reduce Temporary Sweep hard triggers to canonical promotion, formal phase/job closure, and cleanup execution. Ordinary progress/recoverable blocker checkpoints do not require a sweep unless explicitly needed.
12. Dispatch uses minimum applicable skills only; do not load unrelated SOPs.
13. Preserve Performance and Profit Sum as separate skills and make the boundary explicit: `Performance = trade-level, non-stacked`; `Profit Sum = stacked-trade aggregate`. Do not merge them.
14. Repair all semantic conflicts discovered by the audit: one control-plane owner, one transient owner, one TEMPORARY owner, BLOCKED rule/tool agreement, one primary owner per audit responsibility.
15. Update README.md, AGENTS.md, CENTRAL/WORKSPACE_POLICY.md, tools/README.md, affected tools/tests/ownership allowlists and skill text consistently. Remove stale watcher/control/transient references.

## Execution requirements
- Before main mutation, use `SKILLS/backup/SKILL.md` for the governance/architecture change.
- Use `SKILLS/rule_audit/SKILL.md` after changes; `Total Unresolved = 0` is mandatory.
- Run focused dispatch/governance tests, full repo tests, `git diff --check`, and ownership audit.
- Verify no active READY/control pair remains on main and no stale watcher architecture remains.
- Do not add replacement complexity merely to preserve removed mechanisms.

## Hard boundaries
Do not modify TW-G formulas/contracts/data semantics or the Job34 checkpoint truth (29 materialized / 40 pending). Do not touch Monster50/Rapid20 research truth, 2026, Job2, allocation, sizing, NAV, optimization, or strategy performance results. This is governance/tooling only.

## Completion
Return `GOV_WORKFLOW_SIMPLIFICATION_V2_COMPLETE` only when all required simplifications are implemented, tests pass, Rule Audit has `Total Unresolved = 0`, and the repo has no known workflow/ownership conflict from this package.
Return `GOV_WORKFLOW_SIMPLIFICATION_V2_BLOCKED` only for a genuine irreducible blocker, with one concrete blocker package and no automatic micro-job.
