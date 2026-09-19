status: COMPLETE
task_id: GOV76B-ARCHITECTURE-REVIEW-STATE-RESET-FIX-20260919
task_class: architecture_review
skill_route_override: bug
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: bcd6a6b6aaf033c4f832ceea254d57cb36c58432
dispatch_parent_commit: 1e0161ba4316aaf065c21609d47ea9a46597c56a
mainline_job: JOB2
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOV76B
additional_skills: SKILLS/backup/SKILL.md,SKILLS/rule_audit/SKILL.md,SKILLS/workspace-hygiene/SKILL.md

objective:
Repair the architecture-review terminal state-reset defect exposed after GOV76A. This is a narrow workflow bugfix. After a completed architecture_review task, CENTRAL/ARCHITECTURE_REVIEW_STATE.json must be durably reset/bound so the next ordinary task is not falsely blocked by unreviewed_baseline.

confirmed_root_cause:
In tools/finalize_dispatch.ps1, the remote CENTRAL/CODEX_JOB_STATE.md is currently captured as a single [string] before Get-DispatchValue performs line-anchored metadata parsing. As a result, skill_route_class is not reliably found, $recordedRouteClass is empty, and the entire router terminal-transition block is silently skipped. GOV76A therefore completed while CENTRAL/ARCHITECTURE_REVIEW_STATE.json remained at its initial null/unreviewed baseline.

why_task_class_architecture_review:
The current GOV76R preflight hard gate permits only task_class=architecture_review while unreviewed_baseline is present. This repair therefore uses task_class=architecture_review solely to pass the existing bootstrap gate, with skill_route_override=bug so the actual HOW is diagnosing-bugs -> tdd -> implement -> code-review. This is a one-time bootstrap repair, not a redefinition of architecture_review semantics.

required_fix:
1. Fix finalizer metadata parsing at the source:
   - preserve remote CODEX_JOB_STATE.md as line-oriented input, or use a robust metadata parser;
   - do not depend on accidental PowerShell scalar/array coercion;
   - routed terminal transition must not be silently skipped when routing metadata is expected.
2. Fail closed when a routed RUNNING task lacks required route metadata instead of silently omitting architecture state transition.
3. Preserve normal terminal ordering and exact-SHA governance requirements.
4. Ensure architecture_review COMPLETE atomically/deterministically produces:
   - last_architecture_review_at = completion timestamp;
   - qualifying_dispatch_count_since_review = 0;
   - counted_task_ids_since_review = [];
   - last_reviewed_roadmap_phase = current mainline_job;
   - last_architecture_review_task_id = exact task_id;
   - last_architecture_review_main_sha = final exact main SHA used for terminal acknowledgement.
5. Ensure this task's own successful terminalization repairs the currently stale unreviewed baseline, so no manual main edit is needed.
6. Preserve idempotence: re-running terminal transition for the same completed review must not double-count or corrupt state.
7. Do not change the GOV76R cadence semantics here beyond what is necessary for correct reset; GOV77R remains the separate task that will convert hard blocking to deferred DUE.

tests:
Add focused regression tests that reproduce the GOV76A failure and prove:
- multiline remote RUNNING state parses skill_route_class correctly;
- old scalar-cast behavior would miss the field (fixture/reproduction);
- architecture_review COMPLETE invokes terminal transition;
- state baseline resets completely;
- review main SHA binds to the terminal main SHA;
- next ordinary code_workflow resolve/preflight no longer reports unreviewed_baseline immediately after successful review;
- missing expected route metadata fails closed;
- duplicate/replayed terminal transition is idempotent;
- existing terminal workflow, executor lifecycle, skill-router, dispatch content/write-scope regressions remain green.

required_result_sections:
Because current architecture_review terminal policy requires them, the result must contain headings:
- Architecture findings
- Next-job plan

Architecture findings should state this was a lifecycle implementation defect, not a new architecture redesign.
Next-job plan should state: after successful repair/reset, resume GOV77R-WORKFLOW-JOB-CONTRACT-AND-DEFERRED-REVIEW-20260919 from the new main HEAD; do not ask for a new design decision.

guardrails:
- No model/data/research/source/G-gate changes.
- No 2026 outcome access.
- No automatic selection of G A/B/C.
- No redesign of Skill Router beyond this bugfix.
- No new agent/subagent/worker.
- main remains canonical truth; gpt-dispatch remains control plane.
- Do not manually edit architecture state to fake success; terminal lifecycle must prove it can update the state correctly.

output:
RESULTS/GOV76B_ARCHITECTURE_REVIEW_STATE_RESET_FIX_20260919.md

verification:
- focused regression tests;
- full relevant lifecycle/router/terminal regression;
- repository ownership audit;
- rule audit;
- git diff --check;
- workspace hygiene;
- exact final main SHA governance.yml SUCCESS before terminal ACK;
- post-terminal evidence must show architecture review state no longer has unreviewed baseline.

completion:
GOV76B_ARCHITECTURE_REVIEW_STATE_RESET_FIX_COMPLETE
GOV76B_ARCHITECTURE_REVIEW_STATE_RESET_FIX_BLOCKED
GOV76B_ARCHITECTURE_REVIEW_STATE_RESET_FIX_FAILED

interruption_rule:
Continue through diagnosis, RED test, fix, GREEN regression, code-review, audit, commit/push, state reset/bind, exact-SHA CI and terminal ACK. Do not stop for internal checkpoints. Only genuine external dependency/result, unavoidable session ending, recoverable blocker, or final exact-SHA CI may interrupt.
