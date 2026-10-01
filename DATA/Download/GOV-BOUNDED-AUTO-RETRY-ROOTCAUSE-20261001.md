status: USER_AUTHORIZED_REOPEN
task_id: GOV-BOUNDED-AUTO-RETRY-ROOTCAUSE-20261001
authority_mode: GOVERNANCE_REOPEN
reopen_job: JOB4_5
mainline_job: JOB4_5
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

# GOV-BOUNDED-AUTO-RETRY-ROOTCAUSE-20261001

## User authorization

The user explicitly ordered a governance addition:

> For the same work and the same failure/root cause, allow at most two automatic retries. After the second retry fails, a third retry on the same path is forbidden. The executor must either (1) use a different already-authorized alternative path, or (2) report a blocker with the cause, attempted actions/results, and available options.

This is a governance-only change under the active Job4.5 envelope. It does not authorize research, model changes, Job transition, Freeze, production, 2026 access, or a follow-on governance task.

## Required semantics

### 1. Retry identity and budget

Define the retry budget on the tuple:

`work_unit + normalized_root_cause + retry_path`

- The first execution attempt is the initial attempt, not a retry.
- At most **two automatic retries** are allowed after the initial failure: retry #1 and retry #2.
- If retry #2 fails for the same tuple, that retry path becomes `EXHAUSTED`.
- Retry #3 on the same tuple is prohibited.
- The prohibition survives Continue, resume, executor restart, supervisor/Dot resume, thread/agent replacement, and process restart.
- A cosmetic rename of the failure, work unit, command, or path must not reset the budget.
- Parameter-only or wrapper-only changes that preserve the same mechanism/assumption and attack the same root cause are the same path, not an alternative path.

### 2. Root-cause and path reset rules

A retry budget may be treated as a new tuple only when at least one of these is evidence-backed:

- the root cause materially changed;
- a genuinely different mechanism/path is selected;
- new external evidence/input changes the causal state;
- the user explicitly reauthorizes/reopens the exhausted path.

Do not reset counters merely because the error string, label, agent, thread, command wrapper, or execution host changed.

Returning from alternative path B to an already exhausted path A for the same work/root cause remains prohibited unless one of the reset conditions above is met.

### 3. Mandatory action after exhaustion

After retry #2 fails on a path:

1. If a **different already-authorized in-envelope path** is actionable, select and execute that path without creating a new governance task or asking the user merely because the original path was exhausted.
2. If no such path is actionable, publish/report the appropriate evidence-backed blocker state. The blocker package must include:
   - normalized root cause;
   - exhausted path identity;
   - initial attempt + retry #1 + retry #2 actions;
   - result/evidence for each attempt;
   - why another same-path retry would be duplicative/non-causal;
   - every available alternative path;
   - whether each alternative is already authorized, unavailable, non-actionable, or user-reserved;
   - exact evidence/decision needed to unblock.

Jev BLOCKED_PRECHECK / lawful-next-action ranking remains advisory and may help classify root cause or rank lawful alternatives, but cannot bypass the deterministic retry ceiling or create authority.

### 4. Durable accounting

Implement the smallest durable mechanism necessary so retry exhaustion cannot be lost across governed resumes/restarts. Reuse existing task/work-unit state/evidence mechanisms where possible; do not create a new generic orchestration framework.

The accounting must be inspectable and testable and must distinguish:
- initial attempt;
- retry #1;
- retry #2;
- EXHAUSTED;
- reset/reopen reason when legally reset.

### 5. Governance interaction

Preserve existing rules:
- in-envelope repair/recheck autonomy remains allowed;
- a blocked path should continue to another actionable in-envelope path;
- governance must not self-expand or auto-chain a follow-on governance task;
- reserved user gates remain reserved;
- deterministic guards/tests/authority outrank Jev;
- no retry limit may be used to suppress a genuinely different authorized path or a materially changed root cause.

## Implementation target

Update the canonical workflow owner and its machine projection/runtime enforcement as required. Audit the exact executor/supervisor/work-unit paths that can autonomously repeat failed work and enforce the rule at the narrowest shared guard so equivalent callers cannot bypass it.

Expected touched ownership may include, only where actually required:
- `CENTRAL/WORKSPACE_POLICY.md`;
- `CENTRAL/SKILL_ROUTING_POLICY.json` projection;
- existing execution/supervisor/work-unit tooling;
- focused tests and validation.

