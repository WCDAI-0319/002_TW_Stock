status: USER_AUTHORIZED_REOPEN
task_id: GOV-WORKFLOW-GOVERNANCE-AI-SKILL-CONTEXT-OPTIMIZATION-20260930
authority_mode: GOVERNANCE_REOPEN
reopen_job: JOB4_5
mainline_job: JOB4_5
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

# User-authorized governance optimization

## Intent

Perform one integrated governance-architecture optimization pass for TW_Stock. This is governance-only work. Preserve the completed Job4.5 research state, fixed V4 research baseline, pending research decision, model/replay evidence, 2026 seal, and all research/production boundaries. Do not perform model research, candidate adoption, Freeze/production promotion, Job5/6 transition, or 2026 outcome access.

The goal is to make the current ChatGPT + OpenClaw + Codex + Jev + GitHub operating model coherent, token-efficient, durable, and executable without repeated manual Read/Go/Continue/do-job prompting.

## Core architecture to establish

Canonical workflow governance remains in `CENTRAL/WORKSPACE_POLICY.md`. Do not create a second peer workflow authority.

`README.md` remains the navigation/authority map.
`AGENTS.md` remains a thin protected operating contract.
`CENTRAL/WORKSPACE_POLICY.md` becomes the single human-readable workflow-governance owner for:
- AI roles and authority boundaries;
- lifecycle and dispatch flow;
- skill routing semantics;
- runtime/model routing semantics;
- Jev delegation/checkpoints;
- preauthorization and reserved user gates;
- context/token minimization;
- knowledge reuse/non-regression;
- backup/audit/cleanup orchestration;
- compatibility/manual execution path.

`CENTRAL/SKILL_ROUTING_POLICY.json` may remain at its current path for compatibility with tools/preflight, but it must be treated as a machine-readable projection/enforcement map derived from WORKSPACE_POLICY, not an independent policy authority. Prefer minimal path churn unless renaming clearly reduces total complexity and every tool/test/reference is atomically migrated.

GitHub repo remains the only durable project truth. OpenClaw session state, ChatGPT conversation state, Codex session context, and Jev output are not parallel canonical truth.

## AI role boundaries

Establish and enforce:

- User: highest authority; approves reserved gates.
- ChatGPT/coordinator: architecture, material research direction, Job planning, scenario/preauthorization design, and true user-gate decision packages.
- OpenClaw/supervisor: persistent orchestration; minimal state recovery; routine continuation; skill/runtime/Jev routing; monitoring; escalation. It is not a second canonical controller or knowledge base.
- Codex/executor: repository mutation, implementation, replay/test, deterministic audit, evidence generation, and task-owned repair.
- Jev/System One: delegated bounded decision/classification engine inside explicit authority; advisory-only for reserved/high-risk authority.
- GitHub/repo: durable truth and recovery source.

Retain the original GPT->Codex/manual path as a fully valid compatibility path. OpenClaw is additive. The sole RUNNING dispatch lock must prevent duplicate execution regardless of entry path.

Reconcile legacy wording such as blanket prohibitions on daemon/watcher/background supervisor behavior. Replace it with the actual invariant: no independent second canonical controller/authority or unsynchronized parallel truth. A supervisor runtime is allowed when it delegates to and recovers from repo authority.

## Workflow lifecycle

Normalize one workflow:

RECOVER
-> SCENARIO INVENTORY / PREAUTHORIZATION CHECK
-> TASK CLASSIFICATION
-> SKILL + RUNTIME + JEV ROUTING
-> READY
-> RUNNING
-> BOUNDED WORK UNITS
-> DETERMINISTIC VALIDATION
-> JEV CHECKPOINT WHEN MATERIAL
-> COMPLETE
-> SAME-JOB AUTHORIZED CONTINUATION OR TRUE USER GATE

Manual `Read`, `Go`, `Continue`, and `do job` remain compatibility commands, not mandatory human workflow checkpoints.

## Scenario inventory and preauthorization

Before a new Job or material governance/architecture task is frozen, require a concise Scenario Inventory and classify foreseeable decisions into:

1. PREAUTHORIZED
2. PREAUTHORIZED_WITH_GUARDS
3. RESERVED_USER_DECISION

