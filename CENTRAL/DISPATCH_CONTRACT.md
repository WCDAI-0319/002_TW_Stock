# Dispatch Construction Contract

## Main-only dispatch for new tasks

The Coordinator observes main and both control blobs with transaction status.
Publish one fixed INPUT and initial STATE with the original Writer UUID and
absolute checkout. The prior TASK and terminal STATE must agree about the stop
and, for COMPLETE, the source SHA. Missing admission, unknown, running,
interrupted or pending state bars replacement. A published task ID cannot be
reissued, including case variants. Read back an unknown push before any action.

The bound Writer syncs the exact main SHA and uses transaction admit. The tool
checks the native thread, active desktop invocation, journal runtime and literal checkout, then publishes
RUNNING and updates the same TASK in one transaction. Do substantive work
after durable remote readback. Continue, source, and terminal publication use
the original Writer and immutable INPUT. Interrupt and pending retain the
same binding and record the reason.

Each child receives exact scope, dependencies and acceptance. Resolve the
accepted batch mapping once and preserve the main Agent's configuration.
Delegate for safe parallel work or different required configuration. Keep the
actual host call and final event distinct from the packet and requested runtime.
Record consumed events in TASK. Retain UNKNOWN and BLOCKED_NATIVE. L6 stays
sealed. Jev skips a unique eligible route.

Reserve an applicable causal attempt with reserve-retry, then settle-retry on
the same task, step and cause. Three total attempts include the first. UNKNOWN,
denial, success and unresolved reservations prevent replay. An unknown control
publication has no replay authority.

Publish the checked source once within the exact allowed scope. COMPLETE requires
successful governance CI for its source SHA and a real Writer stop reference.
The verified source must still match the current result tree. For cancellation,
the direct Writer-thread user event must be cancel TASK_ID INPUT_BLOB. The
transaction binds that event hash and the live Writer stop reference. It leaves unfinished research at its prior state.
STATE and TASK each record terminal status and stop evidence. 002's SPEC,
ROADMAP and authorization owners govern Job transitions and reserved decisions.

During migration the CUTOVER_STAGED marker bars native publication until the
original legacy task's COMPLETE, exact CI, ACK lineage and retirement verify.
The old procedure below applies to that acquired task and historical verification.
After the first native publication, normal dispatch reads main and its TASK.

Owner: `CENTRAL/DISPATCH_CONTRACT.md`

Read this exact pointer whenever creating, modifying, repairing, resuming or
validating a dispatch. Recovery remains README -> CURRENT_STATUS -> active
CODEX_INPUT/CODEX_JOB_STATE -> ROADMAP -> necessary exact pointers.
WORKSPACE_POLICY owns lifecycle, authority and Skill invocation. This document
owns READY construction and publication procedure. Existing preflight, routing,
runtime, readiness and write-scope tools retain their machine enforcement roles.

## Build and verify READY

1. Fetch and reread `origin/main` and `origin/gpt-dispatch`. Record both exact
   heads and the current control pair. A RUNNING task retains its existing lock;
   resume it through the existing activity procedure. Never construct a competing
   READY or run acquisition preflight to resume it.
2. Choose the exact current main `dispatch_base_commit`. Verify the intended
   checkout is at that commit and the remote main has not moved. Record the
   dispatch transaction's exact `dispatch_parent_commit`. Reject conflicting
   active task, occupied lock or consumed task-bound authorization.
3. Read MAINLINE_AUTHORIZATION and ACTIVE_JOB_CONTRACT at that base. Derive
   `authority_mode` from those owners and the exact user grant. ACTIVE_JOB,
   GOVERNANCE_REOPEN and GOVERNANCE_TRANSITION are distinct existing paths;
   WORKSPACE_POLICY owns their lifecycle and permitted Job relationships.
4. For a newly activated ROADMAP_JOB task bind `intent_schema: EXECUTION_INTENT_V1`
   and one `execution-intent` JSON block with goal, priorities, hard_boundaries,
   acceptance, reserved_decisions, authority_envelope (paths/actions) and
   dynamic_branches. These are user WHAT/limits, not an execution plan. Exact
   mutation paths may remain unknown within a lawful bounded domain envelope;
   Codex Planner must compile/publish them before its first canonical mutation.
   Omit mechanically derived scope_paths/task_actions/use_skills/required_skills,
   rollback/check schedules and per-unit runtime. Bootstrap validates intent and
   original authority/identity only; it cannot run the Planner before RUNNING.
   For an exact-base legacy lock or standalone bounded child task, declare
   truthful comma-separated `scope_paths` for intended mutations only.
   Put read/evidence pointers in optional `read_paths`; reading selects no owner
   Skill. Declare explicit domain/protected actions using optional comma-separated
   `task_actions` from the one policy contract, even when targets are read-only.
   Include every intended changed owner, including governance/tooling/test/CI owners.
   Keep every metadata field in one contiguous top block before the first blank
   line or heading. Current parsers stop there. Reject duplicate keys.
