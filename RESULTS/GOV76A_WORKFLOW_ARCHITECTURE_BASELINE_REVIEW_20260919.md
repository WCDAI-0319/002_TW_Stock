# GOV76A — Workflow Architecture Baseline Review

**Task:** `GOV76A-WORKFLOW-ARCHITECTURE-BASELINE-REVIEW-20260919`
**Scope:** Read-only workflow/control-plane review at main `4a12fb0ccdb37ff892cacf0f15a330235df9f43c`
**Result:** `GOV76A_WORKFLOW_ARCHITECTURE_BASELINE_REVIEW_COMPLETE`

## Review boundary and evidence

This review used the required incremental path: `README.md`, `CENTRAL/CURRENT_STATUS.md`, `CENTRAL/ROADMAP.md`, `CENTRAL/WORKSPACE_POLICY.md`, the GOV76R routing/state owners, and only the router, preflight, finalizer, and focused tests needed to assess their workflow effect. It did not inspect 2026 outcomes or alter model, data, research, G, or Job2 truth.

The six ROADMAP Jobs are the intended mainline units. Current Job2 remains at the separate user G-release decision gate; this review neither selects a gate nor authorizes Blocks B–G.

## Architecture findings

| Finding | Severity / impact | Evidence and assessment |
| --- | --- | --- |
| The architecture-review trigger is a hard launch blocker, not a deferred review signal. | **High — artificial human gate and avoidable stopped work.** When `evaluate_architecture_gate` returns a reason, `do_job_preflight.ps1` stops before the RUNNING lock. A new review dispatch is then required before an otherwise authorized task can launch. This is stricter than the ROADMAP's explicit user gates at cross-Job transitions and can halt an active mainline for elapsed time, a 50th task, or a phase change rather than a substantive decision. | `tools/skill_router.py` evaluates `calendar_age`, prospective `dispatch_count`, and `roadmap_phase`; `tools/do_job_preflight.ps1` turns any reason into `STOP`. Focused tests explicitly assert that a phase transition blocks work. The safety intent is sound, but the placement is not. |
| The router is a useful deep module, but its trigger policy has an authority-overlap seam with the ROADMAP. | **High — Job boundary semantics become partly encoded in tooling.** `CENTRAL/SKILL_ROUTING_POLICY.json` correctly keeps skill selection HOW-only, and the router's single interface resolves deterministic chains with project-local precedence. Its `roadmap_phase` trigger, however, makes an internal tool independently govern when a new ROADMAP Job may begin. The ROADMAP already owns the mainline sequence and explicit cross-Job user decision. | The deletion test supports retaining the router: deleting it would scatter skill resolution, validation, and terminal state transitions across preflight/finalization callers. The corrective change should narrow the router's interface to route/record/mark-DUE, not create a second Job launch authority. |
| Job, execution task, and user-decision semantics are not represented as distinct enough concepts. | **High — unnecessary micro-gates and context/recovery cost.** `mainline_job` is valuable provenance and stable ROADMAP validation, while fine-grained task IDs are valuable traceability. They should not mean that every task is a human gate. Today, a task-class trigger can force a new review task even when the active Job's foreseeable choices have already been approved. | ROADMAP defines six sequential Jobs and cross-Job user decisions; WORKSPACE_POLICY already says `PENDING` is only for a genuine user decision/input and that ACTIVE work continues through ordinary checkpoints. The preflight hard stop circumvents that intent without formally being PENDING. |
| No active Job Contract / Decision Envelope concentrates approved scope, choices, and escalation rules for internal tasks. | **High — repeated recovery and duplicated HOW instructions.** Callers must reconstruct what is authorized from ROADMAP, status, dispatch prose, and prior results. A small Job-level interface would let internal task dispatches inherit the active Job's frozen purpose, permitted evidence, known exclusions, decision owners, and terminal/drift checks. | This is a locality problem: knowledge currently spreads across task inputs and recovery reads. A single active Decision Envelope would be a deep module if its interface is a concise inherited pointer plus an explicit out-of-envelope escalation rule; it must not duplicate canonical model/data authority. |
| The planning chain can support a Job launch preflight, but should run once per material Job decision rather than impose one-ticket-per-session cadence. | **Medium — planning value is available without serial friction.** The installed `wayfinder`, `grill-with-docs`, `to-questionnaire`, and `to-spec` skills can turn a proposed Job into an evidence-backed user decision, then a reusable Job Contract. Their output should be a launch package before RUNNING, not a compulsory user round-trip for every internal execution task. | The router already classifies generic skills as HOW-only. Keeping that separation means planning skills inform a user-approved Job Contract without changing the six-job ROADMAP or inventing task-level mainline units. |
| PENDING/INTERRUPTED semantics are sound in policy but need an operational alignment rule. | **Medium — lifecycle rules can be bypassed by a preflight-shaped gate.** A hard review trigger makes an operator obtain another dispatch instead of continuing an authorized task. That is neither a genuine PENDING decision nor an external dependency. | Preserve PENDING only for a decision outside the active Decision Envelope. Preserve INTERRUPTED only for the existing genuine external/session/recoverable-blocker cases. A DUE marker is recorded and assessed at a natural task/Job boundary; it does not manufacture either lifecycle state. |
| Review cadence should be a soft checkpoint: code-review plus a thin Job-level drift check is sufficient for normal execution. | **Medium — retains safety with lower interruption cost.** Code review checks the change itself; a compact drift check can compare an internal task against the active Job Contract, authority pointers, exclusions, and unresolved decisions. Neither requires reopening planning unless it detects a real scope/authority conflict. | This creates leverage: the same compact check serves each internal task, while the full planning chain is reserved for Job launch or a genuine envelope breach. |
| Frozen completed Jobs need an explicit evidence-only drill-down mode. | **Medium — avoids false reopen and loss of useful investigation.** A side investigation can add provenance, reconciliation, or diagnostics after a Job conclusion provided it cites that conclusion, does not rewrite its frozen authority, and cannot promote a new decision. | The current JOB2A3 reconciliation shows the value of targeted evidence work. A drill-down must remain a separately scoped task; any change to a frozen Job conclusion, recommended final, or current authority requires an explicit authorized reopen/revision decision. |
| Fine-grained task IDs have a low storage cost but their current interpretation causes disproportionate context cost. | **Medium — preserve traceability, remove micro-gates.** Unique task IDs permit durable locks, idempotent terminalization, and audit links. The costly part is repeated human recovery, duplicated dispatch HOW, and review tasks forced solely by cadence. | Retain task IDs and terminal records; aggregate them under one Job Contract and turn cadence signals into DUE markers. This reduces repeated context transfer without losing provenance. |

