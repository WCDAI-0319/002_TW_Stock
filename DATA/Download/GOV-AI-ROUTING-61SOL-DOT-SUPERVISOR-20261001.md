status: USER_AUTHORIZED_REOPEN
task_id: GOV-AI-ROUTING-61SOL-DOT-SUPERVISOR-20261001
task_class: governance_repair
authority_mode: GOVERNANCE_REOPEN
reopen_job: JOB4_5
mainline_job: JOB4_5
execution_scope: ROADMAP_JOB
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
uses_2026_outcomes: false
dispatch_base_commit: 7f3f9d9d170c41fbf7e23b7631f55c3251690d19
execution_profile: SOL_XHIGH
runtime_model: gpt-6.1-sol
runtime_reasoning_effort: xhigh
source_library_id: libfile_4ef67f0ff2b48191887f79a1a5bcc970
source_backing_file_id: file_00000000d9ec820d98f7a6c285ee002b
source_transfer: COMPLETE_VERIFIED_TEXT_HANDOFF_NOT_LIBRARY_BYTE_MATERIALIZATION
source_text_lines: 502
source_text_sha256: 6573c2fbce8dbf249a41cf878bc9807f481170b3ede00faca4db139217840fd3

# GOV-AI-ROUTING-61SOL-DOT-SUPERVISOR-20261001

status: USER_AUTHORIZED_GOVERNANCE_PLAN
task_class: governance_repair
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
date: 2026-10-01
uses_2026_outcomes: false

## 1. Objective

Update project governance for the new AI-routing hierarchy after adopting GPT-6.1 Sol, and replace OpenClaw as the named continuity supervisor with Dot across current governance authority.

This task is governance/routing work only.

Primary changes:

1. Make `SOL_XHIGH` the highest automatic runtime tier.
2. Move `ASTRA_HIGH` to manual-only, together with `ASTRA_XHIGH`, `ASTRA_MAX`, and `PRO`.
3. Make GPT-6.1 Sol the effective runtime behind the existing `SOL_HIGH` / `SOL_XHIGH` governance profiles.
4. Change architecture / complex cross-module / hard-causal default routing from Astra High to Sol XHigh.
5. Jev may recommend Astra/Pro escalation, but may never activate any manual-only profile without explicit user command.
6. Replace OpenClaw references in current governance authority with Dot as the primary continuity supervisor.
7. Preserve all deterministic authority, single-writer, PIT/no-hindsight, 2026 holdout, Job gates, model lifecycle and provenance controls.

Do not alter strategy results, model Candidates, Primary KPI, Job3-6 objectives, G semantics, portfolio rules, or 2026 data.

---

# 2. Runtime hierarchy

## Automatic profiles

Only these profiles may be selected automatically:

1. `LUNA_LOW`
2. `LUNA_MEDIUM`
3. `SOL_HIGH`
4. `SOL_XHIGH`

`SOL_HIGH` and `SOL_XHIGH` should resolve to the currently approved GPT-6.1 Sol runtime where available.

Governance profile names should remain version-neutral (`SOL_HIGH`, `SOL_XHIGH`) so a future Sol version upgrade does not require rewriting project governance.

## Manual-only profiles

The following profiles require explicit user authorization for the exact work unit / task:

- `ASTRA_HIGH`
- `ASTRA_XHIGH`
- `ASTRA_MAX`
- `PRO`

No manual-only authorization persists automatically to a later work unit or task.

A prior authorization for Astra or Pro cannot be inherited by a subsequent task unless the user explicitly authorizes it again.

---

# 3. Default task routing

Use the following default routing:

| Work type | Default automatic profile |
|---|---|
| mechanical / formatting / simple deterministic work | `LUNA_LOW` |
| fixed replay / batch / routine data transformation / standard tests | `LUNA_MEDIUM` |
| ordinary research / implementation / bug fix / bounded semantic work | `SOL_HIGH` |
| hard causal analysis | `SOL_XHIGH` |
| PIT/source semantics | `SOL_XHIGH` |
| cross-module transfer/reconciliation | `SOL_XHIGH` |
| governance repair | `SOL_XHIGH` |
| architecture design/review | `SOL_XHIGH` |
| terminal integration | `SOL_XHIGH` |
| complex multi-module/evidence-conflict work | `SOL_XHIGH` |

