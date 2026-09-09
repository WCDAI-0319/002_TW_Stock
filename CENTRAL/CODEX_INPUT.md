# Codex Input

Status: READY

## Task

`JOB_1_MONSTER50_FALSE_BLOCKER_REPAIR_AND_DIRECT_DEPENDENCY_MANIFEST_20260909`

## User Approval

User reviewed `RESULTS/ACTIVE_MODEL_PARAMETER_GENERATION_AUDIT.md` and approved the recommended narrow repair path.

## Objective

Repair only the confirmed stale-generation contamination affecting the CURRENT rebuilt Monster50 lane, then derive and validate the direct dependency manifest for the current generation before any model implementation.

The current rebuilt Monster50 generation to reconcile is:

- D31/D36 Select/Entry
- D42/D43 hold/profit exit
- D44 early-failure exit
- D69 repeated-loss permission overlay
- D72 weak-only company-memory exit overlay

Legacy D20 Type1 / taxonomy / semiconductor split / industry-multiplier lineage must NOT remain a current hard blocker unless direct dependency evidence from the rebuilt generation proves it is still required.

Run One remains READ ONLY.

## Required Work

1. Remove or reclassify confirmed false blockers caused by legacy D20 lineage from the active Monster50 gate and authority.
2. Preserve all legacy D20 evidence for traceability; mark it `LEGACY_ONLY` / `SUPERSEDED_BY_LATER_MODEL` as appropriate. Do not delete evidence.
3. Build an explicit, versioned CURRENT Monster50 direct-dependency manifest for the rebuilt D31/D36 generation and its D42/D43, D44, D69, D72 downstream overlays.
4. For each dependency specify:
   - owning component
   - exact input field / source requirement
   - decision-time / PIT requirement
   - upstream/downstream role
   - whether it is CURRENT_REQUIRED, CURRENT_OPTIONAL, LEGACY_ONLY, SUPERSEDED_BY_LATER_MODEL, SUPERSEDED_BY_USER, DIAGNOSTIC_ONLY, or UNRESOLVED
   - provenance / latest authority supporting it
5. Trace D31/D36 to the actual current source-generation inputs. Do not substitute D20 reconstruction requirements.
6. Trace D42/D43, D44, D69, and D72 likewise.
7. Re-evaluate monthly revenue publication/vintage and corporate-action requirements independently. Retain them only if direct current-generation dependency evidence supports them.
8. Replace or patch `CODE/monster50/prerequisite_gate.py` so the current gate is driven by the current direct-dependency manifest, not legacy D20 predicates.
9. Re-run the current Monster50 prerequisite/source gate using only genuine current-generation dependencies.
10. Update affected active authority for consistency, including as needed:
   - `MODEL/MODULE_CONTRACTS.md`
   - `CENTRAL/ROADMAP.md`
   - `CENTRAL/CURRENT_STATUS.md`
   - `CENTRAL/HANDOFF.md`
   - `CENTRAL/DECISION_LOG.md`
   - `CENTRAL/CODEX_JOB_STATE.md`
   - source/PIT gap map
   - Job 1 conclusion package
   - source catalog / manifest wording
11. Add a durable guard/rule so historical/superseded lineage cannot become a current blocker without direct latest-generation dependency evidence.
12. Run relevant rule/governance tests and deterministic checks.

## Required Deliverables

At minimum produce:

1. `RESULTS/JOB_1_CURRENT_MONSTER50_DEPENDENCY_RECONCILIATION.md`
2. a versioned current Monster50 dependency manifest in an appropriate MODEL/DATA location
3. corrected `RESULTS/JOB_1_MONSTER50_FIRST_CONCLUSION_PACKAGE.md`
4. corrected active gate/code and authority files
5. explicit sections listing:
   - removed false blockers
   - retained genuine blockers
   - unresolved current-generation dependencies
   - legacy evidence preserved for traceability
6. verification / rule-audit evidence

## Hard Constraints

- Do not tune or optimize Monster50 parameters.
- Do not run formal performance optimization/backtests merely to decide dependency ownership.
- Do not use 2026 strategy outcomes.
- Do not mutate Run One.
- Do not acquire large new datasets unless the corrected direct-dependency manifest proves they are genuinely required; if required, stop and request approval first.
- Do not silently invent a new taxonomy, multiplier, Select/Entry formula, or source rule.
- Do not advance to Job 2.
- Do not implement the full Monster50 trade model yet.

## Completion Gate

After repair and re-evaluation:

- If the corrected CURRENT Monster50 source gate is CLOSED, prepare `JOB_1_CURRENT_MONSTER50_IMPLEMENTATION_READY` and STOP for explicit user approval before implementation.
- If it remains BLOCKED, STOP with only the smallest genuine current-generation blocker set and concrete options.
- Do not continue automatically beyond that gate.

## Evidence Roots

- `RUN_TWO_ROOT = TW_Stock`, write allowed
- `RUN_ONE_EVIDENCE_ROOT = C:\Users\User\Desktop\OPEN_AI\飆股`, read only
