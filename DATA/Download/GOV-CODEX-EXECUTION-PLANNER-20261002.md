status: USER_AUTHORIZED_REOPEN
task_id: GOV-CODEX-EXECUTION-PLANNER-20261002
authority_mode: GOVERNANCE_REOPEN
reopen_job: JOB4_5
mainline_job: JOB4_5
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

# Codex-side Execution Planner / General Contractor

## User intent
Move detailed execution governance from GPT hand-authored dispatch mechanics into one Codex-side mandatory Execution Planner. GPT should normally provide a concise intent contract: goal/vision, priorities, hard boundaries, acceptance criteria and reserved decisions. The Planner compiles the detailed execution plan from canonical repository rules.

This is a governance architecture migration, not a research/model task.

## Target architecture

### Thin authority kernel
Keep outside the Planner only rules that must exist before Planner invocation:
- user is highest authority;
- canonical branch/control-plane identity;
- task/job authority and reserved user gates;
- lifecycle/lock semantics;
- fail-closed bootstrap/acquisition;
- dispatch construction sufficient to bind the user's intent and executor identity.

Move execution HOW currently scattered through WORKSPACE_POLICY/dispatch/router conventions into the Execution Planner Skill where safe:
- read/context minimization;
- read/write/validate/reserved classification;
- task/work-unit decomposition;
- dependency and parallel planning;
- AI runtime and agent/thread reuse planning;
- Skill selection/composition;
- rollback/Backup need;
- data/artifact uniqueness;
- check/validation timing;
- receipt reuse and invalidation;
- terminal fresh-versus-reuse plan;
- dynamic branch/replan behavior;
- Jev plan optimization.

Do not duplicate canonical rules. Existing routers/controllers become deterministic libraries consumed through the Planner, retaining their narrow source-of-truth roles where applicable.

### One normal orchestration entry
Create `SKILLS/execution-planner/SKILL.md` as the normal whole-task orchestration HOW owner after RUNNING acquisition.

Create `tools/execution_planner.py` as the machine compiler/enforcer.

Normal Roadmap execution must enter through the Planner. Existing child Skills remain independently callable for bounded standalone tasks, but in orchestrated mode they are invoked by the Planner and may not directly dispatch sibling Skills.

Existing:
- skill_router = deterministic Skill-selection library;
- work_unit_router/runtime_levels = deterministic runtime/reuse library;
- retry_guard = retry accounting library;
- job_controller = lifecycle/reserved-action guard library only, not an orchestration owner;
- jev_checkpoints = bounded adviser seam;
- terminal/finalizer = acceptance/verifier, not replanner.

Do not create a second lifecycle/controller/control plane.

## GPT intent contract
Future GPT dispatch should not have to hand-author detailed work-unit order, Skill set, Backup plan, validation schedule, terminal reruns, or per-unit runtime.

Define the minimum machine-readable intent contract necessary for the Planner, including at least:
- task goal;
- priorities;
- hard boundaries / forbidden actions;
- completion/acceptance criteria;
- reserved user decisions;
- allowed dynamic branch classes where material;
- authority/job/base/executor identity.

Mechanical fields that can be deterministically derived must be derived, not copied by GPT. Preserve fail-closed bootstrap and exact user/task binding.

If an exact mutation path cannot be known until Codex inspects the repository, bootstrap may bind a lawful authority/domain envelope; the Planner must compile exact mutation scope before the first canonical mutation. Actual mutation outside the compiled plan fails closed.

## Fixed compiler call order
The Planner's internal call graph must be deterministic and explicitly encoded. Do not allow arbitrary library/Skill nesting.

At minimum:
1. LOAD_INTENT_AND_PIN_BASE
2. VERIFY_AUTHORITY_AND_RESERVED_BOUNDARIES
3. INVENTORY_MINIMUM_CONTEXT
4. CLASSIFY_READ_VALIDATE_MUTATE_RESERVED
5. RESOLVE_OWNER_CLASSES
6. DIVIDE_WORK_UNITS_AND_DEPENDENCIES
7. RESOLVE_REQUIRED_SKILLS via skill_router
8. RESOLVE_ROLLBACK/BACKUP REQUIREMENT
9. RESOLVE_RUNTIME_AND_AGENT_REUSE via runtime/work-unit libraries
10. BUILD_ARTIFACT_AND_DATA_UNIQUENESS_MAP
11. BUILD_CHECK/VALIDATION_INVALIDATION_GRAPH
12. BUILD_TERMINAL_PLAN
13. JEV_OPTIMIZE among deterministic legal alternatives only when materially useful
14. DETERMINISTIC_VERIFY_OPTIMIZED_PLAN
15. FREEZE/PIN PLAN VERSION
16. EXECUTE UNITS
17. DELTA_REPLAN only under the exact abnormal rules below
18. TERMINAL VERIFY plan ledger + receipts + actual delta
19. CI/ACK under existing authority