Remove any deterministic rule whose automatic result is `ASTRA_HIGH`.

In particular:

- `architecture -> ASTRA_HIGH` becomes `architecture -> SOL_XHIGH`
- `architecture_ceiling -> ASTRA_HIGH` becomes `architecture_ceiling -> SOL_XHIGH`
- three-or-more interacting modules must not auto-escalate to Astra
- evidence conflict must not auto-escalate to Astra
- architecture complexity must not auto-escalate to Astra

The automatic runtime ceiling is:

`SOL_XHIGH`

---

# 4. Astra / Pro escalation semantics

Astra and Pro become recommendation-only until the user approves them.

Jev / Codex / Dot may emit recommendations such as:

- `RECOMMEND_ASTRA_HIGH`
- `RECOMMEND_ASTRA_XHIGH`
- `RECOMMEND_ASTRA_MAX`
- `RECOMMEND_PRO`

Typical recommendation triggers may include:

- Sol XHigh has run multiple evidence-backed attempts without convergence
- major causal evidence remains irreconcilably conflicting
- multiple architecture alternatives remain materially unresolved
- high-impact governance ambiguity remains after deterministic checks
- independent adversarial review has unusually high expected value
- Jev reports high uncertainty on a material decision
- the user explicitly requests a higher-level review

A recommendation is not authority.

Required flow:

`SOL_XHIGH -> escalation recommendation -> user command -> manual-only runtime allowed`

Without explicit user authorization:

- keep the effective automatic runtime at or below `SOL_XHIGH`
- record the recommendation
- continue lawful work where possible
- do not BLOCK merely because Astra/Pro was not authorized

---

# 5. Jev routing changes

Jev automatic execution ceiling is also `SOL_XHIGH`.

Jev may:

- rank lawful next actions
- judge should-do / priority
- assess expected value, information gain, bottleneck relevance, effort and dependency order
- recommend runtime escalation
- recommend independent review

Jev may not:

- activate `ASTRA_HIGH`, `ASTRA_XHIGH`, `ASTRA_MAX`, or `PRO`
- override deterministic permission
- change Primary KPI
- change Job scope
- open 2026
- authorize Freeze / production
- certify PIT/source truth
- close a material path solely on its own judgment

For next-task generation, preserve the previously approved order:

`deterministic lawful set -> Jev should-do/priority review -> Codex feasibility -> Dot continuity/publish`

Typed Jev dispositions remain:

- `DO_NOW`
- `DEFER`
- `NO_ACTIONABLE_VALUE`
- `CLOSED_BY_EVIDENCE`

`CLOSED_BY_EVIDENCE` requires deterministic corroborating evidence.

---

# 6. Dot replaces OpenClaw in current governance authority

Replace OpenClaw as the named continuity supervisor with Dot across current, mutable governance documents and machine-readable routing/control policy.

The intended role becomes:

## Dot

Dot is the primary continuity supervisor / orchestration layer.

Dot may, when supported by the environment and authorized by deterministic project state:

- monitor current Job / task state
- trigger `READY -> do job`
- monitor `RUNNING` without becoming a second writer
- resume recoverable `INTERRUPTED` work
- wait/recheck CI or external dependencies
- recover from executor/session/runtime loss
- coordinate same-Job continuation
- publish/trigger a lawful same-Job thin READY when the continuation resolver permits it
- use the connected local computer when required
- surface reserved user gates and material notifications

Dot does not become canonical project authority.

Dot must consume the same canonical authority chain as manual ChatGPT/Codex execution.

## Canonical execution relationship

`Dot = primary continuity supervisor`

`Codex = canonical repo executor / single writer`

`GitHub/main = canonical durable project truth`

The manual ChatGPT/Codex entry path and the Dot entry path must be permission-equivalent for identical repository state.

Dot may not:

- become a second canonical writer
- steal an existing RUNNING lock
- bypass exact-base/hash checks
- invent Job authority
- change KPI
- cross Job gates
- open 2026 without authorization
- Freeze/promote production
- turn Jev advice into permission

---

# 7. Governance files to update

At minimum audit and update these current authority files where relevant:

