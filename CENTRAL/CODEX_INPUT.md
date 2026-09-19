status: READY
task_id: GOV77R-WORKFLOW-JOB-CONTRACT-AND-DEFERRED-REVIEW-20260919
task_class: code_workflow
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: bcd6a6b6aaf033c4f832ceea254d57cb36c58432
dispatch_parent_commit: 35c947a8983547599ccc58ed6fb7621a561e6d57
mainline_job: JOB2
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOV77R

objective:
Correct the current workflow so the six ROADMAP Jobs remain the mainline human-decision units while fine-grained execution tasks remain traceable internal units. Preserve the GOV76R Skill Router where sound, add a Job-level Contract / Decision Envelope, convert architecture review cadence from a hard launch blocker to a deferred DUE signal, narrow PENDING to genuinely out-of-envelope decisions, and support post-Job drill-down tasks without implicit reopen.

authority:
- CENTRAL/ROADMAP.md owns the six sequential mainline Jobs and cross-Job user gates.
- CENTRAL/WORKSPACE_POLICY.md owns lifecycle semantics.
- CENTRAL/SKILL_ROUTING_POLICY.json owns HOW routing.
- CENTRAL/ARCHITECTURE_REVIEW_STATE.json owns architecture-review cadence state.
- RESULTS/GOV76A_WORKFLOW_ARCHITECTURE_BASELINE_REVIEW_20260919.md is the approved design evidence for this correction.
- Existing model/data/research authorities remain unchanged.

core_invariants:
1. Roadmap Job != execution task != user gate.
2. Skills are HOW-only and must not create artificial Job boundaries or user checkpoints.
3. Fine-grained task IDs, RUNNING locks, terminal evidence, commits, and Results remain for traceability.
4. A task boundary alone never requires user intervention.
5. Once a Roadmap Job is launched under an approved Job Contract / Decision Envelope, internal tasks may continue autonomously while they remain inside that envelope.
6. PENDING is reserved for a decision genuinely outside the active envelope or another already-authorized explicit user-decision condition.
7. Ordinary bugs, failed tests, source substitutions allowed by authority, candidate elimination, implementation choices, refactors within scope, code-review findings, and recoverable internal research failures are not user gates.
8. No change may weaken 2026 sealing, PIT/source rules, exact-SHA governance, canonical ownership, or terminal workflow safety.

part_a_job_contract_and_decision_envelope:
Establish one concise canonical active Job Contract owner in CENTRAL at the smallest appropriate path/name consistent with current ownership. It must be pointer-based rather than duplicating model/data facts.

Minimum fields/sections:
- roadmap_job_id
- status / lifecycle state
- objective
- success criteria / required final package
- authoritative pointers
- frozen conclusions / immutable boundaries
- allowed autonomous decisions/actions
- prohibited work / holdouts
- pre-approved decision principles
- decisions reserved for user
- hard interrupt / escalation criteria
- major internal blocks / expected soft-check boundaries
- closure criteria
- provenance: user-approval / launch record / version or hash as appropriate

Internal task dispatches must inherit this active contract by exact pointer/hash/reference and only describe their bounded delta: task objective, exact scope, exact pointers, completion, and exceptional overrides.

Do not make the Job Contract another copy of ROADMAP, ARCHITECTURE, DATA policy, or model specs. It is an execution interface over those authorities.

part_b_job_launch_planning_flow:
Define the canonical material Job-launch planning route:
wayfinder -> grill-with-docs -> to-questionnaire -> user answers -> to-spec -> Job Contract / Decision Envelope freeze -> READY/RUNNING.

Adaptation rules:
- This project intentionally does NOT adopt Matt's one-decision-ticket-per-session cadence.
- Use wayfinder breadth-first to confirm destination, Roadmap Job purpose, KPI/success criteria, major blocks, boundaries, and unknown decision classes.
- Use grill-with-docs to surface foreseeable decision principles and likely forks.
- Use to-questionnaire to batch the user decisions that can reasonably be foreseen before execution.
- User answers once; do not re-ask decisions already captured.
- Use to-spec to synthesize the approved contract/envelope.
- This launch flow is required for a material Roadmap Job launch or explicit Job reopen/revision, not for every internal execution task.
- Do not run the launch flow retroactively merely to block current Job2; create a bounded migration path for the currently active Job2 using already-approved ROADMAP/current authorities and only require user input for truly unresolved envelope items.

