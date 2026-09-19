status: COMPLETE
task_id: GOV77R-WORKFLOW-JOB-CONTRACT-AND-DEFERRED-REVIEW-20260919
task_class: code_workflow
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 71aa229819fce7031c91db56325889bc37313fed
dispatch_parent_commit: 1ce1b5180f4583aa450a9595fd4f4443cc632323
mainline_job: JOB2
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOV77R
additional_skills: SKILLS/backup/SKILL.md,SKILLS/rule_audit/SKILL.md,SKILLS/workspace-hygiene/SKILL.md

objective:
Implement the already approved workflow correction from RESULTS/GOV76A_WORKFLOW_ARCHITECTURE_BASELINE_REVIEW_20260919.md. Preserve the GOV76R Skill Router where sound, add a Job-level Contract / Decision Envelope, convert architecture-review cadence from a hard launch blocker to a deferred DUE signal, narrow PENDING to truly out-of-envelope decisions, preserve fine-grained task traceability without micro human gates, and support post-Job drill-down without implicit reopen.

authority:
- CENTRAL/ROADMAP.md: six Roadmap Jobs and cross-Job user gates.
- CENTRAL/WORKSPACE_POLICY.md: lifecycle semantics.
- CENTRAL/SKILL_ROUTING_POLICY.json: HOW routing.
- CENTRAL/ARCHITECTURE_REVIEW_STATE.json: review cadence state.
- RESULTS/GOV76A_WORKFLOW_ARCHITECTURE_BASELINE_REVIEW_20260919.md: approved correction design.
- RESULTS/GOV76B_ARCHITECTURE_REVIEW_STATE_RESET_FIX_20260919.md: terminal lifecycle repair prerequisite now complete.
- Existing MODEL/DATA/research authorities remain unchanged.

required_changes:
1. Define Roadmap Job != execution task != user gate. Task boundaries do not imply user gates.
2. Add one concise pointer-based active Job Contract / Decision Envelope owner in CENTRAL with Job objective, success criteria, authority pointers, frozen boundaries, allowed autonomous decisions, prohibited work, pre-approved decision principles, reserved-user decisions, hard-interrupt criteria, major blocks/soft-check boundaries, closure criteria, and provenance.
3. Internal tasks inherit the active Job Contract by exact reference and describe only their bounded delta.
4. Define material Job-launch planning as:
   wayfinder -> grill-with-docs -> to-questionnaire -> user answers -> to-spec -> freeze Job Contract/Decision Envelope -> READY/RUNNING.
   This project intentionally batches foreseeable decisions and does not adopt Matt's one-ticket-per-session cadence.
5. Do not retroactively force a new launch questionnaire for current Job2. Build the minimum Job2 Contract from already approved ROADMAP/current authorities/JOB2A3/user decisions; leave only genuinely unresolved items as reserved-user decisions.
6. Narrow PENDING: valid only for an exact decision outside the active envelope or an explicit reserved-user decision. In-envelope bugs, test failures, implementation choices, authorized source substitutions, candidate elimination, refactors, review findings, and repairable research failures must be handled autonomously.
7. Soft checkpoint = existing code-review where applicable + thin Job drift check:
   objective, envelope, frozen authority, PIT/source/holdout, cumulative scope, next-block prerequisites, structural architecture risk.
   Outcomes: PASS -> continue; REPAIRABLE_WITHIN_ENVELOPE -> repair/recheck/continue; OUTSIDE_ENVELOPE -> precise PENDING.
8. Convert architecture cadence triggers (7 days / 50 qualifying tasks / Roadmap transition signal) to durable/coalesced ARCH_REVIEW_DUE. Cadence alone must not block an authorized internal task or interrupt ACTIVE execution. Surface DUE at a natural task/Job boundary. Successful review resets baselines; review task is not self-counted.
9. ROADMAP cross-Job transition remains the only normal transition user gate; architecture DUE must not create a second independent gate.
10. Define completed-Job drill-down mode: bounded evidence/provenance investigation may add diagnostics/comparison without silently changing frozen conclusion/current authority or advancing ROADMAP. If findings would change a frozen conclusion, end with explicit REVISION/REOPEN candidate for user authorization.
11. Preserve micro-task IDs, locks, commits, Results, and terminal evidence for traceability, but reduce token/context cost by using concise delta dispatches that point to the active Job Contract and exact authorities instead of restating generic HOW/full Job context.
12. Keep generic skills HOW-only; project-local skills/domain rules retain precedence.

tests:
Cover at minimum:
- cadence marks DUE but does not block normal internal task launch;
- ACTIVE task is not interrupted by DUE;
- simultaneous DUE reasons coalesce;
- successful review clears DUE/resets baselines;
- task inherits exact active Job Contract;
- in-envelope decision continues without PENDING;
- out-of-envelope/reserved-user decision yields precise PENDING;
- repairable bug/test failure does not PENDING;
- one internal task may follow another without user round-trip;
- drill-down cannot silently mutate frozen Job conclusion/current authority;
- drill-down needing conclusion change yields revision/reopen candidate;
- concise delta-dispatch validation;
- existing router/lifecycle/terminal/write-scope regressions remain green.

guardrails:
- Governance/workflow only.
- No G A/B/C selection.
- No model/data/source/research truth changes.
- No 2026 outcome access.
- Preserve exact-SHA governance and GOV74R/GOV76B terminal safety.
- No new agent/subagent/worker.

output:
RESULTS/GOV77R_WORKFLOW_JOB_CONTRACT_AND_DEFERRED_REVIEW_20260919.md

verification:
focused tests; lifecycle/router/terminal regressions; ownership audit; rule audit; model-version/cutover audit; git diff --check; workspace hygiene; exact final main SHA governance.yml SUCCESS before terminal ACK.

completion:
GOV77R_WORKFLOW_JOB_CONTRACT_AND_DEFERRED_REVIEW_COMPLETE
GOV77R_WORKFLOW_JOB_CONTRACT_AND_DEFERRED_REVIEW_BLOCKED
GOV77R_WORKFLOW_JOB_CONTRACT_AND_DEFERRED_REVIEW_FAILED

interruption_rule:
Continue through implementation, tests, code-review, audit, commit/push, exact-SHA CI and terminal ACK. Do not voluntarily stop at internal phases, soft checkpoints, task boundaries, or context limits. Only a genuine out-of-envelope user decision, unavailable external dependency/result, unavoidable session ending, recoverable blocker, or final exact-SHA CI may interrupt.
