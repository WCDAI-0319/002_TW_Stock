# Codex Input

Status: READY

## Task

`JOB_1_ACTIVE_MODEL_PARAMETER_GENERATION_AUDIT_FIRST_20260909`

## User Direction

Before any further Monster50 reconciliation, source acquisition, model implementation, or Job 1 continuation, FIRST audit the active/current model for stale-generation contamination at the PARAMETER and RULE level.

The trigger is the discovered Monster50 error: legacy D20 Type1 / taxonomy / industry-multiplier lineage was treated as a blocking prerequisite even though Run One current-model evidence says the rebuilt current Monster50 generation is D31/D36 + D42/D43 + D44 + D69 + D72 and the D20 taxonomy/multiplier lineage is historical-only unless a direct current dependency proves otherwise.

This same class of error may exist elsewhere. The first action is therefore a complete active-model parameter/rule generation audit, not additional Monster50 source work.

Run One remains READ ONLY.

## FIRST AND ONLY PHASE BEFORE REPORT — Active Model Parameter / Rule Generation Audit

Audit every parameter, threshold, formula, state definition, dependency, gate, source requirement, overlay, permission rule, and inherited invariant that is currently represented as active or blocking in Run Two.

At minimum cover:

- Monster50
- Rapid20
- G / TW-G / Market Safety
- Crash State / M10
- Crash Permission
- Recovery
- M / Allocation
- I
- Sizing
- Execution
- Select / Entry
- Profit / Exit / Failure overlays
- benchmark / evaluation contracts
- source/PIT prerequisite gates
- current module contracts and active model pointers

For EACH active parameter/rule/dependency, trace its generation/provenance to the latest available model generation and classify it as exactly one of:

- `CURRENT_REQUIRED`
- `CURRENT_OPTIONAL`
- `LEGACY_ONLY`
- `SUPERSEDED_BY_LATER_MODEL`
- `SUPERSEDED_BY_USER`
- `DIAGNOSTIC_ONLY`
- `UNRESOLVED`

The audit must explicitly answer:

1. Is this parameter/rule actually part of the latest current generation?
2. If inherited from Run One, what is the latest authority/candidate/version that supports it?
3. Is there a later model generation that replaced it?
4. Did a later explicit user decision supersede it?
5. Is historical lineage being incorrectly used as a current blocker, parameter, source prerequisite, or hard constraint?
6. Does any current module depend on a legacy field only because an older reconstruction path did?
7. Are there stale numeric thresholds, taxonomies, multipliers, state bands, weights, exit rules, or source assumptions that survived a later model rewrite?

Do not limit this to named high-level modules. Inspect the active authority files, model pointers, module contracts, source/PIT gap maps, Job 0/1 conclusions, current code gates, and inherited Run One references sufficiently to detect stale-generation contamination.

## Required Deliverable Before Any Further Work

Produce:

`RESULTS/ACTIVE_MODEL_PARAMETER_GENERATION_AUDIT.md`

It must contain at minimum:

- complete audit scope
- parameter/rule inventory by module
- provenance / latest-generation evidence
- classification for each item
- confirmed current items
- suspected/confirmed stale legacy items
- false blockers caused by stale generations
- stale parameters still embedded in current authority/code/gates
- unresolved provenance items
- exact recommended repairs, but DO NOT apply model-semantic repairs yet unless needed only to make the audit itself accurate

Also produce a concise user-facing conclusion section with:

- `NO_STALE_GENERATION_CONTAMINATION_FOUND`, or
- `STALE_GENERATION_CONTAMINATION_FOUND`

If contamination is found, list severity and affected modules.

## STOP / REPORT GATE

After the parameter/rule generation audit is complete:

1. update `CENTRAL/CURRENT_STATUS.md`, `CENTRAL/HANDOFF.md`, and `CENTRAL/CODEX_JOB_STATE.md` to show the audit result;
2. checkpoint/push if required by governance;
3. STOP and wait for user review/decision;
4. do NOT proceed automatically into Monster50 dependency repair, source acquisition, model implementation, or Job 2.

The user explicitly requested: first inspect whether all model parameters contain old-generation problems, then report back.

## Hard Constraints

- Do not use 2026 strategy outcomes.
- Do not mutate Run One.
- Do not tune or optimize parameters.
- Do not acquire large new datasets.
- Do not silently repair or redefine the active model before reporting the audit.
- Do not treat historical lineage as current authority without direct latest-generation evidence.
- Latest explicit user-approved/current model authority wins when generations conflict unless formally reopened.
- Preserve all legacy evidence for traceability; classification is not deletion.

## Evidence Roots

- `RUN_TWO_ROOT = TW_Stock`, write allowed
- `RUN_ONE_EVIDENCE_ROOT = C:\Users\User\Desktop\OPEN_AI\飆股`, read only