5. Thin-task bootstrap selects only execution-planner from the exact activated
   base. Child Skills, dependency order, rollback, runtime/reuse and checks are
   derived after acquisition by its fixed compiler. The original intent remains
   the scope ceiling; the compiled plan is no independent grant. For legacy or
   standalone tasks derive project Skills from purpose, mutation owner classes
   and explicit `task_actions`
   through the existing skill_router selection functions. Task-class Skills are
   derived; owner/action Skills are included because the task requires
   them. Declare the exact set in use_skills and safety requirements in
   required_skills. Reject missing, irrelevant or duplicate project Skills.
   Hand-adding an irrelevant Skill cannot bypass routing.
   Ordinary tracked reachable edits use exact Git rollback and select no Backup.
   Declare a protected rollback action only for a verified history-unreachability,
   unique non-Git/external/raw-state or destructive unique-evidence need. Selection
   never approves a reserved action. An already acquired pre-migration lock retains
   its verified exact-base selection/scope semantics; future READY uses the new base.
   Terminal current_task records the original acquired `dispatch_lock_commit` as
   a Git reference to the control-plane authority, never a copied dependency.
   Receipt integrity compares routing metadata with the exact input_blob object;
   CI fetches that exact lock object when needed. A hash label cannot substitute
   for the original task/class/actions/mutation scope/Skill declaration.
6. Bind reopen/transition ingress under `DATA/Download/` with exact
   USER_AUTHORIZED_REOPEN or USER_AUTHORIZED_TRANSITION metadata, including task,
   mode, target Job, from/to fields where applicable, ROADMAP_JOB scope and 2026
   state. Bind the same fields literally to both control files. The attachment
   belongs only to the dispatch branch; main consumes Git objects/runtime copies.
7. Resolve stable recommended_level through AI_RUNTIME_LEVELS. Bind
   recommended_runtime_display, profile/model/reasoning, executor_thread_id and
   the literal execution_checkout. Native journal metadata must match the selected
   level. A display label or supplied JSON is not runtime/writer proof.
8. Write the final CODEX_INPUT, then compute its final Git blob with its canonical
   path attributes. Write CODEX_JOB_STATE with `input_path: CENTRAL/CODEX_INPUT.md`,
   matching input_hash_or_blob and identical pair fields. Any input edit invalidates
   the prior state hash; rebuild it before validation.
9. Commit the draft transaction only in the dispatch preparation checkout. Before
   publishing READY, run existing validate_dispatch_content with
   ValidateRequiredSkills; run gpt_dispatch_write_scope on the full intended
   parent-to-draft range; run execution_readiness on the actual intended executor
   checkout with the construction inputs below. All checks must pass. A failed
   proof leaves the draft unpublished; coordinator repairs belong here.
   Thin-intent actions must exist in the exact-base policy vocabulary before
   acquisition. Put descriptive work labels in the goal/priorities, not in the
   action list. The existing Planner bootstrap check enforces this in both
   construction and acquisition; an unknown action must not strand a new lock.
10. Publish only the allowed dispatch controls and declared ingress, using an exact
    expected remote head. Reread the final remote pair and attachment as Git
    objects; verify final input blob, pair fields, parent/base and declared ingress
    identities. Verify no undeclared attachment or forbidden owner delta.
    The executor and supervisor must not concurrently fetch/pull or update refs
    in the same checkout. A read-only supervisor observes remote heads without
    changing shared FETCH_HEAD; coordination does not alter preflight STOP rules.
11. Repeat the existing readiness/construction checks against the intended
    execution checkout and exact published objects before executor handoff. If
    main, runtime, checkout or control identity moved, hold handoff and rebuild a
    lawful transaction. Codex acquisition preflight remains the absolute execution
    gate and preserves STOP semantics; it never repairs coordinator errors.

## Construction check through existing readiness tooling

Use the executor checkout as `--repo` and pass its literal root, target repository
and exact main base. Draft/published-object runtime copies are read-only inputs.

```powershell
python tools/execution_readiness.py --repo <executor-root> --checkout <executor-root> --target-repo WCDAI-0319/002_TW_Stock --base <exact-main> --phase pre-ready --dispatch-input <input-copy> --dispatch-state <state-copy> --dispatch-ingress <ingress-copy>
```

Omit dispatch-ingress only for a lawful task with no attachment. This extends the
existing readiness seam; it creates no lock, controller or second checker. Scope
truth still requires semantic review of the intended owner delta. The existing
write-scope guard checks the entire draft commit range separately.

## Thin intent shape

Keep the existing contiguous identity/authority/runtime header and READY pair
hash. Add only `intent_schema: EXECUTION_INTENT_V1`; input body has exactly one
fenced `execution-intent` object with this shape:

```json
{
  "goal": "Task-specific outcome",
  "priorities": ["Task-specific preference"],
  "hard_boundaries": ["Task-specific forbidden action or boundary"],
  "acceptance": ["Observable completion criterion"],
  "reserved_decisions": ["Exact reserved action class"],
  "authority_envelope": {"paths": ["bounded/domain/**"], "actions": []},
  "dynamic_branches": {}
}
```

