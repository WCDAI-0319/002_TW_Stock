# Existing Multi-Agent reuse conformance repair

Task: GOV-MULTIAGENT-REUSE-CONFORMANCE-20261005
Status: COMPLETE
jev_checkpoint_manifest: RESULTS/GOV-MULTIAGENT-REUSE-CONFORMANCE-20261005.json
terminal_status_sync_token: GOVMULTIAG1
Mainline: `JOB4`; Task completion does not complete or transition the Job.
Canonical terminal evidence: `RESULTS/GOV-MULTIAGENT-REUSE-CONFORMANCE-20261005.json`.

Two direct governance regressions were repaired in the existing Planner/router.
One naming concern remains BACKLOG_ONLY at `CENTRAL/OPEN_PROBLEMS.md`.
The machine manifest and exact dispatch COMPLETE ACK own terminal verification;
this report does not independently certify an unpublished CI result.

## Authority and inherited contract

The task preserves base `90515ef60703e0962ee3c38c40514a3a178b9f45`, original input
`a6218df780ff0d3d9f22d6cfdc9ad365789e39fd`, original RUNNING lock
`249f0e66c376a24eea9b122c8645f6a874c744bd`, and executor
`01a106b4-ac34-7aa0-92ac-d4b9d4388910`.

`CENTRAL/WORKSPACE_POLICY.md` under Agent Reuse And Parallel Dispatch solely owns
reuse, delegation and parallel rules. The task's exact historical JOB53 pointer,
`ffe9edab61103c127d09d0068aed0657330ed984`, was verified: it added that policy to
WORKSPACE_POLICY and pointed AGENTS to it. Historical wording is evidence; the
active policy owns current rules. `SKILLS/execution-planner/SKILL.md` owns HOW.

## Four structural classes and dispositions

| Finding / class | Disposition | Canonical owner and exact implementation seam | Resolution |
| --- | --- | --- | --- |
| F1 — GOVERNANCE CONFLICT | DIRECT_REGRESSION_REPAIR | Policy: WORKSPACE_POLICY / Agent Reuse And Parallel Dispatch. Implementation: `tools/execution_planner.py::_route_unit`, `compile_plan`, `verify_derived_plan` | The hardcoded continuing parent bypassed available child handles. Validated task-local routing facts now feed existing WorkUnit/ReuseHandle routing. Eligible available handles win over requested replacement; canonical mutation stays with the original parent. |
| F2 — OWNERSHIP / RESPONSIBILITY AMBIGUITY | DIRECT_REGRESSION_REPAIR | Same policy owner. Implementation: `tools/work_unit_router.py::routing_manifest`; Planner `execution_waves` | The manifest accepted a shared actor and A/C parallel in A→B→C. Ready waves now account for the full dependency graph, actor identity, reads/writes, wildcard scope and shared state. Compatible read/read work can share a wave. |
| B1 — GOVERNANCE CONFLICT, naming only | BACKLOG_ONLY | Checkpoint semantics: WORKSPACE_POLICY and its checked projection. Invocation: `tools/work_unit_router.py::route_work_unit` | `NEXT_RUNTIME_RECOMMENDATION` names both per-unit and terminal runtime recommendation scopes. No authority bypass was demonstrated. Record the conditional naming clarification in OPEN_PROBLEMS; preserve existing behavior and owner. |
| GOVERNANCE DUPLICATION | PASS | Selected Skills own HOW/check definitions; existing responsibility audit checks ownership | No second rule/check owner was introduced. Predicate identity and exact PASS fingerprints still deduplicate execution. |
| LAYERING / PARALLEL GOVERNANCE | PASS | Existing Execution Planner, routing_manifest, activity CAS and native receipts | The repair extends these mechanisms. There is no second Planner/checker/controller, global registry, watcher or daemon. |

The repair reroutes existing mechanisms instead of changing governance ownership.
ROUTING_FACTS amendments refine only pending runtime choice and waves on the same
lock. Completed rows/receipts, input/base, authority and retry accounting remain
immutable. JSON round-trip recovery is covered so the list and unit registry stay
equal after a published plan is loaded.

Independent review then reproduced R1, the same-domain inventory mixing completed
snapshots with pending facts and omitting affected peers during amendments, and R2,
the new-child verifier accepting a baton copied from its own recommendation. These
are bounded continuations of F1, within the existing governance conflict and
ownership classes. Pending inventory normalization now excludes completed
snapshots, dynamic Units inherit that inventory before routing, and amendments
name every affected pending subject. New activation binds the concrete host-returned
thread ID before recording; native parentage, exact scope and model/effort remain
independent checks. Serialized transition validation also rejects completed routing
subjects and runtime-neutral fact rewrites. Replacement waves compare concrete
activated actors, so distinct batons on one child serialize; eligible reusable
handles remain the selected actor despite an unused replacement activation fact.
Both NG review observations are retained in the terminal audit history.

## Why earlier checks missed the conflict

