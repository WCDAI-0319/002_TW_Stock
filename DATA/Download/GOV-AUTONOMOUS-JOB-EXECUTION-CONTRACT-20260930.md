status: USER_AUTHORIZED_REOPEN
task_id: GOV-AUTONOMOUS-JOB-EXECUTION-CONTRACT-20260930
authority_mode: GOVERNANCE_REOPEN
reopen_job: JOB4_5
mainline_job: JOB4_5
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
dispatch_base_commit: c5ff3aed2138df194506a8946adcc24493f3528a

# User-authorized objective

Implement the repo-side governance and deterministic control contract required for Codex and OpenClaw to execute an authorized Job autonomously across multiple tasks. The user explicitly chose mode A: within one active Job, lawful preauthorized work continues automatically across task boundaries until the Job objective is satisfied, no productive in-envelope path remains, an external dependency requires waiting, or a reserved user decision is reached.

This is governance/control-plane work only. Do not run new strategy research, change the canonical Job4 V4 research baseline, adopt a Candidate, Freeze/promote production, open Job5/6, or access 2026 strategy outcomes.

# Design authority chain

Preserve one-way ownership:

CENTRAL/SPEC.md
  -> CENTRAL/ROADMAP.md
  -> CENTRAL/ACTIVE_JOB_CONTRACT.json
  -> CENTRAL/WORKSPACE_POLICY.md
  -> CENTRAL/SKILL_ROUTING_POLICY.json
  -> gpt-dispatch/CENTRAL/CODEX_INPUT.md
  -> gpt-dispatch/CENTRAL/CODEX_JOB_STATE.md

Supporting owners remain:
- CENTRAL/MAINLINE_AUTHORIZATION.json: cross-Job/user authority state.
- CENTRAL/CURRENT_STATUS.md: concise current status/next gate only.
- CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json: durable research conclusions and reopen conditions.
- CENTRAL/ARCHITECTURE_REVIEW_STATE.json: review cadence, not execution authority.

Do not create a second Job authority, OpenClaw strategy registry, or parallel KPI store.

# W0 — pre-check and architecture review

1. Read current SPEC, ROADMAP, ACTIVE_JOB_CONTRACT, WORKSPACE_POLICY, SKILL_ROUTING_POLICY, MAINLINE_AUTHORIZATION, CURRENT_STATUS, architecture-review state and current control pair.
2. Satisfy the already-due architecture review in this natural governance boundary, using minimal current evidence.
3. Build one authorization matrix before mutation.
4. Backup every governance/tooling file that will change.

# W1 — SPEC project-level autonomous principle

Add a concise project-level principle to CENTRAL/SPEC.md:

- An authorized Job is expected to execute autonomously inside its approved Decision Envelope.
- Internal task boundaries, deterministic failures, candidate elimination, implementation repair, CI retry, and bounded lawful experimentation are not user gates.
- Human interruption is reserved for explicit user-owned decisions or true non-actionable blockers.
- Autonomy never weakens PIT/source rules, risk guards, the 2026 seal, Freeze/production authority, or cross-Job gates.

Do not put task-specific retry logic or OpenClaw implementation details in SPEC.

# W2 — ROADMAP Job-vs-task continuation semantics

Make ROADMAP explicitly define:
- A Roadmap Job may contain multiple sequential execution tasks under one approved Job Contract.
- Task COMPLETE is not Job COMPLETE.
- When a task ends and an actionable preauthorized next path exists, the control plane may publish the next same-Job READY without new user approval.
- Same-Job continuation stops only at a Job completion condition, reserved user decision, evidence-backed exhaustion/no-actionable-path condition, or genuine external wait/blocker.
- Cross-Job transition remains explicit-user-only.
- A completed/terminal Job Contract cannot be silently reactivated by the autonomous supervisor.
- The current Job4.5 contract is terminal at a reserved research decision and must remain stopped after this governance migration.

Do not rewrite historical Job conclusions.

# W3 — ACTIVE_JOB_CONTRACT Autonomous Decision Envelope

Extend the contract schema/validator so future ACTIVE Job Contracts must contain a complete autonomous envelope. Enrich the current Job4.5 contract representation without changing its terminal research decision.

Required logical sections:

## objective_contract
At minimum:
- primary_objective / primary_kpi
- optimization_direction
- evaluation_scope/window
- benchmark or explicit none
- secondary_metrics
- success interpretation
- robustness requirements

For the current Job4.5 contract faithfully preserve existing authority:
- primary ranking KPI: COMPOUNDED_TERMINAL_WEALTH_2017_2025_SAME_CHAIN
- evaluation: 2017–2025, 2026 sealed
- relevant robustness already required by current evidence: yearly profile, MDD, strongest-year dependence, concentration/utilization, cost sensitivity, Action10/G/RED compliance, benchmark diagnostics.
Do not invent a new numerical acceptance threshold not already authorized.