Do not change SPEC objectives, ROADMAP research rules, MODEL/DATA research truth, current V4 baseline, KPI/G rules, <=15 holdings, or 2026 seal.

## Verification

Required:
- pre-change rule/ownership audit;
- scoped backup before canonical edits;
- positive test: initial + two retries allowed;
- negative test: third same-path retry rejected;
- persistence test across Continue/resume/restart state;
- alias/cosmetic-rename bypass test;
- A -> B -> A test proving exhausted A stays exhausted absent reset authority;
- materially changed root-cause/new-path test proving lawful progress is not falsely blocked;
- blocker-report completeness test;
- existing lifecycle/ownership/preflight/publication regression suites relevant to touched paths;
- one terminal independent review under existing governance policy;
- terminal CI and matching dispatch ACK.

## Completion

Complete this as one governance task. Critical defects in this retry-guard implementation may be repaired inside the same task. Noncritical hardening/capability findings are BACKLOG/EVIDENCE_ONLY and do not spawn another governance task.

At terminal, confirm Job4.5/V4 and all protected research boundaries are unchanged.


## Runtime-routing simplification delta (user-authorized before RUNNING)

The user explicitly rejects mandatory Sol XHigh selection for this and future automatic routing.

Required correction:

- `SOL_HIGH` and `SOL_XHIGH` are automatic/recommended profiles, not user gates.
- A task may recommend XHigh, but preflight / router / supervisor must **not fail solely because the current host session is Sol High rather than Sol XHigh**.
- Do not require the user to manually select XHigh for ordinary automatic execution.
- XHigh may be selected automatically when the host/runtime supports that route; otherwise continue lawfully at Sol High with the recommendation/effective runtime recorded.
- Only truly manual profiles (`ASTRA_HIGH/XHIGH/MAX`, `PRO`) remain explicit-user-command gated.
- Dispatches must not write `execution_profile`, `runtime_model`, or `runtime_reasoning_effort` as mandatory identity fields unless the user explicitly requests a runtime override or a genuinely manual-only profile is authorized.
- Runtime recommendation must not be confused with execution permission.

### Single-owner / anti-duplication requirement

Keep one human authority for routing semantics: `CENTRAL/WORKSPACE_POLICY.md`.

`CENTRAL/SKILL_ROUTING_POLICY.json` may remain only as a checked/generated machine projection.

Remove unnecessary independent hard-coded task-floor truth from runtime implementation where practical: router/runtime code should consume the checked projection rather than maintain a second manually synchronized semantic table. If a tiny implementation constant must remain for bootstrap safety, it must be generated/derived or mechanically verified and must not act as an independent policy owner.

The completed implementation must demonstrate:
- Sol High can execute a governance_repair whose recommendation is XHigh without a runtime-mismatch STOP;
- XHigh remains a recommendation/automatic escalation, not a user gate;
- Astra/Pro manual-only gates remain intact;
- policy -> projection -> runtime has one authority chain and no conflicting duplicate owners.


## Adjacent governance single-owner audit delta (user-authorized before RUNNING)

The user also requests a bounded check for the same "疊床架屋 / duplicated authority" anti-pattern beyond AI routing. Keep this inside the same governance task; do not create a second governance task.

Scope the audit to active governance/execution authority surfaces only. Inspect at minimum:

- runtime/model-routing floors, recommendations and host-capability checks;
- retry / blocker / Continue-resume semantics;
- supervisor continuation actions and reserved user gates;
- Jev authority/delegation boundaries;
- skill-bundle routing;
- preflight / execution-readiness / publication guards where they mirror policy.

For each repeated semantic rule, classify every copy as exactly one of:

1. canonical human authority;
2. generated/checked machine projection;
3. runtime enforcement derived from authority/projection;
4. stale or independently maintained duplicate authority.

Required design rule:

- One human-readable canonical owner per semantic rule.
- Generated machine projections are allowed only when mechanically derived/verified.
- Runtime guards may enforce policy but must not silently own an independently maintained copy of the same policy values.
- README/AGENTS/status/recovery aids may point to authority but must not become competing normative owners.
- A second hard-coded table/list is acceptable only when bootstrap safety makes it unavoidable and it is mechanically generated or exact-verified against the canonical projection.

