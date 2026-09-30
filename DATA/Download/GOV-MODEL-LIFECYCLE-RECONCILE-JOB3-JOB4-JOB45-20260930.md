status: USER_AUTHORIZED_REOPEN
task_id: GOV-MODEL-LIFECYCLE-RECONCILE-JOB3-JOB4-JOB45-20260930
authority_mode: GOVERNANCE_REOPEN
reopen_job: JOB4_5
mainline_job: JOB4_5
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
dispatch_base_commit: 58cc61e26c8f19de376386d1bb0d6c5d850c2dcc

# Authorized objective

Repair the model-version lifecycle omission. Starting from the last correctly registered Module Versions in MODEL/LATEST_MODEL.md, reconstruct and register the material model-version and Candidate formation history from Job3 through Job4 and Job4.5. Do not rerun strategy research and do not change prior research conclusions.

## Critical chronology rule

Reconstruct chronology from actual durable authority and commit ancestry, not task names or Roadmap-number sorting.

The Job4/Job4.5 boundary is non-monotonic in task naming: there were Job4.5-named attempts/transition work and subsequent Job4 GOVERNANCE_REOPEN work before the later formal Job4 -> Job4.5 transition. Determine each event's effective phase from the contemporaneous MAINLINE_AUTHORIZATION, ACTIVE_JOB_CONTRACT, dispatch state, terminal result/manifest and commit order.

Rules:
- A pre-lock/STOP/failed transition attempt that created no canonical model Candidate is not a model-version event.
- A Job4.5-named task executed while canonical authority remained Job4 is classified by effective authority, not by its prefix.
- If a real canonical phase moved forward and was later explicitly reopened to Job4, preserve the real chronological order; never reorder versions merely so all Job4 records precede Job4.5.
- The formal transition boundary is the actual authorized GOVERNANCE_TRANSITION activation, not a filename.
- When evidence conflicts, preserve the conflict and fail closed rather than inventing chronology.

## W0 — provenance timeline

Build a machine-readable chronology from the last registered Module V2 transaction forward using:
- git commit ancestry/timestamps,
- CENTRAL/MAINLINE_AUTHORIZATION.json authorization_history,
- historical ACTIVE_JOB_CONTRACT and dispatch/control states where required,
- terminal RESULTS and terminal manifests,
- CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json,
- exact decision records and source hashes.

Record for each material event: effective mainline job, task_id, authority_mode, commit/SHA, event type, candidate/baseline identity, affected module(s), evidence pointer, and disposition.

## W1 — Candidate formation inventory

Recover every material Candidate/version event after the registered V2 composition. Include an event when it formed a reproducible model alternative with a clear purpose or concrete benefit, became/changed a research baseline, became a finalist, or materially changed a still-live Candidate definition.

At minimum audit the lineage containing:
- completed Job3 incumbent FRONT_MIDDLE_BACK and its material allocation/lifecycle/conviction descendants,
- Job4 baseline V2 -> V3 -> V4 chain and the significant Select075 / capital-priority / repeat / G-conditioned tradeoff candidates,
- Job4.5 execution-abstraction finalists, A10_Q90_D10_ADV25, DSM/K/G interaction candidates, W2 conditional-K evidence, and the integrated K1/K3/Soft-K/repeat families where they meet Candidate criteria.

Do not infer candidate status from chat memory. Recover exact names/definitions/dispositions from repository evidence.
Do not register every diagnostic grid cell as a live Candidate. Rejected/diagnostic paths remain traceable evidence and should be represented as disposition/history only when material to lifecycle reconstruction.

## W2 — module ownership

Map each recovered event to the functional module owner(s): Select, Entry, Profit, Exit, G / Market Safety, Crash, Recovery, Allocation / M, Sizing, Portfolio / Execution.

Preserve module boundaries. A cross-module package may create synchronized snapshots across affected modules, but must not duplicate one Candidate as independent truth in unrelated modules. G-conditioned downstream policies do not silently become new G definitions.

## W3 — sequential Module Version reconstruction

Do not collapse Job3-Job4.5 history into one mega-version.