The Active Job Contract must expose explicit machine/human-readable preauthorized and reserved decision sets. Unknown situations are not automatically user gates: first test whether they are lawful instances of an already preauthorized class.

Default future PREAUTHORIZED examples:
- same-Job routine continuation;
- deterministic replay/test/CI/hash/format/path checks;
- mechanical repair;
- candidate creation/comparison/rejection inside active research scope;
- bounded lawful next experiment;
- skill-bundle selection;
- automatic runtime selection within the auto tiers below;
- context/read prioritization;
- stale-pointer repair where canonical destination is deterministic.

Default PREAUTHORIZED_WITH_GUARDS examples:
- research-baseline adoption when the active Contract explicitly allows it and exact evidence + deterministic guards + terminal Jev review pass, with no Freeze/production/cross-Job/2026 effect;
- MOVE/MERGE/ARCHIVE/SLIM of governance artifacts after classification, backup, canonical-owner proof, and no unique-evidence loss;
- low-risk reversible Jev-selected dispositions inside an explicit cleanup envelope.

Default RESERVED_USER_DECISION:
- Freeze or production promotion;
- Job/roadmap transition;
- 2026 outcome access;
- hard-guard relaxation or material authority-boundary change outside this governance task;
- paid purchase/new external credential/access requiring user action;
- deletion of unique evidence;
- destructive/irreversible action not already explicitly preauthorized;
- unresolved material strategy/architecture trade-off after deterministic evidence and Jev;
- Astra XHigh/Max activation;
- Pro mode activation.

For this governance task, the user preauthorizes governance document/skill/router/tool/test repair, deterministic pointer repair, role/boundary consolidation, and MOVE/MERGE/ARCHIVE/SLIM of non-unique governance artifacts after required backup/guards. Unique-evidence deletion is not authorized. Prefer archive over delete. Record DELETE_CANDIDATE only for later explicit disposition when necessary.

## Skill architecture

Audit every active project skill and actual router usage, but specifically normalize these roles:

### workspace-hygiene
Read-only actual-workspace observer.
Owns git/worktree/file/folder inventory, misplaced/orphan/duplicate/oversized/temp/cache/runtime artifacts, folder-role drift, stale checkpoints, path existence, actual skill/router path availability, and backup coverage observations.
Must not move/delete/rewrite authority or tune research.

### rule_audit
Governance architecture/semantic auditor and governance-repair owner.
Owns authority conflicts, workflow semantics, AI-role conflicts, signposts/navigation, stale/legacy policy, duplicate authority, skill-boundary/routing defects, context/token rules, knowledge non-regression, and CI/preflight enforcement alignment.
PASS remains deterministic: Total Unresolved = 0.

### backup
Rollback protection only.
Owns scoped pre-mutation snapshots, preserved relative paths, manifests/hashes/provenance, rollback note, and backup index.
Does not decide policy, cleanup disposition, or audit PASS.

### cleanup
Disposition executor, not authority judge.
Owns execution of already classified/guarded KEEP/UPDATE/MERGE/MOVE/ARCHIVE/SLIM and any separately authorized deletion.
It must not invent authority or delete unique evidence.
The expected `SKILLS/cleanup/SKILL.md` is currently absent at main. First search history/backups/global skill sources for the prior procedure. Recover/adapt it if trustworthy; only reconstruct a minimal current-version project skill from canonical policy if no valid prior skill exists. Do not duplicate an equivalent existing skill.

### data
Owns data/provenance/source semantics and DATA-lane classification where needed.
It participates when governance cleanup affects DATA ownership, source/provenance pointers, or data readiness. It does not become a generic file-cleanup skill and must not silently alter PIT/source certification.

Audit research/optimize/validation/performance/profit_sum/release and other skills for overlap, orphan status, wrong responsibilities, routing underuse, obsolete semantics, and dispatch HOW duplication.

After this optimization, dispatches should normally name a task_class plus only genuinely needed project skills; workflow policy owns composition semantics. Avoid conservative all-skills supersets.

## Governance skill bundles

Encode concise workflow bundles so future dispatches can be reduced to WHAT + task_class:

- governance_audit:
  workspace-hygiene -> rule_audit
- governance_repair:
  workspace-hygiene -> rule_audit -> backup before first mutation -> rule_audit repair -> workspace-hygiene verification
- repository_cleanup:
  workspace-hygiene -> rule_audit classification -> backup -> cleanup -> workspace-hygiene verification