A child Skill may return DONE, LOCAL_REPAIR, NEED_CAPABILITY or REPLAN_REQUIRED. It may not directly invoke a sibling project Skill or alter plan authority.

## Plan artifact and uniqueness
Maintain exactly one active task execution-plan artifact. Prefer the existing gpt-dispatch TEMPORARY/control lane for the active plan; do not create parallel canonical plan registries or duplicate Markdown plans. Plan updates increment one plan version/delta chain; Git history provides prior versions rather than physical duplicate plan files.

The plan binds:
- task/base/intent/compiler hashes;
- work units and dependency edges;
- read/validate/mutate/reserved classifications;
- exact or bounded mutation scope;
- per-unit inputs and output contracts;
- owner/Skill/runtime/reuse decisions;
- artifact identities;
- validation/check dependencies;
- terminal fresh/reuse decisions;
- dynamic branch templates;
- plan version and amendment reason.

## Uniqueness invariants
Planner enforces execution uniqueness unless invalidated:
- exact same file/content slice is semantically read once per task; repeat stat/hash/reference checks are allowed without rereading content; a justified wider/different slice is a distinct read.
- unchanged exact-hash authority/context is reused.
- one logical canonical artifact identity has one active physical canonical copy. Same artifact request reuses it; distinct Candidate identities may have distinct artifacts.
- same derived DATA artifact + same definition/input fingerprint is generated once and reused.
- same governance/domain check + same fingerprint executes once and later records REUSE_PRIOR_PASS.
- same runtime/Skill routing decision + same decision fingerprint is reused.
- same Jev decision class + same evidence fingerprint is cached/reused.
- terminal packaging/state writes do not invalidate unrelated domain receipts.

No claimed uniqueness may hide a changed dependency or an incomplete prior result.

## Abnormal / selective redo semantics
Never use a linear rule such as "step 2 failed, rerun steps 2-10."

Each unit must expose declared input projections, outputs, dependencies and material side effects so the Planner can compute a dependency/invalidation graph.

When unit U is retried/repaired:
1. **LOCAL_RETRY**: failure occurs before producing/committing a changed material output; retry U only under existing retry budget. Downstream stays valid.
2. **OUTPUT_EQUIVALENT**: U reruns and all downstream-consumed output/input fingerprints remain identical. Keep every downstream unit/receipt valid; do not rerun descendants.
3. **SELECTIVE_INVALIDATION**: U produces changed output. Recompute fingerprints for direct consumers and invalidate only consumers whose declared input projection actually changed, then recursively take the minimal affected dependency closure. A later-numbered independent unit remains valid. If a consumer uses only an unchanged field/projection, retain it.
4. **CHECKER_OR_POLICY_INVALIDATION**: changing a checker/Skill/compiler/policy invalidates only predicates whose semantics/source hashes depend on it. A global execution-semantic change may invalidate the relevant connected set.
5. **PLAN_BREAK / UNKNOWN_SIDE_EFFECT**: undeclared mutation, hidden dependency, unknown shared state, cycle, authority conflict, or inability to prove an invalidation boundary fails closed. Quarantine the affected unit; derive the smallest provable connected component/checkpoint boundary. Escalate to broader replan only when evidence cannot safely isolate impact. Whole-task redo is last resort, never default.
6. **RESERVED_OR_AUTHORITY_CHANGE**: stop at the existing user/authority gate. Planner cannot self-expand authority.
7. **EXTERNAL/BASE DRIFT**: compare exact identities; invalidate only affected inputs if safely provable, otherwise fail closed at the relevant boundary.

Do not discard downstream receipts merely because an ancestor was re-executed. First compare the new consumed-output fingerprint.

Retry accounting remains owned by existing retry_guard. A replan cannot reset retry budget for the same causal mechanism.

## Dynamic Candidates / unknown future branches
Initial planning must support research where future Candidates cannot be enumerated.

