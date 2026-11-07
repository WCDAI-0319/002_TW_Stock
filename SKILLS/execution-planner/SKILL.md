---
name: execution-planner
description: Compile and execute one task from a thin intent under an acquired RUNNING lock; own whole-task HOW, selective replanning and terminal ledger integrity. Standalone child procedures remain available.
---

# Execution Planner

## Main-only tasks

Read the fixed INPUT, STATE and same TASK. Publish the bound native admission
before substantial work. Record task scope, dependencies, reused evidence,
acceptance and the runtime snapshot in TASK. Split at checkable boundaries.
For safe parallel units or different required configuration, prepare the scoped
packet from the actual host schema, call the host once and validate the final
event. Keep requested and observed runtime distinct. Retain UNKNOWN when the
host withholds evidence. Settle a causal attempt before retry and keep the
three total attempt limit. Verify source scope and exact source CI before
recording stop evidence and matching terminal state.

The original legacy migration and historical verification retain the procedure
below. The current migration consumes its original published plan ledger.

## Entry and authority

WORKSPACE_POLICY selects this orchestration procedure after acquisition; it does
not grant a lock, scope or user permission. Follow the exact-base bootstrap result.
The Planner product migration runs under its pre-task contract, never this new
procedure. Subsequent activation requires its terminal product PASS, exact-main
CI and matching ACK. SPEC/ROADMAP/MAINLINE_AUTHORIZATION and the original intent
remain authority; a discovered path, child result or Jev choice cannot expand them.

## Compile before canonical mutation

1. Recover README -> CURRENT_STATUS -> the exact remote control pair and only
   task-needed pointers. Inspect Git/path/hash metadata first. Inventory exact
   reads, validations, mutations, reserved actions and material side effects.
   For large files, select the smallest relevant slice. Reuse an unchanged
   verified semantic baton; a hash without recovered meaning is not a semantic
   read receipt. Record slice/content identity in the task ledger. Metadata/hash
   checks may repeat; an identical semantic slice may not.
2. Run `tools/execution_planner.py compile --repo <checkout> --inventory
   <discovery.json> [--units <discovered-units.json>] --output
   tools/.runtime/codex/plan-payload.json`. Discovery is executor fact, not another
   GPT plan. The compiler has one fixed call order, encoded by `COMPILE_STAGES`
   and `EXECUTION_STAGES`; no caller-supplied stage graph or library nesting.
3. The compiler derives owner classes, child Skills, dependencies, rollback need,
   runtime/reuse, artifact identities, check invalidators and terminal predicates.
   Exact mutation scope must exist before any canonical write. Reachable tracked
   Git originals use the exact base/blob, not physical backup generations. A
   protected rollback need derives Backup through the declared protected action.
   Required owner Skills cannot be removed by grouping, Jev or runtime choices.
4. Publish the payload through the existing `set_executor_status.ps1 -Action
   PLAN_ACCOUNTING -PlanPayloadPath <payload>` with exact task/input/base/thread
   and expected dispatch head. This atomically pins the sole active artifact at
   `gpt-dispatch:TEMPORARY/<task_id>/execution-plan.json` and its state pointer.
   Compilation alone is non-executable. One file/version chain, no duplicate
   Markdown plan, plan registry, controller or scheduler. Git retains old versions.

## Execute bounded units

Consume `child_contract(plan, unit_id, skill)` and verify `validate_child_result`.
A child receives its exact goal, read/write scope, dependencies, output contract,
reusable receipts and acceptance. Its callable standalone behavior is unchanged.
In ORCHESTRATED mode it executes only its own HOW and returns DONE, LOCAL_REPAIR,
NEED_CAPABILITY or REPLAN_REQUIRED; it does not schedule a sibling or rewrite
authority. Capability needs return to this Planner for a lawful delta amendment.

Recover task-local host handles and native capability facts before compilation.
Pass them as inventory `routing_facts`, keyed by Unit, to the existing router;
apply WORKSPACE_POLICY's Agent Reuse And Parallel Dispatch guards. Each fact names
CHILD or COORDINATOR, task lineage/domain, available/trustworthy handles with their
profile, a permitted replacement reason and exact compact baton when needed, and
shared-state identities. Canonical mutations select the original coordinator.
Pending same-domain Units share the current handle inventory, independent of stage
names; completed Units retain their historical fact snapshots.

