status: COMPLETE
task_id: GOV76R-SKILL-ROUTER-ARCHITECTURE-REVIEW-AUTOMATION-20260919
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 4ec196b24b6332de53c5efacca2c5b1857d13a3e
dispatch_parent_commit: 215ab70933e3c8d35245fee1a46e4da416a22bad
mainline_job: JOB2
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOV76R

objective:
Add deterministic skill routing and architecture-review automation to the existing dispatch/executor governance without changing TW_Stock model/data/research semantics. Use the newly installed global Matt Pocock skills as reusable HOW modules while preserving TW_Stock project skills and governance as higher-priority domain authority.

design_principle:
- Skill owns HOW.
- Dispatch owns WHAT, scope, exact authority pointers, and completion.
- TW_Stock project-local skills/domain rules override generic global skills on conflict.
- Do not bloat CODEX_INPUT by restating generic skill procedures already owned by a skill.

part_a_skill_router:
Implement a deterministic routing policy used by job preparation/execution.

Minimum routing:
1. bug/test failure/unexpected behavior:
   diagnosing-bugs -> tdd -> implement -> code-review
2. ordinary executable-code/workflow behavior change:
   implement -> tdd -> code-review
3. architecture/spec decision with unresolved choices or ambiguity:
   grill-with-docs (or grill-me where docs are irrelevant) -> to-spec -> explicit user decision gate before implementation
4. large feature with multiple independently deliverable vertical slices:
   grill-with-docs -> to-spec -> to-tickets -> implement -> tdd -> code-review
5. research/model/data investigation:
   preserve existing TW_Stock research/data skills as primary; generic research skill may assist only when non-conflicting
6. pure documentation/non-behavioral metadata changes:
   do not force TDD; use only relevant project governance/review skills
7. architecture review task:
   improve-codebase-architecture, read-only review mode; no automatic refactor

router_requirements:
- Route by explicit task characteristics, not fuzzy free-form preference.
- Allow a dispatch to override/add skills explicitly.
- Never silently remove required project-local skills.
- Record resolved skill chain in task/preflight evidence.
- Fail closed on missing required skill; do not silently substitute a similarly named skill.
- Avoid duplicate invocation when project-local and global names overlap.
- Prefer project-local exact skill path over global skill with same responsibility.
- Existing backup/rule-audit/workspace-hygiene/release/data/research governance remains intact where applicable.

part_b_architecture_review_automation:
Create deterministic trigger state and checks for improve-codebase-architecture.

Trigger if ANY is true:
A. >= 7 calendar days since last completed architecture review;
B. >= 50 qualifying dispatches since last completed architecture review;
C. ROADMAP is about to transition to a different phase/stage than last reviewed phase.

qualifying_dispatch_definition:
- Count one when a NEW unique task_id first successfully transitions READY -> RUNNING.
- Do not count Continue/resume, terminal status sync, ACK, retry of same locked task_id, or CI-only terminal follow-up.
- Governance jobs count if they are new task_ids and actually enter RUNNING.

phase_transition_rule:
- A phase transition must trigger architecture review BEFORE the first implementation/research job of the new phase is allowed to enter RUNNING.
- The review itself is allowed to run to satisfy this gate.
- Do not infer a phase change from prose if ROADMAP does not expose a stable phase/stage identity; establish the minimal canonical phase identifier needed.

review_state:
Persist deterministic canonical state containing at minimum:
- last_architecture_review_at
- qualifying_dispatch_count_since_review
- last_reviewed_roadmap_phase
- last_architecture_review_task_id
- last_architecture_review_main_sha

reset/coalescing:
- On successful architecture review completion, reset the 7-day and 50-dispatch baselines together and record current ROADMAP phase.
- If multiple triggers are true simultaneously, create/require only ONE architecture review.
- Do not recursively count the architecture-review task toward the just-reset 50-dispatch baseline.

architecture_review_behavior:
- Use globally installed improve-codebase-architecture skill.
- Review only; do NOT autonomously refactor.
- Produce architecture findings grouped by severity/impact, shallow-module/authority-overlap/navigation/context-cost risks, and recommended next jobs.
- Any recommended refactor becomes a separate future dispatch subject to normal user/dispatch authorization.
- Architecture review may inspect repo architecture broadly as required by the skill, but must respect sealed 2026 outcomes and existing data/model boundaries.

part_c_job_planning_integration:
After an architecture review, generate a bounded next-job plan:
- no automatic execution of suggested refactors;
- identify which findings are blockers vs optional debt;
- map accepted/blocking findings into candidate future JOB/GOV tasks;
- preserve ROADMAP ownership and user decision gates;
- if no material issue is found, record PASS and continue the previously planned roadmap work.

automation_scope:
Integrate these checks into the existing do-job/preflight/dispatch lifecycle at the smallest correct control point so users do not need to manually invoke the router or architecture-review trigger.

do_not_change:
- main canonical truth model.
- gpt-dispatch control-plane ownership.
- READY -> RUNNING -> terminal lifecycle semantics.
- exact-SHA governance success requirement.
- terminal evidence workflow fixed by GOV74R.
- model formulas, G gates, data trust outcomes, Job2 research truth.
- 2026 sealed outcomes.

tests:
Add focused tests for:
- each router class and explicit override;
- missing-skill fail-closed behavior;
- local-over-global precedence;
- unique READY->RUNNING counting;
- Continue/retry/ACK non-counting;
- 49 -> 50 dispatch trigger;
- 6-day vs 7-day time trigger with deterministic fixture time;
- ROADMAP phase transition blocking next-phase work until review;
- simultaneous triggers coalescing to one review;
- baseline reset after successful review;
- architecture review not self-counting after reset;
- no automatic refactor/change from architecture review;
- existing executor lifecycle and terminal workflow regressions.

implementation_constraints:
- Incremental read only before editing: README -> CURRENT_STATUS -> relevant dispatch/preflight/lifecycle/ROADMAP authorities -> exact pointers. No full repo rescan just to understand the workflow.
- Use installed diagnosing-bugs/tdd/implement/code-review skills where applicable to this tooling change, plus project backup/rule-audit/workspace-hygiene skills.
- No new agent/subagent/worker required for this job.
- Keep the implementation modular but avoid shallow wrapper modules; prefer deep interfaces and one clear owner per policy/state.

outputs:
- canonical routing policy/state/automation files in the appropriate existing governance ownership locations;
- focused tests;
- RESULTS/GOV76R_SKILL_ROUTER_ARCHITECTURE_REVIEW_AUTOMATION_20260919.md
- update README/CURRENT_STATUS/ROADMAP pointers only where ownership requires it.

verification:
- focused routing/trigger tests;
- executor lifecycle regression;
- terminal workflow regression;
- repository ownership audit;
- rule audit;
- model-version/cutover audit proving no model change;
- git diff --check;
- workspace hygiene;
- exact final main SHA governance.yml SUCCESS before terminal ACK.

completion:
GOV76R_SKILL_ROUTER_ARCHITECTURE_REVIEW_AUTOMATION_COMPLETE
GOV76R_SKILL_ROUTER_ARCHITECTURE_REVIEW_AUTOMATION_BLOCKED
GOV76R_SKILL_ROUTER_ARCHITECTURE_REVIEW_AUTOMATION_FAILED

interruption_rule:
Continue through design verification, implementation, tests, audit, commit/push, exact-SHA CI and terminal ACK. Do not stop merely for checkpoint/context conservation. Only genuine external dependency, unavoidable session ending, recoverable blocker, or final exact-SHA CI may interrupt.