part_c_pending_and_interrupt_semantics:
Update lifecycle authority/tooling/tests so:
- PENDING_USER_DECISION is valid only when the executor identifies the exact unresolved decision and proves it is outside the active Job Contract / Decision Envelope or is an explicit reserved-user decision already listed there.
- Decisions already covered by pre-approved principles must be applied automatically.
- INTERRUPTED retains the existing external dependency / unavoidable session ending / recoverable blocker semantics and must not be used for preference to pause, checkpoints, or context conservation.
- If an internal task finds a new problem but can repair it within the envelope, it must repair and continue.
- If multiple viable implementation choices are resolvable by the envelope/authority, executor chooses and records rationale; no PENDING.

part_d_soft_checkpoint:
Do not create a heavy new skill.
Use existing code-review where applicable plus one thin Job-level drift check at natural major-block/task boundaries.

Drift check minimum:
- still within Roadmap Job objective?
- still within Decision Envelope?
- any frozen authority changed or contradicted?
- PIT/source/holdout violation?
- cumulative scope expansion material?
- prerequisites for next internal block satisfied?
- architecture debt becoming structural enough to threaten the current Job?

Outcomes:
PASS -> continue automatically.
REPAIRABLE_WITHIN_ENVELOPE -> repair, re-check, continue.
OUTSIDE_ENVELOPE -> precise PENDING user decision.

Pure research/data tasks without code changes need only the Job-level drift check plus applicable project research/data validation; do not force code-review where there is no code diff.

part_e_architecture_review_deferred_due:
Correct GOV76R cadence behavior.

Existing triggers remain:
- >=7 calendar days since completed review
- >=50 qualifying unique READY->RUNNING task IDs since review
- Roadmap phase/Job transition signal

But:
- cadence trigger records/coalesces a durable ARCH_REVIEW_DUE state/reasons.
- It MUST NOT block an otherwise authorized internal task solely because cadence is due.
- It MUST NOT interrupt an ACTIVE executor.
- Surface the due review at the next natural task boundary / coordinator planning point.
- Multiple trigger reasons coalesce into one due review.
- Architecture review remains read-only by default and uses improve-codebase-architecture.
- A real scope/authority conflict discovered by the normal drift check may still fail closed independently of cadence.
- On successful review, reset date/count/phase baselines together as already intended.
- Review task itself must not count against the just-reset 50-task baseline.
- Preserve fine-grained counting and idempotence.

For a cross-Roadmap-Job transition:
- ROADMAP's explicit user transition gate remains authoritative.
- Architecture review DUE should be surfaced at that natural transition boundary.
- Do not create a second independent user gate beyond the Roadmap transition decision.
- If the user proceeds with the next Job, architecture review may be performed as part of launch preparation unless a completed recent review already satisfies cadence.

part_f_task_vs_job_semantics:
Make the distinction explicit in README/WORKSPACE_POLICY/other minimal authority:
- Roadmap Job: one of the six mainline units.
- Execution Task: fine-grained traceable unit within a Roadmap Job.
- User Gate: Roadmap launch/closure/revision choice or a genuine out-of-envelope decision.
- Task completion may lead directly to the next authorized task without a user round-trip.
- Historical IDs such as JOB2A/JOB2A2/JOB2A3 remain provenance; do not rename or rewrite history.
- New naming may use TASK semantics if helpful, but do not require a disruptive rename migration.

part_g_post_job_drilldown:
Define an evidence-only drill-down mode for completed/frozen Roadmap Jobs.

