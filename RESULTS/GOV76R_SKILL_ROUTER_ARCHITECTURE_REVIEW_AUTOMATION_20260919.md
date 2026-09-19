# GOV76R — Skill Router and Architecture-Review Automation

**Task:** `GOV76R-SKILL-ROUTER-ARCHITECTURE-REVIEW-AUTOMATION-20260919`
**Terminal status:** `GOV76R_SKILL_ROUTER_ARCHITECTURE_REVIEW_AUTOMATION_COMPLETE`

## Canonical ownership

- `CENTRAL/SKILL_ROUTING_POLICY.json` owns the explicit task-class routing contract.
- `CENTRAL/ARCHITECTURE_REVIEW_STATE.json` owns the deterministic review baseline and unique task-id counter.
- `tools/skill_router.py` is the single resolver/trigger/terminal-transition implementation.
- `tools/do_job_preflight.ps1` resolves and records the chain before publishing RUNNING; `tools/finalize_dispatch.ps1` persists terminal count/reset state.

## Routing contract

| Explicit `task_class` | Resolved baseline |
| --- | --- |
| `bug` | `diagnosing-bugs -> tdd -> implement -> code-review` |
| `code_workflow` | `implement -> tdd -> code-review` |
| `architecture_decision` | `grill-with-docs -> to-spec` |
| `large_feature` | `grill-with-docs -> to-spec -> to-tickets -> implement -> tdd -> code-review` |
| `research_data` | project `SKILLS/research` and `SKILLS/data` first; no conflicting generic replacement |
| `documentation` | no forced TDD chain |
| `architecture_review` | read-only `improve-codebase-architecture` |

`skill_route_override` selects another declared class and `additional_skills` appends exact references. `use_skills` remains the project-local ordered list. Exact project-local names win over global names, every selected reference is checked, and a missing skill fails preflight rather than being substituted.

The resolved chain and task class are recorded in the durable RUNNING control state as `resolved_skill_chain` and `skill_route_class`.

## Architecture-review automation

Preflight evaluates one prospective unique READY-to-RUNNING lock against all three deterministic conditions:

- seven or more calendar days since a completed review;
- the prospective 50th qualifying unique task id since review; and
- a changed stable `mainline_job` identity whose matching `CENTRAL/ROADMAP.md` `## Job N` heading is verified.

Any simultaneous reasons produce one required review, not multiple jobs. A review task alone may pass a triggered gate. Successful review terminalization resets the date/count/phase baseline and excludes the review itself from the fresh count; all other terminal outcomes record a task id at most once. The review result must contain **Architecture findings** and **Next-job plan**. It is review-only: it cannot automatically refactor, and each suggested repair remains a separately authorized future dispatch.

The new state is intentionally unreviewed at deployment. Therefore the next new task must declare an explicit task class; a non-review task will fail closed until one architecture-review task completes. JOB2's G-release decision gate remains unchanged.

## Boundaries

No model formula, G-release predicate, data trust state, research outcome, 2026 result, main/dispatch ownership boundary, or terminal exact-SHA requirement changed. Existing repository skills remain primary for research/data and all generic skills are reusable HOW modules only.

## Verification

- Focused routing/architecture/preflight tests: 14/14 passed.
- Dispatch running-lock, terminal-workflow, dispatch-content, and write-scope regressions: 30/30 passed; executor lifecycle script passed.
- Dispatch payload/lifecycle regression: 16/16 passed.
- Full relevant governance suite: 65/65 passed.
- `model_version_audit.py --mode governance` and `--mode cutover`: `CUTOVER`; candidate reference audit: `PASS`.
- Repository ownership audit: `PASS`; `git diff --check`: clean.
- The scoped pre-change backup is `HISTORY/backup/2026-09-19T10-27-17+08-00-gov76r-skill-router-architecture-review-automation/`.

## Rule audit

| Check | Count |
| --- | ---: |
| Semantic Conflicts / Logic Conflicts / AGENTS Conflicts / WORKSPACE_POLICY Conflicts | 0 / 0 / 0 / 0 |
| README Responsibility Violations / Rule-Authority Duplications / Responsibility Overlaps | 0 / 0 / 0 |
| Legacy Residues / Wrong-location Artifacts / Version-Generation Conflicts | 0 / 0 / 0 |
| Dead-Stale References / Missing Registrations-Documentation / Orphan-Redundant Artifacts | 0 / 0 / 0 |
| Unexpected Conflicts / User Decisions Required | 0 / 0 |
| Repairs Applied / Total Unresolved | 1 / 0 |

The governed top-level inventory, CENTRAL allow-list, routing/state references, and empty main-side transient ingress were re-scanned. **Status: PASS.**

## Result

`GOV76R_SKILL_ROUTER_ARCHITECTURE_REVIEW_AUTOMATION_COMPLETE`