Repair rule:

- Directly analogous, low-risk duplicate-owner defects discovered in the touched routing/retry/execution chain may be consolidated in this same task.
- Do not broaden into unrelated architecture cleanup.
- Material unrelated findings become exact-pointer EVIDENCE_ONLY/BACKLOG observations in the terminal report; they do not block this task and do not auto-create a follow-on task.
- Preserve all protected research/model/data/Job boundaries.

Additional verification:

- produce a concise authority-chain matrix for the audited semantics;
- prove no conflicting manually maintained duplicate owner remains in the touched retry/runtime-routing chain;
- specifically check policy -> projection -> runtime for retry budget and automatic runtime recommendation;
- retain Astra/Pro manual-only gates and all reserved user gates.


### Pre-dispatch observed duplication suspects

The coordinator's read-only scan already identified concrete places that must be checked before inventing any new structure:

- `tools/work_unit_router.py` manually defines `PROFILES`, `NON_AUTOMATIC`, `PROFILE_DETAILS`, and `TASK_FLOORS` even though the same semantics are human-owned by `CENTRAL/WORKSPACE_POLICY.md` and projected into `CENTRAL/SKILL_ROUTING_POLICY.json`.
- `tools/workflow_policy_projection.py` currently verifies those hand-maintained runtime constants against policy. Verification prevents silent drift, but it also proves there are two maintained representations; prefer consuming the checked projection directly when bootstrap safety permits.
- `tools/job_controller.py` imports runtime profile sets from `work_unit_router.py`, so the runtime module can become an accidental authority dependency for supervisor permission logic.
- `CENTRAL/SKILL_ROUTING_POLICY.json` repeats several projected semantics in multiple subtrees (`work_unit_routing`, `workflow_projection.contract`, and top-level governance bundle/reserved-gate/continuation fields). Determine which copies are actually needed by consumers and whether one generated canonical projection subtree can replace redundant mirrors.
- `tools/gov_ai_routing_audit.py` contains literal expected routing values. Keep such literals only as regression expectations, not as another policy source; derive where practical.
- `tools/skill_router.py` appears to consume the projection dynamically and is a useful pattern to preserve.

Treat these as audit pointers, not predetermined required rewrites. Consolidate only where evidence shows an independent duplicated owner or needless mirror; do not destabilize bootstrap/preflight safety for cosmetic deduplication.


## Runtime recommendation display semantics (user clarification before RUNNING)

Runtime/model level must remain visible at dispatch time as a recommendation, but it is not an execution-permission gate.

Required behavior:
- Every READY dispatch may publish a concise runtime recommendation, e.g. `recommended_profile: SOL_XHIGH`, plus rationale when useful.
- The actual executable automatic profile may be `SOL_HIGH` or another lawful automatic profile when available/capable.
- Preflight, router, supervisor and executor must not STOP solely because actual automatic runtime is below the recommendation within the automatic set.
- Recommendation and actual runtime must be recorded separately; do not overload one field to mean both.
- Manual-only `ASTRA_HIGH / ASTRA_XHIGH / ASTRA_MAX / PRO` remain explicit-user-command gates.
- Dispatch UI/control text should make the distinction obvious: `recommended` vs `effective/actual`.


## Dynamic AI capability levels (user-authorized before RUNNING)

Replace concrete-model-first automatic routing semantics with five stable capability levels. Work classification chooses a level; one dedicated governance mapping resolves that level to today's concrete model/reasoning profile.

### Stable automatic levels

The automatic routing taxonomy is:

- `LEVEL_1` = lowest automatic capability tier for mechanical/simple organization work.
- `LEVEL_2` = stronger Luna-class deterministic/bounded work.
- `LEVEL_3` = ordinary Sol-class semantic/research/implementation work.
- `LEVEL_4` = difficult Sol-class causal/governance/integration work.
- `LEVEL_5` = highest automatic tier currently authorized without a per-unit explicit user command.

Current intended mapping at this task's authorization date:

- `LEVEL_1 -> GPT-6 Luna / Low`
- `LEVEL_2 -> GPT-6 Luna / Medium`
- `LEVEL_3 -> GPT-6.1 Sol / High`
- `LEVEL_4 -> GPT-6.1 Sol / XHigh (Extra High)`
- `LEVEL_5 -> GPT-6 Astra / High`