A drill-down:
- cites the completed Job conclusion and exact provenance;
- may investigate a bounded question, add diagnostics, reconcile evidence, or produce comparison;
- does not silently rewrite frozen Job conclusion, selected final, canonical model/data authority, or mainline gate;
- does not auto-advance ROADMAP;
- is not itself a Job reopen;
- if its result would change a frozen conclusion/current authority, it must end with a user-visible REVISION/REOPEN candidate and explicit authorization gate.

Preserve side investigations for traceability without turning them into new mainline Jobs.

part_h_token_context_efficiency:
Preserve micro-task IDs, but reduce token/context cost:
- internal task dispatch should reference the active Job Contract and exact authority pointers instead of restating generic HOW and whole-Job context.
- Skill Router owns generic HOW.
- normal recovery remains incremental.
- do not require broad result-history reads to start each internal task.
- task dispatch templates/tests should enforce concise delta-based dispatch where practical.

current_job2_migration:
Do not force a new Job2 launch questionnaire merely because this framework is introduced mid-Job.
Create the minimum active Job2 Contract/Envelope from already-authorized ROADMAP Job2 scope, frozen authorities, current CURRENT_STATUS, JOB2A3 trust reconciliation, and existing explicit user decisions.
Any genuinely unresolved decision that cannot be derived from existing authority may remain listed as RESERVED_USER_DECISION, but do not manufacture new questions.
Do not select the current G A/B/C gate in this governance task.

skills:
Use the existing GOV76R router. This task is code_workflow, so the resolved HOW should include implement -> tdd -> code-review, plus applicable project-local backup/rule-audit/workspace-hygiene skills. Use diagnosing-bugs automatically if tests/unexpected behavior arise. Do not create new agents/subagents/workers unless an existing required skill mandates it and project policy permits it.

tests:
Add/modify focused tests covering at minimum:
1. architecture cadence marks DUE but does not block normal internal task launch;
2. ACTIVE task is never interrupted by cadence DUE;
3. multiple cadence reasons coalesce;
4. successful architecture review resets baselines and clears DUE;
5. Roadmap transition still requires normal user transition authority but cadence does not create an additional independent gate;
6. internal task inherits exact active Job Contract;
7. in-envelope decisions continue without PENDING;
8. out-of-envelope decision produces precise PENDING evidence;
9. reserved-user decision produces precise PENDING;
10. repairable bug/test failure continues through diagnosing/fix/review path without PENDING;
11. task completion can be followed by another authorized internal task without a user gate;
12. drill-down after completed Job cannot mutate frozen conclusion/current authority;
13. drill-down that would change conclusion yields revision/reopen candidate rather than silent mutation;
14. concise delta dispatch validation/reference behavior;
15. existing executor lifecycle, skill-router, terminal workflow, dispatch content/write-scope regressions remain green.

outputs:
- canonical active Job Contract / Decision Envelope owner and current Job2 instance/migration as appropriate
- updated workflow/lifecycle/router/state implementation and tests
- minimal README/WORKSPACE_POLICY/ROADMAP clarification only where authority ownership requires it
- RESULTS/GOV77R_WORKFLOW_JOB_CONTRACT_AND_DEFERRED_REVIEW_20260919.md

verification:
- focused GOV77R tests
- full relevant skill-router/executor lifecycle/terminal workflow regression
- repository ownership audit
- rule audit
- model-version governance/cutover audit proving no model change
- git diff --check
- workspace hygiene
- exact final main SHA governance.yml SUCCESS before terminal ACK

completion:
GOV77R_WORKFLOW_JOB_CONTRACT_AND_DEFERRED_REVIEW_COMPLETE
GOV77R_WORKFLOW_JOB_CONTRACT_AND_DEFERRED_REVIEW_BLOCKED
GOV77R_WORKFLOW_JOB_CONTRACT_AND_DEFERRED_REVIEW_FAILED

interruption_rule:
Continue through implementation, migration, tests, review, audit, commit/push, exact-SHA CI and terminal ACK. Do not voluntarily stop at internal phases, soft checkpoints, task boundaries, or context limits. Only a genuine out-of-envelope user decision, unavailable external dependency/result, unavoidable session ending, recoverable blocker, or final exact-SHA CI may interrupt.