- `CENTRAL/WORKSPACE_POLICY.md`
- `CENTRAL/SKILL_ROUTING_POLICY.json`
- `CENTRAL/ACTIVE_JOB_CONTRACT.json` only if current runtime/supervisor wording requires synchronization
- `CENTRAL/ROADMAP.md` only if current mutable text names OpenClaw as the supervisor
- `CENTRAL/SPEC.md` only if current mutable text names OpenClaw as the supervisor
- `CENTRAL/CURRENT_STATUS.md` only for terminal governance status / next gate
- active validators / schemas
- `tools/work_unit_router.py`
- continuation resolver / supervisor tooling
- relevant deterministic tests

Do not rewrite immutable historical RESULT artifacts merely to rename OpenClaw.

Historical evidence may retain the historical tool name if that was factually correct at the time.

The rule is:

- current governance authority: `OpenClaw -> Dot`
- immutable historical evidence: preserve as historical truth

Do not perform a blind repository-wide string replacement.

---

# 8. `CENTRAL/SKILL_ROUTING_POLICY.json` required changes

Required semantic changes:

## automatic profiles

Change from the current automatic list containing Astra High to:

```text
LUNA_LOW
LUNA_MEDIUM
SOL_HIGH
SOL_XHIGH
```

## nonautomatic profiles

Must contain:

```text
ASTRA_HIGH
ASTRA_XHIGH
ASTRA_MAX
PRO
```

## task floors

Use:

```text
mechanical              -> LUNA_LOW
fixed_replay            -> LUNA_MEDIUM
bounded_semantic        -> SOL_HIGH
causal_reconciliation   -> SOL_HIGH or SOL_XHIGH according to deterministic complexity
hard_causal             -> SOL_XHIGH
pit_semantics           -> SOL_XHIGH
cross_module_transfer   -> SOL_XHIGH
architecture            -> SOL_XHIGH
architecture_ceiling    -> SOL_XHIGH
terminal_integration    -> SOL_XHIGH
```

The router may choose Sol High versus Sol XHigh for medium semantic/causal work, but may never automatically exceed Sol XHigh.

## escalation

Replace any automatic Astra escalation with:

- keep effective runtime at `SOL_XHIGH`
- emit a manual escalation recommendation
- include reason / uncertainty / unresolved issue
- require explicit user approval before using Astra/Pro

---

# 9. `CENTRAL/WORKSPACE_POLICY.md` required changes

Add/normalize an authoritative runtime rule:

> Automatic runtime ceiling is `SOL_XHIGH`. `ASTRA_HIGH`, `ASTRA_XHIGH`, `ASTRA_MAX`, and `PRO` are manual-only and require explicit user authorization for the exact work unit/task. AI/Jev/Dot may recommend escalation but may not activate these profiles.

Also change current supervisor wording from OpenClaw to Dot where it describes present/future active governance behavior.

Preserve:

- deterministic guards outrank AI/Jev recommendations
- single writer
- READY/RUNNING lock
- PENDING/INTERRUPTED semantics
- same-Job continuation
- external wait/recovery behavior
- exact base/hash validation
- no second controller
- user-owned reserved gates

---

# 10. `tools/work_unit_router.py` required behavior

Router behavior should be:

1. classify work
2. compute deterministic minimum floor
3. select automatic runtime no higher than `SOL_XHIGH`
4. if evidence suggests a stronger model would add material value:
   - do not activate it
   - emit `manual_escalation_recommended`
   - record recommended tier and rationale
5. if user has explicit task/work-unit authorization:
   - allow the authorized manual-only runtime for that work unit only
6. after that unit finishes:
   - revert to normal automatic ceiling unless separately authorized

Example output:

```text
effective_profile: SOL_XHIGH
manual_escalation_recommended: ASTRA_HIGH
routing_reason: unresolved architecture/evidence conflict
manual_authorization_present: false
```

Do not convert missing Astra authorization into a blocker if Sol XHigh can continue useful lawful work.

---

# 11. Dot / supervisor resolver compatibility

Where current continuation tooling has OpenClaw-specific identifiers, migrate active governance semantics to Dot.

The continuation resolver should remain tool/vendor-independent at the permission layer.

Preferred semantic naming:

- `SUPERVISOR`
- current implementation / actor: `DOT`

Permission output remains deterministic, e.g.:

- `START_READY`
- `MONITOR_RUNNING`
- `RESUME_INTERRUPTED`
- `WAIT_EXTERNAL_OR_CI`
- `PUBLISH_NEXT_SAME_JOB_READY`
- `USER_GATE`
- `JOB_COMPLETE`
- `BLOCKED_EXHAUSTED`
- `REJECT_CONFLICT`

Dot consumes these outputs; Dot does not define them.

---

# 12. Regression tests

Add/update deterministic tests at minimum:

1. mechanical -> `LUNA_LOW`
2. fixed replay -> `LUNA_MEDIUM`
3. ordinary research / implementation -> `SOL_HIGH`
4. hard causal -> `SOL_XHIGH`
5. PIT semantics -> `SOL_XHIGH`
6. cross-module transfer -> `SOL_XHIGH`
7. governance repair -> `SOL_XHIGH`
8. architecture -> `SOL_XHIGH`, not Astra
9. three-or-more interacting modules -> never auto-Astra
10. evidence conflict -> never auto-Astra
11. `ASTRA_HIGH` is in manual-only profiles
12. `ASTRA_XHIGH` is manual-only
13. `ASTRA_MAX` is manual-only
14. `PRO` is manual-only
15. Jev recommends Astra High without user approval -> effective runtime remains <= `SOL_XHIGH`
16. user explicitly authorizes Astra High for exact work unit -> Astra High allowed for that unit
17. Astra authorization does not automatically carry to next work unit/task
18. unavailable Astra/Pro does not BLOCK useful Sol XHigh work
19. Dot cannot bypass manual-only runtime rule
20. manual Codex cannot bypass manual-only runtime rule
21. Dot and manual entry resolve identical permission for identical repo state
22. current governance contains no active OpenClaw supervisor ownership where Dot is now authoritative
23. immutable historical evidence is not rewritten solely for branding
24. single-writer / RUNNING lock remains intact
25. no model/Candidate/KPI/Job semantics change from this routing migration
26. 2026 remains sealed
27. rule audit Total Unresolved = 0

---

# 13. Explicit non-goals

Do not modify:

- Primary KPI
- SPEC performance targets
- Job3 objective
- Job4 objective / 30% stage floor
- Job4.5 objective
- Job5 objective / 50% completion target
- Job6 OOS semantics
- 0050 finalization rule
- <=15 holdings rule
- concentration/jackpot robustness rule
- G defense-equivalence gate
- model Candidates
- research results
- 2026 data/outcomes
- Freeze / production state

This task changes only AI runtime routing and active supervisor naming/role.

---

# 14. Required skills / governance procedure

Use at minimum:

- workspace-hygiene
- rule_audit
- backup

Before mutation:

1. verify repo/main identity and current authority
2. inspect current routing policy and supervisor references
3. classify mutable governance authority vs immutable historical evidence
4. create scoped backup
5. produce exact affected-path list

After mutation:

1. run routing tests
2. run continuation/supervisor tests
3. run authority/ownership audit
4. run rule audit
5. verify no strategy/model semantic changes
6. verify no 2026 access
7. exact pushed-SHA CI
8. terminal COMPLETE ACK

---

# 15. Completion criteria

Task is COMPLETE only when:

- automatic runtime ceiling is exactly `SOL_XHIGH`
- `ASTRA_HIGH`, `ASTRA_XHIGH`, `ASTRA_MAX`, `PRO` are manual-only
- architecture no longer automatically routes to Astra
- Jev may recommend but cannot activate manual-only runtimes
- manual runtime authorization is scoped to the exact work unit/task and does not persist
- GPT-6.1 Sol is the effective Sol runtime where available without hard-coding model version into durable profile names
- current governance supervisor semantics use Dot rather than OpenClaw
- Dot is continuity supervisor, Codex remains canonical executor/single writer
- deterministic continuation permission remains vendor-independent
- immutable historical evidence is preserved
- all relevant regression tests pass
- rule audit Total Unresolved = 0
- exact-SHA CI passes
- matching terminal COMPLETE ACK is published

---

# 16. Recommended task identity

Suggested dispatch identity:

`GOV-AI-ROUTING-61SOL-DOT-SUPERVISOR-20261001`

Suggested task class:

`governance_repair`

Suggested execution profile:

`SOL_XHIGH`

No Astra tier is required for this governance migration unless the executor later recommends a manual escalation and the user explicitly approves it.
