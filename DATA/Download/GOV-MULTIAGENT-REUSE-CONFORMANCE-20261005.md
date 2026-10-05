status: USER_AUTHORIZED_REOPEN
task_id: GOV-MULTIAGENT-REUSE-CONFORMANCE-20261005
authority_mode: GOVERNANCE_REOPEN
reopen_from_job: JOB4
reopen_job: JOB4
mainline_job: JOB4
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

# Multi-Agent Reuse-First regression repair

User authority: restore Multi-Agent behavior according to the existing rules, reusing old rules/implementation wherever available, especially JOB53 Reuse-First Agent Policy; determine why recent governance did not detect the explicit policy/implementation conflict and check for other conflicts of the same class.

This is a regression repair of existing governance, not a new orchestration framework.

Canonical inherited rule owner: CENTRAL/WORKSPACE_POLICY.md, section Agent Reuse And Parallel Dispatch.
Historical contract evidence: JOB53 commit ffe9edab61103c127d09d0068aed0657330ed984.

Preserve:
- coordinator owns decomposition, integration, conflict detection and reuse-vs-new decisions;
- same-lineage/domain trustworthy available handle is resumed before replacement;
- continuations are delta-only;
- replacement uses the smallest compact baton when prior handle is unavailable/failed/untrustworthy or intentionally reset;
- stage/fold/Candidate/small-substep changes do not justify a new agent;
- shared-state work stays sequential with one owner;
- genuinely independent non-overlapping work may run in one parallel wave;
- agent count is not the target; reuse/repeated-context reduction is the goal;
- workers do not broaden scope or spawn cascades;
- no persistent global registry/watcher/daemon.

The current user command authorizes child-agent creation only under these existing permitted reuse-first conditions, not unrestricted spawning.

Confirmed regression: tools/execution_planner.py::_route_unit unconditionally sets continuing_owner_handle=binding['executor_thread_id'] and therefore bypasses existing work_unit_router reuse/new-agent/parallel semantics.

Also close the audit blind spot: older rule audits proved rule/owner consistency, while Planner migration tests proved Planner-local mechanics, but no executable cross-layer contract test proved that the new Planner preserved pre-existing JOB53 behavior.

Required outcome:
1. Restore Planner compliance with JOB53 using existing router/child/runtime seams.
2. Parent executor is not the universal route; it remains the canonical integration/mutation writer where required.
3. Planner consumes/derives available handle facts and chooses same-lineage/domain reuse first.
4. Replacement requires permitted reason plus exact compact baton.
5. Use dependency/shared-state/scope facts to derive lawful parallel waves; conflicting work is serial.
6. Child agents perform lawful read/analyze/compute/review work; canonical repository mutation remains single-writer.
7. Actual child model/effort/parent provenance is receipted and must match AI routing.
8. Anti-explosion regression proves large same-domain stage/Candidate/substep sets do not create one agent per unit.
9. Child agents cannot recursively dispatch siblings/cascades.
10. Reuse existing child_contract, validate_child_result, routing_manifest/runtime receipt and related seams where possible.
11. Extend an existing governance/routing audit; do not add a parallel checker framework.

Cross-layer audit is deliberately narrow. Inspect and classify only these governance-quality classes as PASS / DIRECT_REGRESSION_REPAIR / BACKLOG_ONLY:
1. OWNERSHIP / RESPONSIBILITY AMBIGUITY — multiple or unclear owners, responsibility overlap, or policy saying one owner while implementation behaves as another.
2. GOVERNANCE CONFLICT — two active rules/semantics require incompatible behavior, including a policy-to-implementation contradiction such as JOB53 versus Planner.
3. GOVERNANCE DUPLICATION — duplicate rules, checks, decision owners, lifecycle owners, or multiple mechanisms enforcing the same logical requirement without a justified distinct role.
4. LAYERING / PARALLEL GOVERNANCE — a second/parallel Planner, checker, registry, controller, stage, or workflow layer that repeats an existing canonical owner/mechanism and adds friction without a distinct necessary responsibility.

Do not turn this into a generic functional audit of G3/G9/G10/CI/Jev/runtime. Those areas are inspected only when evidence places them in one of the four classes above. The Multi-Agent regression itself remains a direct required repair and its policy-to-implementation conformance test is mandatory.

For every finding, identify the canonical owner, conflicting/duplicate implementation or rule, exact evidence, disposition, and whether repair can simplify by removing/merging/rerouting rather than adding another layer.

Repair only confirmed direct regressions inside this task. No Job4.5 research, model/data/scientific changes, Freeze, production, Job5/6, 2026, history rewrite or destructive cleanup.


Additional bounded conformance scope:
- agent reuse and parallel-dispatch behavior;
- routing recommendation versus actual runtime activation;
- same-lock deterministic repair continuity;
- optional adviser fallback behavior;
- Unit/Milestone/Terminal validation boundaries;
- stage/check ownership duplication;
- checkpoint trigger semantics versus actual invocation scope;
- canonical writer versus delegated-worker responsibility boundary.

These are targeted checks of recent governance changes, not a general full-repository functional audit.