- architecture_cleanup:
  workspace-hygiene -> rule_audit -> backup -> cleanup as needed -> rule_audit final audit -> workspace-hygiene final verification
- data-governance cleanup:
  add data only when DATA semantics/provenance/ownership are actually in scope.

Do not create a new master "governance skill". Workflow policy orchestrates; skills own HOW.

## Jev integration

Jev should reduce expensive semantic work, not add a mandatory second opinion to every step.

Use cheap deterministic facts first, then compact Jev classification/decision, then deep Sol/Astra review only for the ambiguous/high-value subset.

Batch Jev input. Do not call once per file. Minimize to facts such as:
- path / role / canonical owner;
- hash/size/reference count where practical;
- active/cold/legacy state;
- conflicting pointers;
- deterministic findings;
- candidate disposition;
- exact evidence fingerprint.

Cache materially identical classifications by decision class + evidence fingerprint. Changed evidence invalidates reuse.

Delegation levels:

A. DECIDE
Low-risk, reversible, preauthorized, non-canonical-truth choices. Jev may make the final bounded selection (e.g. read priority, lawful next path, low-risk classification).

B. DECIDE_WITH_GUARDS
Repo-affecting but preauthorized/reversible choices. Jev may select after deterministic guards and backup requirements pass (e.g. guarded MOVE/MERGE/ARCHIVE/SLIM).

C. ADVISE_ONLY
Canonical authority changes outside this task, PIT/source certification, hard validation PASS/FAIL, Freeze/production, cross-Job transition, unique-evidence deletion, destructive action, or other reserved user gates.

Deterministic facts/tests/CI/hashes/PIT/source evidence always outrank Jev.

For workspace-hygiene/rule_audit/cleanup/data and other governance work, invoke Jev when classification/priority/disposition is materially ambiguous; skip with explicit reason when deterministic unique answer/no meaningful decision/cached result/unavailable.

If a gitignored local `.env` contains a previously user-permitted `TYPESAFE_API_KEY` or `JEV_API_KEY`, it may be loaded into process memory only for Jev invocation. Never print, log, commit, serialize, or copy the secret. If no usable credential is available, deterministic fallback is non-blocking and must be recorded accurately.

## Runtime routing

Use the lowest sufficient automatic tier. Do not climb stepwise when the task fingerprint already requires a higher tier.

Automatic tiers only:
1. LUNA_LOW
   - exact mechanical checks, path/hash/CI/status/grep/format/simple extraction.
2. LUNA_MEDIUM
   - bulk deterministic inventory/classification/table processing/fixed replay/manifest work.
3. SOL_HIGH
   - normal semantic research/governance repair, PIT/source reasoning, multi-file reasoning, nontrivial debugging.
4. SOL_XHIGH
   - hard causal/semantic conflicts, complex interaction reconciliation, difficult terminal audit, contradictory evidence, high governance/PIT risk.
5. ASTRA_HIGH
   - architecture design, multi-system integration, new Job scenario/preauthorization design, major workflow/governance redesign, high-blast-radius integration.

Non-automatic:
- ASTRA_XHIGH
- ASTRA_MAX
- PRO mode

If Astra XHigh/Max or Pro appears justified, do not activate it. Emit a concise recommendation with the exact work unit, why Astra High/standard is insufficient, expected benefit, and what unresolved risk it addresses; wait for explicit user command.

Never escalate only because a task is important. Before escalation, verify:
- incremental read already used;
- exact pointers used;
- unchanged-hash rereads avoided;
- registry/status/terminal evidence reused;
- context is not merely bloated/dirty.

If desired abstract profiles do not map 1:1 to installed runtime identifiers, maintain an explicit adapter and record the effective model/reasoning. Do not silently substitute a materially weaker tier.

## Context/token budget and knowledge non-regression

Turn context efficiency into enforceable workflow, not prose advice:

