# GOV77R — Job Contract and Deferred Review

**Task:** `GOV77R-WORKFLOW-JOB-CONTRACT-AND-DEFERRED-REVIEW-20260919`
**Terminal status:** `GOV77R_WORKFLOW_JOB_CONTRACT_AND_DEFERRED_REVIEW_COMPLETE`

## Delivered workflow correction

- `CENTRAL/ACTIVE_JOB_CONTRACT.json` is the pointer-based Job2 Decision Envelope: authority pointers, frozen boundaries, autonomous decisions, reserved-user decisions, soft checkpoints, closure criteria, and provenance.
- Internal tasks inherit that exact Contract reference. Task boundaries are traceability units, not user gates.
- Material Job launch is `wayfinder -> grill-with-docs -> to-questionnaire -> user answers -> to-spec -> freeze Contract -> READY/RUNNING`; it batches foreseeable decisions rather than creating a ticket-per-session cadence.
- Architecture cadence is durable/coalesced `ARCH_REVIEW_DUE`: it does not block authorized in-envelope work or interrupt ACTIVE execution; a successful review resets it.
- `PENDING` is restricted to exact outside-envelope or reserved-user decisions. Repairable in-envelope failures continue autonomously.
- Completed-Job drill-down is evidence-only unless it ends with an explicit revision/reopen candidate for the user.

## Verification

Focused router regression, lifecycle/router/terminal regression, ownership audit, rule audit, hygiene, model-version/cutover audits, `git diff --check`, and exact-SHA governance CI are required before terminal ACK.

## Rule audit

Semantic Conflicts: 0; Logic Conflicts: 0; AGENTS Conflicts: 0; WORKSPACE_POLICY Conflicts: 0; README Responsibility Violations: 0; Rule/Authority Duplications: 0; Responsibility Overlaps: 0; Legacy Residues: 0; Wrong-location Artifacts: 0; Version/Generation Conflicts: 0; Dead/Stale References: 0; Missing Registrations/Documentation: 0; Orphan/Redundant Artifacts: 0; Unexpected Conflicts: 0; Repairs Applied: 1; User Decisions Required: 0; Total Unresolved: 0; Status: PASS.

## Next job

The substantive Job2 gate remains the user selection or revision of one canonical formal G-release predicate; this governance change authorizes no Block B-G work.