Profiles above LEVEL_5 remain manual-only under the existing user-command rule:
- `GPT-6 Astra / XHigh`
- `GPT-6 Astra / Max`
- `PRO`

### Single-owner mapping

Create one dedicated canonical mapping artifact under CENTRAL (prefer a small machine-readable JSON with human-readable field names, e.g. `CENTRAL/AI_RUNTIME_LEVELS.json`; exact filename may follow existing repository naming conventions).

That file owns only:
- stable level IDs;
- current concrete model family/version;
- reasoning effort/profile;
- automatic vs manual classification;
- optional effective-from/change-note metadata.

`CENTRAL/WORKSPACE_POLICY.md` owns semantics and authority boundaries, but must reference level IDs rather than independently restating today's concrete model/version mapping.

`CENTRAL/SKILL_ROUTING_POLICY.json` remains a checked/generated projection; runtime code should resolve concrete model/version from the dedicated level mapping rather than keep independent hard-coded model tables.

### Dispatch and preflight semantics

READY dispatches should state the recommended stable level, not freeze today's concrete model string as policy:

`recommended_level: LEVEL_4`

The control plane/runtime may also show the resolved current concrete runtime for operator clarity, but it is derived display/evidence, not a second owner.

Preflight resolves the recommended level through the current canonical level mapping and verifies the actual host runtime. If the actual model family/version/reasoning does not match the resolved required automatic runtime, return the explicit blocker reason:

`MISS_MODEL`

Important recovery behavior:
- `MISS_MODEL` is a pre-RUNNING configuration blocker, not a work retry and consumes no retry budget.
- After the operator/user changes the runtime to the resolved model/profile, rerunning preflight must re-evaluate the current runtime and release `MISS_MODEL` immediately when it matches.
- A prior `MISS_MODEL` result must not persist as a stale blocker after the runtime is corrected.
- Preflight should aggregate other independently knowable blockers in the same pass where practical, so correcting the model does not merely reveal an avoidable previously detectable second blocker.

### Upgrade behavior

When model generations change, normal migration should require changing only the canonical level mapping (plus generated projection/hash/test fixtures mechanically derived from it). Example: if a future model becomes the best LEVEL_3 runtime, change LEVEL_3's mapping once; existing dispatches that target LEVEL_3 inherit the new concrete runtime without rewriting historical task semantics.

Historical execution receipts must still preserve the actual concrete model/version used at execution time.

### Decomposition/Jev integration

Codex decomposition and Jev routing should recommend LEVEL_1..LEVEL_5 for work units, not concrete model names. Agent matching then resolves each level through the current mapping and records:
- requested/recommended level;
- resolved concrete runtime;
- actual concrete runtime;
- reused/spawned agent/thread identity;
- execution receipt.

Jev may advise level selection and agent matching but cannot alter the mapping or manual-only boundary. Codex/coordinator remains the dispatcher.

### Required verification

Verify:
- all five automatic levels resolve from the one canonical mapping;
- LEVEL_1..LEVEL_5 routing can be changed by mapping migration without editing task-type semantic rules;
- concrete model/version tables are removed or mechanically derived/verified rather than independently maintained;
- `MISS_MODEL` clears after the runtime is corrected;
- model mismatch before RUNNING consumes zero retry budget;
- manual Astra XHigh/Max and Pro boundaries remain explicit-user-command only;
- historical receipts retain actual model/version even after a later mapping update.


### User-facing dispatch display

Stable LEVEL IDs are for governance/Codex/Jev routing internals. Human-facing dispatch output must always show both:

- the stable level; and
- the currently resolved concrete model/version/reasoning name from the canonical mapping.

Example:

`Recommended AI: LEVEL_4 — GPT-6.1 Sol / XHigh`

Do not show only `LEVEL_4` to the user. The concrete name is derived display, not policy ownership.

When a READY task is presented to the user, the runtime recommendation section must therefore include at minimum:

- `recommended_level`
- `recommended_runtime_display` (derived from the current canonical mapping)

Preflight still validates the actual host runtime against the mapping. If it does not match, report `MISS_MODEL`; after the user selects the displayed required runtime, the next preflight must re-check fresh host state and pass that gate if corrected.