## hard_constraints
Normalize existing non-negotiables, including:
- no leverage
- 2026 sealed
- G/RED
- strict action semantics where the active Job requires them
- PIT/source and no hindsight/leakage
- existing execution/accounting abstractions
- no unauthorized Freeze/production/cross-Job action.

## autonomous_authority
Explicitly classify actions:
PREAUTHORIZED or PREAUTHORIZED_WITH_GUARDS:
- deterministic diagnosis
- attribution/ablation
- repair implementation defects
- retry/recheck CI
- resume recoverable interruption
- reuse prior evidence
- create/modify/reject bounded Candidates within Job scope
- test lawful next hypotheses inside the Job search space
- choose among multiple lawful next actions
- create the next same-Job execution task/READY when the prior task is terminal and the Contract remains ACTIVE with an actionable authorized next step.
RESERVED:
- Freeze/production
- cross-Job transition
- 2026 outcomes
- hard-guard relaxation
- new paid access/credential
- unique evidence deletion
- irreversible action
- unresolved material strategy choice
- nonautomatic runtime profiles (ASTRA_XHIGH, ASTRA_MAX, PRO)
- any research-baseline adoption not explicitly preauthorized by that Job Contract.

## search_policy
Define a deterministic/traceable research-control loop, not a blind grid:
RECOVER_KNOWLEDGE -> DIAGNOSE -> IDENTIFY_BOTTLENECK -> FORM_BOUNDED_HYPOTHESIS -> TEST -> COMPARE -> RETAIN/REJECT -> UPDATE_KNOWLEDGE -> CONTINUE_OR_STOP.
Requirements:
- inherit RESEARCH_KNOWLEDGE_REGISTRY before reopening paths;
- no re-running a closed path without an allowed reopen condition/new evidence;
- use matched causal comparisons and existing interaction rules;
- avoid duplicate tasks with materially identical task/evidence fingerprints;
- prefer reuse/resume and existing evidence before new work;
- no unlimited parameter search;
- a lawful next task must state measurable goal, affected authority scope, acceptance evidence and rollback/recovery semantics.

## stop_conditions
Use typed reasons, at minimum:
- JOB_OBJECTIVE_SATISFIED
- RESERVED_USER_GATE
- EXHAUSTED_IN_ENVELOPE (all serious lawful paths tested/rejected or no actionable hypothesis remains)
- EXTERNAL_WAIT_OR_DEPENDENCY (recoverable; maps to INTERRUPTED, not COMPLETE)
- DETERMINISTIC_AUTHORITY_CONFLICT (fail closed; user only if no authorized repair path)
- SAFETY_OR_SOURCE_BLOCKER with exact missing evidence
- TERMINAL_FAILURE only when authorized repair/retry paths are exhausted.
Do not invent an arbitrary N-iteration limit as a substitute for evidence-based exhaustion.

## continuation_policy
Define state handling:
- READY -> supervisor may invoke do job.
- RUNNING/ACTIVE -> monitor only; never start a second writer.
- INTERRUPTED recoverable -> same-task Continue/resume automatically when dependency/runtime returns.
- CI pending -> wait/recheck; not user gate.
- implementation/test failure inside authority -> repair and retry.
- task COMPLETE + Contract ACTIVE + actionable PREAUTHORIZED next step -> create/publish next same-Job READY and continue.
- task COMPLETE + no next action / Job objective satisfied -> Job terminal.
- PENDING reserved decision -> notify user, no auto-resume.
- BLOCKED only after actionability/exhaustion proof.
- terminal Contract (COMPLETE/BLOCKED/FAILED) may not be autonomously reactivated except through an already-authorized GOVERNANCE_REOPEN mechanism bound to exact user authority.

The current Job4.5 contract must evaluate to USER_GATE/STOP because its research-baseline choice is explicitly reserved; this governance task must not cause a new research READY.

# W4 — WORKSPACE_POLICY generic executor/supervisor contract

Add one authoritative generic section for Autonomous Job Execution:
- Codex and OpenClaw consume the same ACTIVE_JOB_CONTRACT.
- Codex is the canonical executor while alive and should itself follow objective/search/stop/continuation rules.
- OpenClaw is persistence/recovery/supervision, not a second research authority.
- OpenClaw may publish/trigger a same-Job continuation only when the deterministic contract resolver says it is preauthorized.
- OpenClaw may auto invoke do job for READY and auto resume recoverable INTERRUPTED states.
- It cannot steal RUNNING, mutate main directly, invent strategy authority, bypass exact-base/hash checks, or turn advice into permission.
- Manual ChatGPT/Codex entry remains behaviorally equivalent.
- Same task/contract/evidence fingerprint must be idempotent; duplicate trigger does not create another task or lock.

Keep implementation-specific network/remote-access setup out of repo governance.

# W5 — deterministic continuation resolver / control plane