For each affected module, create sequential complete snapshots from its current V2 forward in actual chronological formation order. Each snapshot must:
- preserve the prior current/frozen definition unless an already-authorized historical decision changed it,
- carry forward still-valid Candidates,
- add/update/remove disposition for the event being reconstructed,
- include exact reproducible definition/parameters and evidence,
- declare effective reference dependencies,
- record event-time provenance separately from the 2026-09-30 reconciliation transaction,
- distinguish Candidate, research baseline, finalist, retained, rejected/superseded and Freeze/current accurately,
- never promote a research-only result to production Freeze.

If several module changes belong to one historical event, use one shared reconciliation transaction identity and consistent chronology.

## W4 — LATEST_MODEL

Update MODEL/LATEST_MODEL.md to point to the newest complete snapshot for every module after reconstruction. It must expose the real latest model-research state while preserving unambiguous current/frozen definitions.

The already-authorized Job4 research baseline V4 must be represented according to its actual authority: canonical research baseline / PIT-proxy research-only, not production Freeze unless durable evidence explicitly says otherwise.

## W5 — regression guard

Fix the root governance defect: current audits validate only the snapshots already pointed to by LATEST_MODEL and do not detect research Candidates that were never registered.

Add deterministic enforcement so future terminal model-research work cannot close with an unregistered Candidate/version event. Prefer extending the existing Validation/model-version governance rather than creating a parallel Candidate registry.

Required behavior:
- terminal model-research packages must explicitly bind model-version transaction(s) for formed Candidates/baseline changes, or assert with machine-checkable evidence that no model Candidate formed;
- audit/CI cross-checks those declarations against the module snapshots and LATEST_MODEL;
- unresolved Candidate formation -> MODEL omission fails closed;
- Candidate registration does not imply Freeze.

## W6 — validation

Run candidate-profile validation, model_version_audit, module dependency/reference audits, governance/rule audit, targeted tests for the new reverse-completeness guard, and exact-SHA CI.

No full strategy replay is required. Existing performance numbers and conclusions are reused by exact evidence/hash. Recompute only deterministic metadata/hashes needed for reconciliation.

## Scenario inventory

1. Historical Candidate/version reconstruction — PREAUTHORIZED_WITH_GUARDS.
   Scope: register already-formed durable research states from Job3/4/4.5.
   Guard: no new research conclusion, no parameter tuning, preserve exact evidence.
2. Chronology ambiguity — PREAUTHORIZED_WITH_GUARDS.
   Scope: resolve from durable authority/ancestry; if unresolved, record conflict and fail closed.
3. Module snapshot generation / LATEST pointer repair — PREAUTHORIZED_WITH_GUARDS.
   Scope: representation/lifecycle repair only; no new adoption.
4. Reverse-completeness audit/test repair — PREAUTHORIZED_WITH_GUARDS.
   Scope: governance enforcement needed to prevent recurrence.
5. Existing historical research-baseline decisions — PREAUTHORIZED only for faithful registration of decisions already durable in repo.
6. New research-baseline adoption, Freeze/production, Job transition, 2026 outcomes, hard-guard relaxation, new paid source/credential, unique-evidence deletion — RESERVED_USER_DECISION.

## Boundaries

- No new strategy research or parameter search.
- No 2026 strategy outcomes.
- No Job5/6.
- No new research-baseline adoption.
- No production Freeze/promotion.
- Do not alter existing performance evidence except to repair a demonstrable metadata/lineage defect with preserved before/after proof.
- Preserve V4 and all prior important research evidence.
- Do not implement the separate Capital Rotation/Sizing redesign in this task.

## Completion

Produce one reconciliation report plus machine manifest/timeline. Show:
- last registered version per module,
- every recovered material event in actual chronology,
- module/version assigned,
- Candidate disposition,
- latest snapshot after repair,
- any intentionally non-registered diagnostic and why,
- exact proof that Job3/4/4.5 important Candidates are no longer missing,
- regression test proving a future unregistered Candidate is rejected,
- exact pushed-SHA CI and matching terminal sync.