The old reuse tests called `route_work_unit` directly. Their parallel fixture
declared peers manually and checked overlapping writes, without a shared-actor
or indirect-dependency negative. Planner tests checked local stages, floors and
ledger mechanics. The governance audit checked policy projection and WHEN/HOW
ownership. None executed the Planner-to-router integration with available handles.

`tools/gov_ai_routing_audit.py::orchestration_conformance` now executes that
boundary through production libraries and the eight existing seams below.
`tests/test_work_unit_router.py::test_existing_audit_catches_planner_bypassing_reuse`
injects the former hardcoded-parent behavior and requires the audit to reject it.
The existing full governance suite therefore exercises the cross-layer guard.
These are controlled fixtures; fixture profiles do not claim native activation.

## Exactly eight conformance seams

| Seam | Disposition | Existing owner / evidence |
| --- | --- | --- |
| JOB53 reuse/parallel | DIRECT_REGRESSION_REPAIR | F1/F2; Planner `_routing_inventory`, `_route_unit`, `refresh_routing`; existing router `routing_manifest`. |
| G10 recommendation versus actual child activation | DIRECT_REGRESSION_REPAIR | F1; Planner `record_unit`, `verify_routed_activation`, terminal native scope checks. |
| G3 same-lock deterministic repair continuity | DIRECT_REGRESSION_REPAIR | R1; pending-only `refresh_routing` and dynamic inheritance preserve completed snapshots, original binding and retry owner. |
| G9 optional Jev fallback | PASS | `tools/jev_checkpoints.py`; controlled unavailable advice retains deterministic legality and records fallback. |
| Unit/Milestone/Terminal boundaries | PASS | `tools/skill_router.py::selected_check_commands`; focused early layers and full selected terminal predicates retain distinct roles. |
| Stage/check ownership duplication | PASS | Fixed compiler stages describe orchestration; selected Skills own checks. `ExecutionLedger.check_once` retains exact-fingerprint reuse. |
| Checkpoint trigger versus invocation scope | BACKLOG_ONLY | B1; existing canonical checkpoint projection and invocation remain intact. |
| Canonical writer versus delegated workers | PASS | Original executor owns writes; existing child parent/depth/scope guards remain. Explicit child routing cannot select the root as a reusable child. |

## Behavioral and native evidence

New regressions cover eligible reuse, unavailable/untrustworthy/foreign/incompatible
handles, exact replacement reasons and batons, conflicting writers, dependency
and shared-actor serialization, compatible read/read parallelism, shared state,
wildcard read/write conflict, completed snapshot preservation, inherited pending
inventory, all affected amendment subjects, and selected native actor matching.
Native record tests reject missing/wrong activation bindings, wrong parent depth
and wrong model/effort. A real CLI test covers package imports in the audit entry.
The 192-Unit same-domain stage fixture selects one reusable actor and
zero new agents, with serial waves on that actor. Unit count does not set agent count.

The parent resumed the two existing handles, creating no replacement:

| Existing native handle | Actual model / effort | Current task work |
| --- | --- | --- |
| `01a1090c-d0da-7c11-936a-b1edc0a333a9` / retention_metadata | `gpt-6-luna` / low | M_FACTS source metadata; M_ROUTE_PROOF fixed-source metadata through the restored explicit reuse route. |
| `01a10928-5992-72f1-b8e8-71f8a3468701` / governance_review | `gpt-6.1-sol` / xhigh | A_DIAG independent diagnosis; the planned A_REVIEW resumes this same reviewer for the exact final delta. |

The original V1 routing rows are retained as pre-repair observations; their
already completed native receipts are not rewritten. V4 routes pending canonical
work to the original executor and A_REVIEW to the existing reviewer. The lawful
dynamic M_ROUTE_PROOF selects the existing Luna handle. Its actual native turn
`01a10a65-8710-75d0-9f2c-fc03a4e0708c` proves direct parentage, exact unit scope
and LUNA_LOW below the task's SOL_XHIGH ceiling. It ran concurrently with
G_EVIDENCE: both read fixed core sources, while only the parent wrote disjoint
governance evidence. Runtime/cost metadata unavailable from the host stays null;
no token or time savings are invented.

## Verification and reserved gate

Focused post-repair checks passed 36 tests. The exact final plan ledger and
machine manifest retain selected terminal predicates, source fingerprints,
native unit receipts, structured reviewer result, acceptance observations and
publication bindings. Required governance/scientific guards, exact final-main CI
and matching COMPLETE ACK must pass through existing terminal tools. The machine
manifest is the single terminal plan owner after consumed-transport retirement.

Typed source and formation coverage record zero scientific replays, model events,
baseline changes or Candidate-definition changes. No strategy/model/data semantics,
PIT labels, G/Exit/wallet/holdings rules or 2026 outcomes were changed. Job4 remains
the mainline. Job4→Job4.5 and Job4.5 research await a separate explicit user decision;
Freeze, production, Job5/6 and destructive history/evidence operations remain reserved.