Implement or extend a small deterministic tool, preferably under tools/, that reads:
- ACTIVE_JOB_CONTRACT
- MAINLINE_AUTHORIZATION
- CODEX_JOB_STATE/control-pair metadata
- CURRENT_STATUS/terminal manifest pointers as needed
and returns a typed supervisor action without mutating main:
- START_READY
- MONITOR_RUNNING
- RESUME_INTERRUPTED
- WAIT_EXTERNAL_OR_CI
- PUBLISH_NEXT_SAME_JOB_READY
- USER_GATE
- JOB_COMPLETE
- BLOCKED_EXHAUSTED
- REJECT_CONFLICT

The resolver must provide machine-readable reason, evidence pointers/fingerprint, and whether user notification is required.

Do not let an LLM/Jev decide permission. Jev may rank lawful paths after deterministic authority determines the allowed set.

If a next READY is allowed, use one canonical task-template builder that inherits the Job Contract by pointer and emits only the bounded delta. It must not clone the whole Job Contract into CODEX_INPUT.

# W6 — routing

Audit SKILL_ROUTING_POLICY/work_unit_router. Modify only where necessary to support autonomous work-unit types such as performance diagnosis, bounded candidate search, bounded repair, continuation planning and terminal integration. Preserve automatic profiles exactly:
LUNA_LOW, LUNA_MEDIUM, SOL_HIGH, SOL_XHIGH, ASTRA_HIGH.
ASTRA_XHIGH/MAX/PRO remain explicit-user-only.

# W7 — tests

Add deterministic regression tests covering at least:

1. READY + valid active contract -> START_READY.
2. RUNNING -> MONITOR only, second writer rejected.
3. recoverable INTERRUPTED -> RESUME same task.
4. CI/external pending -> WAIT/RECHECK, not PENDING user gate.
5. in-envelope implementation failure -> autonomous repair path allowed.
6. task COMPLETE + active contract + actionable preauthorized next path -> PUBLISH_NEXT_SAME_JOB_READY.
7. duplicate task/evidence fingerprint -> no duplicate READY/loop.
8. no actionable path after exhaustive evidence -> BLOCKED_EXHAUSTED.
9. reserved research-baseline adoption -> USER_GATE.
10. Freeze/production -> USER_GATE.
11. cross-Job -> USER_GATE.
12. 2026 outcome request -> USER_GATE.
13. nonautomatic Astra/Pro -> USER_GATE.
14. terminal Job Contract cannot be silently reactivated.
15. manual and OpenClaw/supervisor entrances resolve the same permission/result for identical state.
16. current terminal Job4.5 contract resolves USER_GATE and emits no research continuation.
17. stale base/input hash or occupied lock fails closed.

# W8 — reporting / compatibility

- Preserve current Job4.5 research state and V4.
- Do not alter MODEL candidate semantics.
- Do not start a new research task.
- Update CURRENT_STATUS only to report governance completion; next gate remains the existing reserved Job4.5 research decision unless separately authorized.
- MAINLINE_AUTHORIZATION must still show no active research task and no Job5/6/2026 authority.
- Architecture review state may be reset only after a successful review in this task.
- Produce one human result and one machine manifest.
- Exact-SHA CI + terminal ACK required.

# Scenario Inventory

1. Add project autonomous-execution principle to SPEC — PREAUTHORIZED_WITH_GUARDS.
2. Clarify multi-task same-Job continuation in ROADMAP — PREAUTHORIZED_WITH_GUARDS.
3. Extend active Job Contract schema/envelope — PREAUTHORIZED_WITH_GUARDS.
4. Add generic executor/supervisor semantics to WORKSPACE_POLICY — PREAUTHORIZED_WITH_GUARDS.
5. Add deterministic continuation resolver/task template/tests — PREAUTHORIZED_WITH_GUARDS.
6. Minimal routing-policy changes required by the new work-unit types — PREAUTHORIZED_WITH_GUARDS.
7. Clear due architecture-review marker after successful review — PREAUTHORIZED_WITH_GUARDS.
8. Preserve current terminal Job4.5 research user gate and V4 — REQUIRED INVARIANT.
9. New research, research-baseline adoption, Freeze/production, Job5/6, 2026, hard-guard relaxation, credentials/network/remote-access configuration, unique-evidence deletion, irreversible actions, ASTRA_XHIGH/MAX/PRO — RESERVED_USER_DECISION.

# Completion

The task is COMPLETE only when:
- SPEC/ROADMAP/Contract/Workspace policy are mutually consistent;
- future ACTIVE contracts fail closed if required autonomous-envelope fields are absent;
- deterministic resolver and task-template tests pass;
- current Job4.5 terminal state resolves to USER_GATE with no automatic research READY;
- single-writer and exact-base/hash semantics remain intact;
- OpenClaw and manual entrances are permission-equivalent;
- no strategy research/model result changes;
- architecture review due is handled;
- rule audit Total Unresolved=0;
- exact pushed-SHA CI succeeds and matching COMPLETE ACK is published.