Execute pending members of the derived `execution_waves`, skipping DONE members:
ready read-only Units may share a wave
when actors, dependencies, read/write scope and shared state permit it. Resume
each selected native handle with its compact child contract. Record its result
through `record_unit`; the native receipt must match the selected actor, direct
parent, unit scope and routed model/effort. Runtime recommendations alone prove
neither availability nor activation. Cost fields remain null when unavailable.
For a permitted new child, publish the host-returned native thread ID as
`activated_thread_id` in its pending routing facts before recording its result.
Verify that exact ID against native evidence; copying a planned baton into a
receipt does not establish activation.

Execute causal attempts through `ExecutionLedger.guarded_execute` and the existing
`job_controller.execute_guarded_attempt` / retry store. Publish reservation before
execution; retain the same immutable retry owner across repair/replan/resume.
Never reset counters by changing a unit name, wrapper, model, host or plan version.
Publish unit/result ledger updates through the same exact-CAS plan seam.

Register one logical canonical artifact path before generation. Reuse the same
artifact request and DATA definition/input fingerprint; distinct Candidate
identities can own distinct artifacts. Identical bytes alone do not merge distinct
historical observations. Refer to WORKSPACE_POLICY's Single Canonical Artifact
Rule for reference/replacement semantics. Unknown/failed prior results are not reuse.

## Delta replanning and validation

For a source gap, record the affected consumer, decision time, source identity and material effect. Use the [data trust policy](../../DATA/PROJECT_DATA_TRUST_POLICY.md) to decide admissible evidence, then replan only the dependent units. Preserve prior negative findings and reusable receipts for independent units.

The original user grant, input and authority base remain immutable. Current plan
versions describe execution; old versions are exact Git evidence, never a second
live authority. Initial publication must not consume a prior completed Task's
repair grants. A same-lock successor verifies the exact one-use consumption,
original intent and bounded source checkpoint, independently of the current plan.

Use the deterministic child floor instead of the parent's configured profile.
`MECHANICAL_METADATA` is allowed only for read-only path/size/hash work with no
semantic validation, action, argv or output mutation. A different native child
must prove direct parentage and exact unit scope; canonical writes stay with the
original executor. Record available cost metadata without inventing token savings.
Use the child's own Skill file as an implicit procedure read in its compact baton.

For prospective phase-classified discovery, declare `phase` and `work_kind` on
atomic source/replay/registration/coverage facts. The compiler derives a phase
batch, retaining exact `batch_members`, union scope/Skills and namespaced outputs.
Dependencies consume the remapped original fields, including full-output
projections. Keep argv/output-path retry owners separate; a material review
dependency cannot be collapsed into its work batch. An `INDEPENDENT_REVIEW`
declares `material_review` with a nonempty `decision_effect` and exact
`evidence_hashes`; combine same-boundary review evidence rather than creating
reviews for micro-steps. Verification rederives batches from the atomic facts.

Declare actual `runtime_kind` for mechanical metadata, fixed replay/metrics or
bounded research/implementation and `semantic_risks` where applicable. Actual
protected mutation owners and semantic actions prevent a lower declared floor.
The router rejects verified activation below the floor. For a continuing
canonical writer, retain its configured native profile and record that reason
separately from the recommended capability. No model switch is inferred.

Each dependency declares consumed output fields (empty projection means full
output), output fingerprints and side effects. Compare consumed fingerprints,
not ordinal step numbers. LOCAL_RETRY with no changed output and OUTPUT_EQUIVALENT
retain downstream receipts. SELECTIVE_INVALIDATION invalidates changed direct
consumers; further descendants wait for the upstream result and are rerun only
when their own consumed projection changes. Independent and projection-stable
units remain DONE. Equal recomputed output restores waiting consumers without redo.

CHECKER_OR_POLICY_INVALIDATION invalidates only source/semantic-bound predicates.
Unknown input scope is fresh-required. PLAN_BREAK/UNKNOWN_SIDE_EFFECT quarantines
the affected unit and stops at the smallest provable boundary; establish exact
side-effect/dependency evidence before broadening a replan. A whole-task redo is
last resort, never the fallback for an early failure. RESERVED_OR_AUTHORITY_CHANGE
uses the existing user gate. External/base drift requires exact identity and
affected-input proof; otherwise fail closed at that boundary. No amendment resets
retry accounting or broadens intent, acceptance or reserved decisions.