### Explicit assessment: current hard-blocking architecture-review trigger

The trigger should **not** remain a RUNNING-launch blocker. It correctly detects three useful review signals, but its current placement converts each signal into a prerequisite dispatch and can block a legitimate internal task before work begins. It should become a durable **DUE** marker recorded by the router and evaluated at a natural task boundary or the next Job-launch package. A real conflict discovered by the thin drift check remains fail-closed; ordinary age/count/phase cadence alone does not.

### Explicit assessment: Job vs Task vs User Gate

- **Job:** one of the six ROADMAP mainline units, with its own user-approved launch/closure decisions and a reusable active Contract.
- **Task:** a fine-grained, traceable execution unit inside one active Job. It inherits the Contract and can acquire RUNNING without a new human approval when it stays in the envelope.
- **User Gate:** an explicit choice at Job launch/closure or a decision genuinely outside the envelope. It is the only normal cause for `PENDING`.

This preserves the ROADMAP's mainline authority while retaining task-level locks and evidence. Skill routing stays a HOW selection mechanism inside a task; it must not create another mainline Job boundary.

### Explicit assessment: Job Decision Envelope / launch preflight

A Job Decision Envelope is needed. Its narrow interface should contain: the Roadmap Job identity and approved goal; authoritative pointers and frozen conclusions; permitted work/evidence; prohibited work and holdouts; known decisions already made; decisions reserved for the user; escalation criteria; and the expected soft drift/closure checks. It should reference canonical owners rather than copy their facts.