GPT may authorize a dynamic branch class rather than concrete future Candidate IDs. Planner may instantiate new work units inside that class only when:
- they remain inside task/job authority and hard boundaries;
- their owner/action class is lawful;
- dependency and mutation scope are compiled before execution;
- required Skills/runtime/checks are derived;
- reserved decisions remain reserved.

New Candidate discovery is a delta plan amendment, not a new top-level task by default. Do not recompile unaffected prior units.

No arbitrary Candidate-count limit is introduced unless the task/Job has one; use evidence/acceptance and existing resource/retry rules.

## Jev
Jev must participate at Planner level where it adds value, but never own legality.

Use deterministic rules first to generate lawful alternatives. Jev may optimize:
- work-unit grouping/splitting;
- ordering;
- parallelization;
- agent/thread reuse;
- runtime choice within legal floor/ceiling;
- timing/batching of expensive checks;
- which lawful branch to examine next.

Then deterministic verification approves the chosen plan.

Do not invoke Jev for a deterministic unique answer, unchanged cached decision, local retry, or output-equivalent replay. Invoke again only when a material replan presents multiple lawful alternatives or evidence fingerprint changes.

Jev cannot waive required Skill/check, approve a reserved action, change retry ceilings, certify PIT/model validity, Freeze/produce, open 2026, or change authority.

## Child Skills: standalone + orchestrated
Preserve every existing child Skill's standalone callable behavior.

In orchestrated mode a child receives task/plan/unit identity, exact goal, allowed reads/mutations, dependencies, reusable receipts and acceptance contract. It executes only its HOW and returns structured result/capability need/replan reason. It cannot schedule sibling Skills.

Avoid editing all child Skill files merely to duplicate this orchestration contract unless a specific Skill requires a real compatibility change.

## Terminal/CI
Terminal validates:
- execution plan/intent identity;
- actual mutation delta against the current plan;
- work-unit ledger and dependency completion;
- only legal Skill/runtime invocation;
- abnormal/replan version chain;
- canonical artifact uniqueness;
- receipt reuse/invalidation correctness;
- no unexplained extra executions;
- required acceptance criteria.

Terminal does not redesign the task and does not rerun unchanged work.

Remote CI retains lightweight universal integrity and only invalidated/fresh-required checks using the just-completed Action x Owner x Invalidation mechanism.

## Self-hosting migration guard
This task is modifying the Planner/governance system itself. It MUST finish under the pre-task base governance and cannot use newly modified Planner semantics to authorize, widen, reclassify or validate its own execution authority.

Validate the new Planner as a product. Activate it only for subsequent newly acquired tasks after this task has terminal PASS, exact-SHA CI success and ACK.

## Boundaries
Governance only. No research/model/data semantic change, replay, Capital Rotation, 2026, Job transition, Freeze/production, source/PIT adoption, history rewrite/ref deletion, unique evidence deletion or new external service.

Do not create a second scheduler/controller/registry. Minimize new files. Preserve single-canonical-artifact rule.

## Required regression coverage
At minimum prove:
- future minimal GPT intent compiles into deterministic work units/skills/runtime/terminal plan;
- compiler call order is fixed and cannot be bypassed;
- child Skills remain standalone callable;
- orchestrated child cannot dispatch sibling;
- same read/content is not reread;
- same logical artifact/data derivation is not duplicated;
- same check/fingerprint executes once;
- Jev unchanged decision is reused and deterministic unique path skips Jev;
- step 2 retry with unchanged output does not rerun 3-10;
- step 2 changed output reruns only true dependency closure;
- independent later units remain reusable;
- field/projection-stable consumer remains reusable;
- checker/policy change invalidates only affected predicates;
- unknown side effect fails closed rather than silently reusing;
- dynamic Candidate instantiation amends only affected plan portion;
- replan cannot reset retry budget or widen authority;
- terminal catches undeclared unit/Skill/mutation/extra execution;
- self-hosting task cannot authorize itself using changed Planner;
- existing Action x Owner x Invalidation terminal/CI reuse remains green.

## Completion
COMPLETE only when new Planner/Skill, fixed pipeline, dynamic delta-replan, uniqueness invariants and selective-redo semantics are enforced by machine tests; WORKSPACE_POLICY is materially thinner without losing bootstrap authority; existing routers are clearly subordinate libraries; Jev integration is bounded; future GPT dispatch can be materially less detailed; exact-main CI succeeds and matching ACK completes.