Use `ExecutionLedger.refresh_routing` for fresh host facts affecting pending Units.
Publish its ROUTING_FACTS amendment through the same PLAN_ACCOUNTING seam before
activation. This refines runtime selection and waves while preserving completed
Unit definitions/receipts, original authority and retry accounting. A dynamic
Unit may supply its routing facts to `instantiate` within its authorized branch;
normalize against pending same-domain facts before selecting its actor. Name
every affected pending subject in the amendment, including inherited peer changes.

A dynamic branch class may instantiate previously unknown units after owner,
action, exact mutation scope, dependencies, Skill/runtime and checks are compiled
within the original class. Amend only the affected portion. Candidate discovery
is not automatically a new task; no arbitrary Candidate-count ceiling is added.
For a new phased branch, `instantiate` also requires `branch_effect` containing
the current decision it can change and exact evidence hashes. This proof never
widens the original dynamic class. Append only a distinct new phase and its batch
projection; consume existing compiled outputs without regrouping old phases. Retain
historical DONE definitions and receipts. An ordinary research Candidate stays
in its existing `RESEARCH_RECORD_V1` until the policy's existing material
composition/baseline/promotion/architecture event requires full lifecycle work.

Unit checks are focused; Milestones integrate affected regressions; Terminal
retains all selected full checks. `validation_layers` in a Skill check declares
its applicable early layers, always retaining TERMINAL. Missing layer declarations
do not make a full regression a mandatory Unit call.

Run each selected Skill's applicable/full checks at the final stable relevant
fingerprint. `skill_router` supplies definitions and the existing checked
Action x Owner x Invalidation receipts. Same successful check/fingerprint executes
once; later use is explicitly REUSE_PRIOR_PASS. Changed semantics/input, missing
or failed output, explicit fresh acceptance and reserved high-risk gates invalidate
only the affected predicate. Finish shared invalidators before costly checks;
terminal packaging/status changes do not invalidate unrelated domain receipts.

Jev receives only deterministic legal alternatives and compact fingerprints.
Use it for material grouping/order/parallelism/reuse/runtime/check-batching or
branch choices, then deterministically verify the chosen plan. Skip a unique
answer, local retry and equivalent replay; reuse unchanged decision/evidence.
Material replan with new alternatives/evidence may invoke again. Unavailable or
malformed advice records explicit fallback; it cannot waive a Skill/check, change
retry ceilings, certify data/model/PIT, open 2026, promote or grant reserved actions.

## Terminal

Recover exact committed transitive read/check/Skill/evidence closure before full
sparse validators. Consume sealed receipts and final lifecycle/accounting/source
checks, not a rebuild of historical research. The root task manifest has a
`TASK_MANIFEST_V1` substance identity: plan/receipt packaging is verified separately
against the exact published blob and required predicates. Every scientific result
and other material field still participates in the substance hash.
The terminal thin pointer similarly binds all substance through `TASK_POINTER_V1`;
only its plan blob/publication pins are packaging, independently verified against
the exact Git plan. Active pointers and unrelated files retain ordinary identities.

Use one focused hash-bound terminal path review: authorized independent reviewer
or actual optional Jev advice. Unique answers and unavailable advice do not create
repeated SKIPPED pseudo-work. Before final publication synchronize task terminal
truth and clear only its active_task_id; preserve the Job and reserved next gate.

Freeze and durably publish the final ledger first. The canonical task machine
manifest contains that exact Git plan blob, its publication commit and acceptance
observations; the human result references it rather than copying the plan. Bind
the original intent/input/base/executor and all unit/dependency/Skill/runtime,
amendment, uniqueness and receipt facts. `verify-package` verifies actual delta
and that ledger without executing or replanning. Complete all authorized work;
FAILED/BLOCKED preserve the honest unfinished work and existing closure semantics.

Selected receipts still own domain proof. Finalizer/CI check universal integrity
and only invalidated/fresh-required selected predicates. Verify the exact main
SHA's successful governance workflow and ACK using the existing tools. Retire the
active transport plan to its single terminal manifest owner after ACK; retained
Git objects provide history, not another live plan. No next governance task is
authorized by this terminal.

```skill-postchecks
{
  "owner": "SKILLS/execution-planner/SKILL.md",
  "checks": [],
  "major_checks": [],
  "manual_checks": ["execution_plan_integrity"]
}
```

The named observation records the exact `verify-package` verdict and manifest
hash. The universal thin-task terminal/CI guard enforces it; this procedure does
not hide a domain suite in generic CI.