- Normal recovery: README -> CURRENT_STATUS -> active control pair when active -> exact authority/evidence pointers only.
- No full-repo semantic scan unless a concrete unresolved architecture/hygiene question cannot be answered by inventory/index/exact pointers.
- Unchanged verified hash: do not reread full content without explicit reason.
- Use exact section/row/path/hash before broad read.
- Filter/summarize large tables programmatically before semantic review.
- RESULTS/HISTORY are cold and opened only by exact pointer.
- Continue with delta + pointers, not replayed conversation/history.
- OpenClaw maintains only minimal working state; repo is long-term memory.
- Codex long output is reduced to terminal evidence + machine manifest + exact pointers; do not feed whole logs back into supervisor context.
- Jev receives compact typed facts, never raw large repo payloads when fingerprints/facts suffice.
- Reuse trustworthy same-lineage agent/thread/work unit before spawning new work.
- One canonical current-status owner; avoid multiple handoff/summary files repeating mutable truth.
- Durable research conclusions and closed paths live in RESEARCH_KNOWLEDGE_REGISTRY / canonical evidence and must not be re-proven unless the registered reopen condition/dependency change occurs.
- "Unknown in current context" means first query durable owners, not rescan the repository.

Add deterministic tests/lint/enforcement where practical for:
- broken/stale canonical pointers;
- selected/required skill path existence;
- duplicate/competing authority declarations;
- workflow-routing projection drift;
- forbidden automatic Astra XHigh/Max/Pro activation;
- missing scenario/preauthorization/reserved-gate fields for new material Job Contracts;
- stale legacy routing that causes unnecessary full rereads or repeated closed-path work where machine-detectable.

Do not invent token savings numbers. Record measurable reads/repeated-hash avoidance only when actually measured.

## Repository/document audit scope

Inventory the repository as a system and classify current governance-era artifacts. At minimum inspect and reconcile:

- README, AGENTS, WORKSPACE_POLICY, CURRENT_STATUS, ROADMAP, ACTIVE_JOB_CONTRACT, MAINLINE_AUTHORIZATION;
- SKILL_ROUTING_POLICY and its tool/test consumers;
- ARCHITECTURE_REVIEW_STATE;
- RESEARCH_KNOWLEDGE_REGISTRY;
- SKILLS/* and router/preflight/finalize/CI wiring;
- CENTRAL/DATA/MODEL/CODE/tools/SKILLS/RESULTS/HISTORY/docs/tests/.github folder-role map;
- wrong-location files, stale signposts, dead paths, circular/duplicate pointers, orphan/redundant governance artifacts;
- stale HANDOFF-era routing and whether root HANDOFF remains necessary/current;
- legacy "Run One/Run Two" wording used as current governance rather than historical provenance;
- old controller assumptions that conflict with OpenClaw supervisor while preserving the single canonical control-plane invariant;
- gpt-dispatch authoritative-path boundaries;
- local-only runtime/cache/temp artifacts leaking into canonical tree;
- backup manifests/index consistency;
- completed audits/logs in active-authority locations;
- skill names/paths that policy expects but repository no longer contains;
- policy statements that are not actually enforced by preflight/CI/tools.

Classify artifacts as:
KEEP / UPDATE / MERGE / MOVE / ARCHIVE / DELETE_CANDIDATE.
Execute preauthorized UPDATE/MERGE/MOVE/ARCHIVE/SLIM only after required backup and deterministic/Jev disposition checks. Do not delete unique evidence.

## OpenClaw integration

The repo remains canonical. OpenClaw workspace policy must be thin and non-authoritative.

If the local OpenClaw workspace policy at `C:\Users\User\.openclaw\workspace\AGENTS.md` is accessible and a safe local backup can be made, synchronize it to a minimal bootstrap/supervisor contract that points back to the repo's README/AGENTS/WORKSPACE_POLICY and contains only:
- repo path;
- main/gpt-dispatch truth/control roles;
- recover/minimal-context rule;
- READY/RUNNING/COMPLETE supervision;
- same-Job preauthorization behavior;
- true user gates;
- no parallel truth;
- no automatic Astra XHigh/Max/Pro.

Do not copy the full WORKSPACE_POLICY into OpenClaw workspace. If external workspace write is unavailable or outside allowed execution scope, do not block repo governance; produce an exact minimal sync payload/pointer in terminal evidence for later application.

## Backup and cleanup order

Phase A is read-only inventory/classification.
Before the first repo governance/structure mutation, execute Backup Skill and snapshot every affected existing file, preserving paths/hashes/provenance and rollback notes.
Then repair.
Then execute only preauthorized cleanup dispositions.
Then re-run deterministic hygiene/rule audits.

Do not take a broad backup of unrelated model/data artifacts. Scope to files actually affected by governance/structure changes.

## Required concrete repairs to investigate, not blindly assume

- `SKILLS/cleanup/SKILL.md` expected path is absent on current main: determine whether moved/retired/global/historical; restore/adapt only if needed.
- workspace-hygiene still mentions stale `HANDOFF.md` semantics: reconcile with current README recovery model.
- WORKSPACE_POLICY currently contains old "no daemon/watcher/background service/new agent tier" wording: reconcile with OpenClaw supervisor without permitting a second canonical controller.
- SKILL_ROUTING_POLICY has expanded beyond its name into runtime/Jev routing: consolidate canonical semantics under WORKSPACE_POLICY and demote JSON to machine projection/enforcement map.
- current runtime profiles are more granular/inconsistent than the newly user-approved six-class policy; migrate router/tests/tooling to:
  auto = Luna Low, Luna Medium, Sol High, Sol XHigh, Astra High;
  non-auto = Astra XHigh/Max and Pro recommendation-only.
- ensure Job-start scenario inventory + preauthorization matrix is formalized before future large work.
- ensure Jev is used as a classification accelerator/delegated bounded decision engine instead of merely duplicating every decision.
- ensure current Job4.5 research decision remains unchanged through this governance task.

## Work units

W0 — minimal recovery + deterministic task inventory + route decision.
W1 — read-only governance architecture/workspace/skill/data/signpost audit.
W2 — scenario inventory + preauthorization/reserved-gate design.
W3 — canonical workflow-governance consolidation in WORKSPACE_POLICY/README/AGENTS and machine projection alignment.
W4 — skill architecture repair/normalization, including cleanup discovery/restoration if required.
W5 — runtime router + Jev delegation/checkpoint + context-budget enforcement/tool/test repair.
W6 — bounded classified cleanup/move/archive/slim after backup.
W7 — OpenClaw thin-supervisor sync attempt or exact sync payload.
W8 — post-change workspace-hygiene + rule_audit + CI/preflight/skill-router tests + independent semantic review.
W9 — terminal evidence, exact-SHA governance CI, dispatch sync; restore/preserve Job4.5 research decision gate.

Do not stop between routine work units. A blocked path must continue any other lawful in-envelope work. Stop only for a true reserved user gate or when no productive in-envelope path remains.

## Completion criteria

- one canonical Workflow Governance owner: WORKSPACE_POLICY;
- README/AGENTS/WORKSPACE_POLICY/router/tool/test roles are coherent and non-duplicative;
- explicit AI responsibility map for User/ChatGPT/OpenClaw/Codex/Jev/GitHub;
- formal scenario inventory + preauthorization/reserved-gate mechanism for future material Jobs/tasks;
- skill roles and bundles normalized; no unexplained overlap/orphan/missing expected skill;
- cleanup procedure restored/adapted if actually required;
- Jev delegation levels and governance checkpoints implemented with deterministic fallback;
- automatic runtime routing exactly limited to Luna Low/Medium, Sol High/XHigh, Astra High;
- Astra XHigh/Max and Pro are recommendation-only, never automatic;
- context/token and durable-knowledge reuse policy has enforceable checks where practical;
- wrong/missing signposts and stale legacy governance are repaired/classified;
- DATA ownership/provenance boundaries remain intact;
- no unique evidence lost; backup and rollback evidence complete;
- OpenClaw supervisor is thin/non-authoritative or exact external sync payload is emitted;
- manual GPT->Codex path remains valid;
- Job4.5 research state/baseline/pending decision unchanged;
- post-change workspace-hygiene PASS;
- post-change rule_audit Total Unresolved = 0;
- relevant router/preflight/CI/tests PASS;
- exact pushed-SHA governance CI PASS;
- terminal gpt-dispatch sync COMPLETE.

## Reserved gates for this task

Do not authorize or perform:
- research-baseline adoption or model/strategy changes;
- Freeze or production promotion;
- Job5/6 transition;
- 2026 outcome access;
- paid purchase/new credential/user-account action;
- unique-evidence deletion;
- hard investment/risk guard relaxation;
- Astra XHigh/Max;
- Pro mode.

If any of these becomes genuinely necessary, finish all other lawful work first and present the smallest exact decision package.