At a material Job launch, `wayfinder -> grill-with-docs -> to-questionnaire -> user answers -> to-spec` can produce that envelope and resolve foreseeable choices before RUNNING. Internal tasks then cite and inherit it. An out-of-envelope decision is escalated to the user; no routine task requires the full planning chain.

### Explicit assessment: drill-down after Job completion

Allow a side drill-down only as an evidence/provenance task tied to a completed Job's immutable conclusion. It may add a bounded report or reconcile evidence, but must not silently alter the frozen Job result, current authority, recommendation, or mainline gate. A finding that would change any of those is a separate user-visible revision/reopen decision. This provides a clean seam between historical investigation and mainline authority.

## Next-job plan

**Recommended bounded governance task:** `GOV77R-WORKFLOW-JOB-CONTRACT-AND-DEFERRED-REVIEW-20260919` (recommendation only; separate user-authorized dispatch required).

1. Keep `CENTRAL/SKILL_ROUTING_POLICY.json` and its deterministic project-local-precedence resolution where sound. Do not change its HOW-only role or model/data/research truth.
2. Replace the architecture-review hard preflight block with a durable DUE marker for the existing age/count/phase signals. Evaluate and record it at natural task/Job boundaries; a real authority or scope conflict found by drift checking still fails closed.
3. Define the Job-launch planning route `wayfinder -> grill-with-docs -> to-questionnaire -> user answers -> to-spec`, explicitly as a material Job launch workflow rather than a one-ticket-per-session cadence.
4. Establish one active, pointer-based Job Contract / Decision Envelope for the authorized Job. Internal task inputs inherit it and state only their bounded delta.
5. Narrow `PENDING` to an explicit decision outside that envelope; retain current `INTERRUPTED` constraints for genuine external/session/recoverable blockers only.
6. Retain fine-grained execution task IDs, RUNNING locks, terminal evidence, and state idempotence for provenance, without treating task transitions as human gates.
7. Define evidence-only side drill-down tasks for completed Jobs, including their no-reopen/no-current-authority-mutation rule and the explicit user revision path when findings would change a frozen conclusion.
8. Make code-review plus a thin Job-level drift check the normal soft checkpoint. Add focused lifecycle/router tests for DUE recording, in-envelope continuation, out-of-envelope PENDING, and frozen-Job drill-down boundaries.

The task should remain governance-only, preserve the six ROADMAP Jobs, and leave the current Job2 formal G-release decision untouched.

## Verification

| Check | Result |
| --- | --- |
| Incremental review scope | PASS — only workflow/control-plane authorities, implementation, and focused tests were read. |
| 2026/model/data/research mutation | PASS — none performed. |
| Focused router/lifecycle regression | PASS — `tests.test_skill_router_architecture_review`: 14/14. |
| Repository ownership audit | PASS — `python tools/repository_ownership_audit.py .` returned no violations. |
| Rule audit | PASS — report counts recorded below; no canonical authority conflict found in the scoped inventory. |
| Workspace hygiene | OK — only this task report is untracked; ignored caches are expected, `DATA/Download` has zero files, and `tmp/pdfs` is empty. No cleanup was performed. |
| `git diff --check` | PASS. |
| Exact final main SHA `governance.yml` | Required before terminal ACK. |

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
| Repairs Applied | 0 |
| User Decisions Required | 1 — authorize GOV77R if the recommended workflow correction is desired. |
| Total Unresolved | 0 |
| Status | PASS |

## Workspace hygiene

Expected outcome: `OK` when the only tracked task artifact is this completed report and the finalizer-owned architecture-review state transition. No cleanup action is authorized or needed.
