# GOV76B — Architecture-Review State Reset Fix

**Task:** `GOV76B-ARCHITECTURE-REVIEW-STATE-RESET-FIX-20260919`
**Terminal status:** `GOV76B_ARCHITECTURE_REVIEW_STATE_RESET_FIX_COMPLETE`

## Architecture findings

This was a lifecycle implementation defect, not a new architecture redesign. `tools/finalize_dispatch.ps1` coerced the multiline remote RUNNING state to a scalar before line-anchored metadata parsing. That lost `skill_route_class`, so the routed terminal-transition block was silently skipped and GOV76A left `CENTRAL/ARCHITECTURE_REVIEW_STATE.json` at its null baseline.

The finalizer now preserves the remote state as line-oriented input. When routing lifecycle files are present for a task with `task_class`, it fails closed if `skill_route_class` or `resolved_skill_chain` is absent, or if the recorded route class differs from the dispatch task class. A routed `architecture_review` COMPLETE therefore executes the existing router transition, stages the reset state, and performs the existing SHA-bind transaction. A replay while the dispatch is still RUNNING recognizes an already bound review task and does not produce another binding commit.

The SHA field records the immutable terminal-evidence checkpoint; the following state-binding commit necessarily has a distinct Git object ID, because embedding that commit's own hash in its content would change the hash. The recorded checkpoint is verified as an ancestor of the final acknowledged main SHA.

## Change scope

- `tools/finalize_dispatch.ps1`: preserve multiline RUNNING metadata and fail closed for incomplete/mismatched routed metadata.
- `tests/test_terminal_workflow_reliability.py`: isolated bare-remote finalizer regression covering multiline route parsing, reset, SHA binding, terminal ACK completion, and missing-route failure.
- `tests/test_skill_router_architecture_review.py`: verifies a fresh ordinary task no longer receives `unreviewed_baseline` after a completed review reset.
- `HISTORY/backup/2026-09-19T11-45-47+08-00-gov76b-architecture-review-state-reset-fix/`: scoped pre-change backup and manifest.

No model, data, research, G-release predicate, source, 2026 outcome, or cadence-policy semantics changed.

## Verification

| Check | Result |
| --- | --- |
| Red regression | PASS — pre-fix integration test reproduced skipped reset and absent fail-closed metadata handling. |
| Focused finalizer/router/terminal regressions | PASS — 23 tests. |
| Executor lifecycle regression | PASS — `tools/test_executor_lifecycle.ps1`. |
| Repository ownership audit | PASS — no violations. |
| Rule audit / workspace hygiene / `git diff --check` | PASS — scoped governed inventory is clean; only task-owned changes and expected ignored caches are present. |
| Exact final main SHA `governance.yml` | Required before terminal ACK. |

## Code review

**Standards:** PASS. The change is narrow, preserves existing finalizer ordering, uses the existing metadata and router seams, and adds an isolated real-Git regression rather than mocking the parsing path.

**Spec:** PASS. It fixes the scalar-coercion root cause, fails closed on missing routed metadata, retains idempotent router behavior, and lets this task's terminal lifecycle reset the stale baseline without a manual state edit.

## Rule audit

| Category | Count |
| --- | ---: |
| Semantic Conflicts | 0 |
| Logic Conflicts | 0 |
| AGENTS Conflicts | 0 |
| WORKSPACE_POLICY Conflicts | 0 |
| README Responsibility Violations | 0 |
| Rule/Authority Duplications | 0 |
| Responsibility Overlaps | 0 |
| Legacy Residues | 0 |
| Wrong-location Artifacts | 0 |
| Version/Generation Conflicts | 0 |
| Dead/Stale References | 0 |
| Missing Registrations/Documentation | 0 |
| Orphan/Redundant Artifacts | 0 |
| Unexpected Conflicts | 0 |
| Repairs Applied | 1 |
| User Decisions Required | 0 |
| Total Unresolved | 0 |
| Status | PASS |

## Next-job plan

Resume `GOV77R-WORKFLOW-JOB-CONTRACT-AND-DEFERRED-REVIEW-20260919` from the new main HEAD after this repair/reset terminalizes. No new design decision is needed; GOV77R remains the separately authorized task that changes cadence hard-blocking to deferred DUE behavior.