Dynamic branch entries bind class-specific paths/actions/task_type; they authorize
a class, not concrete future Candidate IDs. The compiler still derives exact
units/scopes before execution and cannot widen hard boundaries, acceptance or
reserved decisions. Selected whole-task LEVEL/native executor identity remains a
pre-lock configuration contract; per-unit recommendations are generated later.
An unaccepted Planner migration does not activate its own execution semantics.
After a matching terminal ACK, retire transport through the existing native
procedure. The terminal manifest becomes the single plan owner; Git retains
the input, original lock, plan publications and consumed authorization evidence.
Archived receipts remain historical evidence, never successor authority.

An already RUNNING task uses the original activity/plan transaction and immutable
Input. A consumed exact pre-plan repair is historical source evidence after the
first plan: subsequent committed changes must fit that published plan and retain
physical/index/source identity. It is not a standing repair grant. For a genuine
zero-effect compilation failure, use the single pre-plan BLOCKED predicate owned
by WORKSPACE_POLICY and job_controller; existing finalization, exact-source CI,
matching ACK and release still apply. This does not authorize cancellation by
fabricating BLOCKED, grant replay or another READY.

## Reserved decision receipts

This procedure consumes WORKSPACE_POLICY's reserved-action rule; it grants no
new action, lifecycle state, controller or approval owner.

1. At the real user gate, bind one exact proposal with `task_id`,
   `pending_decision_id`, `input_blob`, `base_commit`, `action`, `target`,
   `expected_current_identity` and `proposed_identity`. Use the existing activity
   helper's `-Action PENDING -PendingDecisionPath <request.json>` to preserve it
   as `pending_decision_b64` in CODEX_JOB_STATE. That validation approves nothing.
   A legacy PENDING record without this binding cannot authorize a reserved action.
2. The coordinator publishes the separate decision at
   `DATA/Download/<task_id>/reserved-decision-<pending_decision_id>.json`.
   It binds the exact proposal, `schema_version: 1`, `decision: APPROVE` or DENY,
   `request_sha256` (sorted compact UTF-8 JSON), `pending_dispatch_commit`, and
   `user_authority_evidence` path/raw SHA256. Its commit directly follows the
   matching durable PENDING proposal; publish only this task's receipt, its user
   evidence and any same-lock activity transition. A new decision needs a fresh
   pending identity. Executor-local files and Git author names are not approval.
3. User evidence is coordinator-published task ingress JSON with the exact
   proposal fields, `kind: USER_EXPLICIT_RESERVED_DECISION`, decision and
   `original_user_message`. Preserve the explicit task/decision/action/target/
   current/proposed identity context in that user decision. Generic continuation
   text cannot substitute. The executor may consume this evidence but may never
   construct an approving receipt or reframe continuation as user approval.
4. Continue retains the pending proposal and restores activity only. Immediately
   before a reserved operation run
   `python tools/job_controller.py validate-reserved-action --repo <checkout> --request <request.json>`.
   This read-only gate fetches the remote control pair, validates the receipt's
   pending ancestry and user evidence, and rereads the exact live ref/path identity.
   PASS permits only the named operation inside existing task authority; execute
   with its atomic expected-current identity guard. STOP leaves reserved targets
   intact while lawful diagnostics may continue. Do not cache or infer PASS.

## Common failures and prevention

| Failure | Prevention before READY/handoff |
| --- | --- |
| MISS_MODEL / native model or effort mismatch | Resolve the selected LEVEL and check fresh native metadata from the original executor's journal. |
| Missing/mismatched executor_thread_id or execution_checkout | Bind literal identity to both files; verify the actual checkout and origin. |
| Reopen/transition authorization missing or not task-bound | Verify exact USER_AUTHORIZED metadata in the declared Git ingress and both files. |
| Missing/irrelevant/duplicate Skills | Derive from exact-base class and owner scope, then run existing selection validation. |
| Missing or untruthful scope_paths | Classify intended changed owners before selection; reconcile the actual delta. |
| Metadata after a blank line or heading | Keep the complete metadata header contiguous; reject displaced fields before publication. |
| Pair mismatch / stale input blob | Finalize input first, bind its Git blob, then reread both committed objects. |
| Stale base / moved main | Fetch, compare exact main and repeat readiness immediately before handoff. |
| Active task / occupied lock | Preserve the current lock; use same-task activity recovery, never a replacement READY. |
| Wrong mode / Job / 2026 state | Derive from canonical authorization, terminal pointer and task-bound grant; retain reserved gates. |
| Write-scope violation / undeclared ingress | Run existing full-range dispatch write-scope guard and verify declared attachment identities. |
| Dirty/wrong execution checkout | Run readiness on the actual executor root; coordinator resolves preparation errors before publication. |

Artifact ownership and reference discipline follow WORKSPACE_POLICY's Single
Canonical Artifact Rule. Other recovery documents point here instead of copying
this build procedure or failure table.
