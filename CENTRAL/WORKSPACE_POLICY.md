# Workspace Policy

## Read Minimization

Use the normal recovery read order in `README.md`, then read only current-task referenced artifacts.

Do not routinely read `DATA/Initials/`, archived bootstrap files, original `Initial_Files/`, `CENTRAL/OPEN_PROBLEMS.md`, or `HISTORY/`.

Run One evidence access should use metadata/path/hash first, targeted semantic read second. Whole-repo semantic reread is prohibited absent a concrete blocker.

## Authority Routing And Token-Efficient Recovery

- A mutable fact has one canonical owner. Current project state belongs in `CENTRAL/CURRENT_STATUS.md`; dispatch instruction in `origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md`; dispatch execution state in `origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md`; formal model rules in `MODEL/`; data semantics and PIT rules in `DATA/DATA_CATALOG.md`; source, hash, and provenance facts in `DATA/SOURCE_MANIFEST.md`; terminal task result in `RESULTS/`; and durable decisions, plans, and requests in their appropriate `HISTORY/` zone. File responsibility, not human identity, determines the workflow allowed to update it; the user remains highest authority.
- `CENTRAL/DISCUSSION_BRIEF.md` is discussion/recovery context, not current authority. `CENTRAL/OPEN_PROBLEMS.md` remains the non-mainline backlog owner.
- Normal recovery is incremental: inspect recent commits, the prior executor relative to `HEAD`, its diff, and only evidence needed for the active gate. Full bootstrap recovery is for a new workspace, reset state, or insufficient authority chain.
- Large tables and manifests start from the narrowest exact row, section, hash, or filter; broaden only when that slice cannot decide the active gate. Dispatches cite their canonical owner rather than re-inline its HOW.
- The dispatch pair contains only active task, state, scope, acceptance token, and needed authority paths. Integrity, declared path existence, and write scope are required; arbitrary small payload-byte limits are not.
- Consume frozen authority by verified path and hash; do not copy it into a handoff or re-search/reinterpret it. Record only what reproduces the decision.
- Each task has one primary human-readable result and, when applicable, one machine-readable table or manifest. Diagnostics reference them rather than duplicating their facts.
- Verification and backup are scoped to changed ownership and acceptance criteria. Preserve affected originals and manifests, not broad duplicate snapshots of unrelated authority.
- `CENTRAL/CURRENT_STATUS.md` is a replace-not-append current-state record: a terminal sync replaces superseded narrative with the concise operative conclusion, blockers, boundaries, next gate, and cold/on-demand evidence pointers. It must not become a chronological job diary or duplicate completed result content.
- A user-approved job/module ownership delta is not durable authority until every affected canonical owner is synchronized in the same approved governance change. Later dispatches must not rely on conversation-only boundaries.

### Advisory Intelligence And Runtime Routing

- Deterministic rules, exact authority, tests, CI, hashes, and PIT/source validation outrank Jev output. Jev/System One is a typed bounded decision engine within the delegated classes below; it cannot create canonical truth, Freeze or promote a model, alter Roadmap/user gates, certify PIT/source integrity, delete unique evidence, override a deterministic failure, or generate live G/I/M investment truth. A probability or classification is never proof.
- Jev confidence is metadata, not a binary permission gate; do not invent a universal threshold. Low-confidence output may still inform LOW-risk routing with uncertainty preserved. Effect is risk-governed: LOW may select bounded context/read priority and lawful ordering; MEDIUM may rank lawful blocker/candidate/readiness/data/interaction paths subject to evidence checks; HIGH may triage cleanup, PIT/source, Freeze/promotion, roadmap/job transition, and destructive-action concerns. A guarded, preauthorized reversible cleanup selection may be acted on only through the explicit `DECIDE_WITH_GUARDS` resolver after backup and deterministic checks; the other HIGH cases remain advisory. Deterministic facts and reserved user gates always own the decision.
- Eligible lifecycle checkpoints are TASK_START_CONTEXT, MULTI_PATH_NEXT_ACTION, BLOCKED_PRECHECK, CANDIDATE_TRIAGE, MODEL_READINESS, DATA_READINESS, INTERACTION_REVIEW, CLEANUP_QUARANTINE_TRIAGE, TERMINAL_UNRESOLVED_RISK, and NEXT_RUNTIME_RECOMMENDATION. Do not invoke Jev in every replay/test loop. Each eligible checkpoint must invoke Jev with minimized typed input or record an explicit valid skip reason, deterministic facts, and fallback. Unavailable/malformed Jev is non-blocking; disagreement with exact authority/tests/CI/hash/PIT/source evidence is recorded and deterministic evidence wins.
- `tools/jev_checkpoints.py` owns the small invocation/cache/evidence seam. Cache only identical decision class plus canonical input/evidence fingerprint; changed evidence invalidates reuse. Never transmit secrets or raw large repository payloads when compact facts/hashes suffice. This policy owns risk effects and checkpoint semantics; `CENTRAL/SKILL_ROUTING_POLICY.json` is their checked machine projection. Terminal evidence carries one auditable checkpoint manifest and keeps model/data readiness dimensions separate. The terminal audit requires a next-runtime recommendation when a plausible next task/decision exists.
- Model readiness separately records maturity, alpha/effect strength, cross-year/regime robustness, strongest-year dependence, interaction coverage, parameter-neighborhood stability, concentration/utilization side effects, downside/MDD, turnover/cost/execution sensitivity, benchmark dependence, hindsight/leakage risk, candidate uniqueness, lineage/reproducibility, and unresolved material paths. Data readiness separately records definition/reference completeness, bytes, rebuildability, replay verification, PIT certification, restore testing, provenance, decision-time availability, semantic/legacy incompatibilities, coverage gaps, and each gap's interpretation/promotion impact. Do not collapse these dimensions into one PASS.
- NEXT_RUNTIME_RECOMMENDATION is recorded in each terminal package with next task type; GPT coordinator model class and reasoning; Codex execution profile; rationale; exact context and cold paths; expected workload; escalation condition; Jev start/classes; and supporting hashes where practical. Recommendations are advisory and become stale if scope changes; user-selected runtime remains authoritative.
- Runtime routing recommends stable LEVEL IDs: LEVEL_1 mechanical, LEVEL_2 fixed deterministic work, LEVEL_3 ordinary semantic/research/implementation, LEVEL_4 difficult causal/governance/integration, through automatic LEVEL_5. `CENTRAL/AI_RUNTIME_LEVELS.json` solely owns current concrete model/version/reasoning and automatic/manual classification. Above LEVEL_5 remains exact parent-task AND work-unit user-command only; Jev/Dot may recommend but cannot activate or carry a grant to another unit/task. Automatic recommendations are advisory: record recommended, resolved and actual runtime separately and continue at an available lawful automatic profile. An explicitly selected stable dispatch LEVEL is a runtime configuration contract: normal preflight fresh native metadata must match its resolved runtime, otherwise MISS_MODEL before RUNNING with zero retry consumption. Recheck every entry; a corrected runtime clears MISS_MODEL immediately. This latest configuration rule does not turn a legacy advisory profile recommendation into a permission gate. READY display contains both recommended_level and mapping-derived recommended_runtime_display. Host availability and model/effort claims require native evidence; a route label grants no activation/writer authority. A scoped user override cannot bypass deterministic guards.
- Token/context minimization is evidence preserving: do not reread a full file at an unchanged verified hash without a reason; use exact pointers/sections before broad reads; summarize or filter large tables programmatically before semantic review; read cold `RESULTS/` or `HISTORY/` only by exact evidence pointer; carry continuation deltas plus exact pointers instead of replaying full history; keep one primary result and one machine manifest where practical; reference skill HOW rather than pasting it into dispatch; and reserve full replay for a changed semantic dependency or a formal gate that requires it. Read counts, bytes/characters, and repeated-hash reads may be measured when practical, but token savings must not be invented.

### Bounded Automatic Retry

- One durable budget per canonical work unit, normalized causal predicate and mechanism/assumption path: initial attempt, retry #1, retry #2. A failed retry #2 is EXHAUSTED; retry #3 is forbidden. Counters never reset on Continue, resume, restart, host/agent/thread change, labels, wrappers or parameters preserving the same causal mechanism. A -> B -> A keeps exhausted A.
- Persist the closed task-bound work/root/path plan and reservation/result journal in the existing RUNNING control state before executing an attempt. All executor/supervisor/work-unit retries use `tools/job_controller.py` guarded-attempt entry and the same `tools/retry_guard.py` accounting. A reservation whose result is unavailable cannot be replayed; resolve its evidence first. Durable publication failure is non-execution, never an implicit reset. No new lifecycle state, scheduler or service is introduced.
- The immutable plan fixes aliases, causal predicates, mechanism/assumption identities, causal input paths, authorized commands and alternatives. Unknown names do not create tuples. New causal input bytes must be independently verified against the plan-declared input binding; materially changed roots and genuinely different mechanisms require explicit evidence-backed plan facts. An explicit user reopen must be bound to the exact task/unit/path in the authoritative ingress and consumed once; arbitrary caller booleans or labels confer no reset.
- After exhaustion, execute an actionable already-authorized genuinely different path autonomously. Otherwise report the normalized cause/path, all three actions/results/evidence, why repetition is noncausal, every alternative with authorization/actionability/reserved disposition, and exact unblock evidence/decision. Jev may rank lawful alternatives but cannot bypass the ceiling, change accounting, invent authority or suppress an available path. Governance terminals never auto-create another governance task.

## Skill-First Dispatch Contract

READY construction/publication and prevention of preparation failures are owned
by `CENTRAL/DISPATCH_CONTRACT.md`. Read that exact pointer for dispatch creation,
modification, repair, resume or readiness validation. This policy retains lifecycle,
authority and WHEN ownership; selected Skills retain procedure ownership.

WORKSPACE_POLICY is the sole WHEN owner. Selected project Skills solely own HOW: reads, pre-checks, work, post-checks, major/full checks, evidence and fail-closed procedure. Dispatch states WHAT and references the selected procedures; global skills are supporting methods, never competing project trigger owners.

| Situation / task_class | Required project Skills |
|---|---|
| governance_audit | workspace-hygiene, rule_audit |
| governance_repair | workspace-hygiene, rule_audit; Backup only for a declared protected rollback need |
| repository_cleanup / architecture_cleanup | workspace-hygiene, rule_audit, cleanup; Backup only for a declared protected rollback need |
| research_data | research, data |
| research / data | corresponding research / data Skill |
| validation / freeze_validation; Candidate, baseline or model lifecycle change | validation |
| optimize; Candidate search / formation | research, optimize, validation |
| performance / profit_sum | corresponding fixed-package evaluation Skill |
| release; explicitly authorized production milestone | workspace-hygiene, backup, data, validation, performance, release |
| documentation / ordinary code / review | declared task-class supporting methods; affected paths add only the required project owner |

The one machine block below is the checked Action x Owner x Invalidation contract. `scope_paths` means intended mutation scope only; optional `read_paths` identifies read/evidence inputs and never selects a project Skill. Optional comma-separated `task_actions` names explicit domain or protected rollback actions from this contract. Unknown or duplicate actions fail closed. Reading README/AGENTS/MODEL/DATA/CODE/governance files never triggers their owner. Purpose, actual mutation owner and explicit action select required procedures. Navigation receives lightweight workspace/reference integrity; ordinary lifecycle/status writes receive generic identity/scope integrity. A semantic governance change through navigation or an otherwise lifecycle-only file must declare GOVERNANCE_SEMANTICS; ordinary state synchronization carries no such meaning. Model/Candidate/Freeze semantic changes or MODEL_VALIDATE require Validation; data/source/PIT changes or DATA_READINESS/DATA_CERTIFY require Data. Generic implementation follows the affected behavior and task actions, rather than treating every tools/CODE path as governance/model authority. Evidence output alone selects no domain owner.

Terminal/CI compare the actual delta with declared mutation scope, allowing only the canonical generic lifecycle paths and exact task-named generated receipts. Undeclared mutations fail closed even when a read path or executor-written inventory names them. Changed owner procedures remain mandatory and never grant new task authority. Required/use Skills must match the selected set exactly. During an already acquired legacy lock, only the verified exact dispatch-base selection may remain frozen; new required mutation owners cannot be omitted. New READY uses the current base's contract. Global supporting methods cannot remove project requirements.

Selected Skills own HOW and their full/major checks. At the final stable relevant state, the executor runs selected checks once. Each receipt binds task/input/base/status, Skill/check/command semantics and sources, relevant target/input hashes, checked-state fingerprint and output/result hash. Skill source bytes remain bound; unchanged check definitions may reuse when only another check declaration changes, while changed shared Skill prose/preconditions invalidate all its checks. Unknown or undeclared input scope is fresh-required. A missing, failed or incomplete result, changed relevant inputs/checker/command/Skill semantics, explicit fresh acceptance or named high-risk reserved gate invalidates only the affected predicate. Reuse is recorded as REUSE_PRIOR_PASS; it never pretends a new execution occurred. Mutation ordering should finish shared invalidators before final checks; conceptual pre/post labels do not require duplicate executions.

Terminal/finalizer verifies receipts without rerunning unchanged domain checks. Exact-SHA remote CI always checks task/input/base/status/token/SHA, actual scope, receipt integrity and lightweight domain-neutral lifecycle tests; it reuses unchanged selected PASS receipts and executes only invalidated or explicitly fresh-required selected checks. No domain suite may be hidden in generic CI. Stale or missing terminal/manual evidence fails closed. These closure checks do not imply successful task work, promotion or release. COMPLETE requires all authorized work complete; FAILED/BLOCKED preserve honest failed/skipped work and reasons.


Only selected Skills are read for execution. Rule Audit reads other affected owner files solely when its approved audit scope needs them; that is source inspection, not invoking those Skills. Unchanged verified pointers remain reusable and RESULTS/HISTORY stay cold/on-demand.

The active Job envelope and coordinator/executor planning ownership remain unchanged. Deferred architecture review is advisory at natural boundaries; DUE cannot interrupt an authorized ACTIVE task. Runtime and Jev choices remain advisory under the exact existing permission gates.

## Workflow Governance And Delegation

GitHub is the durable project truth. The user owns reserved decisions; ChatGPT coordinates architecture, material research direction, Job planning, and decision packages; Dot may supervise recovery, continuation, monitoring, routing, and escalation; Codex executes repository changes, tests, audit, and evidence; Jev makes only typed bounded choices within delegated authority. Dot session state, chat context, and Jev output are not independent controllers or canonical knowledge. The manual ChatGPT-to-Codex `Read`/`Go`/`Continue`/`do job` path remains valid. Both manual and supervisor entrances must compare exact task/input/base identity before READY publication and RUNNING acquisition; a stale or occupied lock is never overwritten. A supervisor may run continuously only as a consumer of the one repo control plane.

The shared lifecycle is RECOVER -> SCENARIO INVENTORY -> PREAUTHORIZATION CHECK -> TASK CLASSIFICATION -> SKILL/RUNTIME/JEV ROUTING -> READY -> RUNNING -> BOUNDED WORK UNITS -> DETERMINISTIC VALIDATION -> MATERIAL JEV CHECKPOINT -> COMPLETE -> AUTHORIZED CONTINUATION OR USER GATE. READY publication belongs to the authorized control plane; Codex remains the single canonical writer after its atomic RUNNING lock. Internal checkpoints do not terminate a Roadmap-Job lock.

Before freezing a new Job or material governance/architecture task, the coordinator records a concise Scenario Inventory. The active Contract exposes each foreseeable decision's scenario, permitted action and paths, actor, guards, evidence, rollback, and escalation as `PREAUTHORIZED`, `PREAUTHORIZED_WITH_GUARDS`, or `RESERVED_USER_DECISION`. A new situation first tests membership in an approved class; uncertainty does not silently expand the class. Routine same-Job continuation, deterministic checks, mechanical repairs, bounded candidates, and lawful next experiments are preauthorized within the Contract. Research-baseline adoption is guarded only when that Contract explicitly grants it and exact evidence passes; evidence-dominant same-Job research-baseline adoption is autonomous under the effective Job authority, with model lifecycle/source validation preserved; unresolved material trade-offs remain reserved. Guarded governance MOVE/MERGE/ARCHIVE/SLIM requires classification, canonical-owner/reference checks, proven exact rollback and preservation of unique evidence; Backup is selected only for a protected rollback need. Freeze/production, cross-Job transition, 2026 access, hard-guard relaxation, new paid access or credentials, unique-evidence deletion, irreversible action, and unresolved material strategy choices remain user decisions. A child unit inherits approval and does not create a second gate.

Skill bundles are workflow composition, not a master governance skill: `governance_audit` = workspace-hygiene -> rule_audit; `governance_repair` = workspace-hygiene -> rule_audit -> protected rollback when required -> repair -> workspace-hygiene; `repository_cleanup` = workspace-hygiene -> rule_audit classification -> protected rollback when required -> cleanup -> workspace-hygiene; `architecture_cleanup` adds a final rule_audit. Add data only when DATA meaning, provenance, ownership, or readiness is in scope. Backup protects rollback; rule_audit decides governance semantics; cleanup executes a classified disposition; workspace-hygiene observes actual state. Dispatches normally state WHAT, task_class, and only genuinely needed project skills.

Jev delegation is `DECIDE` for low-risk reversible noncanonical read/routing choices, `DECIDE_WITH_GUARDS` for an allowlisted reversible repo action after deterministic guards and backup, and `ADVISE_ONLY` for canonical authority, PIT/source certification, hard PASS/FAIL, Freeze/production, cross-Job transitions, unique-evidence deletion, and other reserved gates. Invoke compact batch classification only for material ambiguity; unchanged decision-class plus evidence fingerprint may reuse a cached answer. A deterministic unique answer, irrelevant checkpoint, unavailable credential, or malformed response records an explicit skip/fallback. Never invent a confidence cutoff or treat advice as authority. Only already permitted local Jev credentials may be used transiently in process memory; never print or persist a value.

Normal recovery reads README -> CURRENT_STATUS -> active control pair -> exact needed owner/evidence pointer. Query the research knowledge registry before reopening a closed path; an unchanged hash permits reuse only when trustworthy content or a sufficient semantic baton is available. Filter large tables before semantic review, keep RESULTS/HISTORY cold, carry continuation deltas and pointers, and never claim invented token savings. Broken canonical pointers, missing required skills, routing projection drift, nonautomatic runtime activation, and absent future scenario/reserved-gate fields are deterministic failures where checked by tooling and CI.

The following machine block is the human-owned routing contract. `tools/workflow_policy_projection.py` verifies its SHA256 and projected fields in `CENTRAL/SKILL_ROUTING_POLICY.json`; the JSON is an enforcement artifact, not a second policy owner.

```workflow-routing-projection
{
  "skill_bundles": {
    "governance_audit": [
      "workspace-hygiene",
      "rule_audit"
    ],
    "governance_repair": [
      "workspace-hygiene",
      "rule_audit",
      "rule_audit",
      "workspace-hygiene"
    ],
    "repository_cleanup": [
      "workspace-hygiene",
      "rule_audit",
      "cleanup",
      "workspace-hygiene"
    ],
    "architecture_cleanup": [
      "workspace-hygiene",
      "rule_audit",
      "cleanup",
      "rule_audit",
      "workspace-hygiene"
    ]
  },
  "jev_delegation": [
    "DECIDE",
    "DECIDE_WITH_GUARDS",
    "ADVISE_ONLY"
  ],
  "reserved_gates": [
    "freeze_or_production",
    "job_transition",
    "2026_outcomes",
    "hard_guard_relaxation",
    "new_paid_access_or_credential",
    "unique_evidence_deletion",
    "irreversible_action",
    "unresolved_material_strategy_choice",
    "primary_kpi_change",
    "g_material_defense_tradeoff",
    "job_floor_after_exhaustion",
    "annual_deficit_after_exhaustion",
    "jackpot_material_tradeoff",
    "nonautomatic_runtime_activation"
  ],
  "continuation": {
    "authority": "COMPOSED_CANONICAL",
    "task_complete_is_job_complete": false,
    "next_task_jev_checkpoint": "NEXT_TASK_REVIEW",
    "next_task_jev_required": true,
    "jev_dispositions": [
      "DO_NOW",
      "DEFER",
      "NO_ACTIONABLE_VALUE",
      "CLOSED_BY_EVIDENCE"
    ],
    "supervisor_actions": [
      "START_READY",
      "MONITOR_RUNNING",
      "RESUME_INTERRUPTED",
      "WAIT_EXTERNAL_OR_CI",
      "PUBLISH_NEXT_SAME_JOB_READY",
      "USER_GATE",
      "JOB_COMPLETE",
      "BLOCKED_EXHAUSTED",
      "REJECT_CONFLICT"
    ],
    "superseded_task_ids": [
      "GOV-AUTONOMOUS-JOB-EXECUTION-CONTRACT-20260930"
    ],
    "supervisor_role": "SUPERVISOR",
    "current_actor": "DOT",
    "canonical_executor": "CODEX_SINGLE_WRITER",
    "permission_layer": "VENDOR_INDEPENDENT_DETERMINISTIC",
    "governance_terminal_requires_new_user_command": true,
    "governance_next_ready_auto_publish": false,
    "capability_gap_blocks_research": false
  },
  "manual_authorization_scope": [
    "parent_task_id",
    "work_unit_id",
    "profile",
    "EXPLICIT_USER_COMMAND"
  ],
  "task_levels": {
    "mechanical": "LEVEL_1",
    "fixed_replay": "LEVEL_2",
    "bounded_semantic": "LEVEL_3",
    "ordinary_research": "LEVEL_3",
    "implementation": "LEVEL_3",
    "bug_fix": "LEVEL_3",
    "causal_reconciliation": "LEVEL_3",
    "hard_causal": "LEVEL_4",
    "pit_semantics": "LEVEL_4",
    "cross_module_transfer": "LEVEL_4",
    "governance_repair": "LEVEL_4",
    "architecture": "LEVEL_4",
    "architecture_ceiling": "LEVEL_4",
    "terminal_integration": "LEVEL_4"
  },
  "runtime_mapping_owner": "CENTRAL/AI_RUNTIME_LEVELS.json",
  "automatic_levels": [
    "LEVEL_1",
    "LEVEL_2",
    "LEVEL_3",
    "LEVEL_4",
    "LEVEL_5"
  ],
  "automatic_ceiling_level": "LEVEL_5",
  "escalation_level": "LEVEL_4",
  "retry_accounting": {
    "automatic_retries": 2,
    "identity": [
      "work_unit",
      "normalized_root_cause",
      "retry_path"
    ],
    "owner": "origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md",
    "exhausted_action": "AUTHORIZED_ALTERNATIVE_ELSE_EVIDENCE_BLOCKER"
  },
  "project_primary_skills": {
    "research_data": [
      "SKILLS/research/SKILL.md",
      "SKILLS/data/SKILL.md"
    ],
    "governance_audit": [
      "SKILLS/workspace-hygiene/SKILL.md",
      "SKILLS/rule_audit/SKILL.md"
    ],
    "governance_repair": [
      "SKILLS/workspace-hygiene/SKILL.md",
      "SKILLS/rule_audit/SKILL.md"
    ],
    "repository_cleanup": [
      "SKILLS/workspace-hygiene/SKILL.md",
      "SKILLS/rule_audit/SKILL.md",
      "SKILLS/cleanup/SKILL.md"
    ],
    "architecture_cleanup": [
      "SKILLS/workspace-hygiene/SKILL.md",
      "SKILLS/rule_audit/SKILL.md",
      "SKILLS/cleanup/SKILL.md"
    ],
    "research": [
      "SKILLS/research/SKILL.md"
    ],
    "data": [
      "SKILLS/data/SKILL.md"
    ],
    "validation": [
      "SKILLS/validation/SKILL.md"
    ],
    "freeze_validation": [
      "SKILLS/validation/SKILL.md"
    ],
    "optimize": [
      "SKILLS/research/SKILL.md",
      "SKILLS/optimize/SKILL.md",
      "SKILLS/validation/SKILL.md"
    ],
    "performance": [
      "SKILLS/performance/SKILL.md"
    ],
    "profit_sum": [
      "SKILLS/profit_sum/SKILL.md"
    ],
    "release": [
      "SKILLS/workspace-hygiene/SKILL.md",
      "SKILLS/backup/SKILL.md",
      "SKILLS/data/SKILL.md",
      "SKILLS/validation/SKILL.md",
      "SKILLS/performance/SKILL.md",
      "SKILLS/release/SKILL.md"
    ]
  },
  "task_classes": {
    "bug": [
      "global:diagnosing-bugs",
      "global:tdd",
      "global:implement",
      "global:code-review"
    ],
    "code_workflow": [
      "global:implement",
      "global:tdd",
      "global:code-review"
    ],
    "architecture_decision": [
      "global:improve-codebase-architecture"
    ],
    "large_feature": [
      "global:implement",
      "global:tdd",
      "global:code-review"
    ],
    "research_data": [],
    "documentation": [],
    "architecture_review": [
      "global:improve-codebase-architecture"
    ],
    "governance_audit": [],
    "governance_repair": [],
    "repository_cleanup": [],
    "architecture_cleanup": [],
    "research": [],
    "data": [],
    "validation": [],
    "freeze_validation": [],
    "optimize": [],
    "performance": [],
    "profit_sum": [],
    "release": []
  },
  "major_task_classes": [
    "optimize",
    "governance_repair",
    "architecture_cleanup",
    "repository_cleanup",
    "validation",
    "freeze_validation",
    "release"
  ],
  "path_skill_requirements": [],
  "skill_responsibility": {
    "when_owner": "CENTRAL/WORKSPACE_POLICY.md",
    "how_owner": "selected SKILLS/*/SKILL.md",
    "generic_lifecycle": "identity, lock, scope, status, token, SHA, CI, ACK and selected-skill completion integrity only"
  },
  "universal_ci_tests": [
    "tests.test_gpt_dispatch_write_scope",
    "tests.test_dispatch_payload_limits",
    "tests.test_dispatch_running_lock",
    "tests.test_remote_governance_verification",
    "tests.test_terminal_workflow_reliability"
  ],
  "action_owner_routing": {
    "schema_version": 2,
    "mutation_field": "scope_paths",
    "read_field": "read_paths",
    "action_field": "task_actions",
    "implicit_lifecycle_paths": [
      "CENTRAL/CURRENT_STATUS.md",
      "CENTRAL/ACTIVE_JOB_CONTRACT.json",
      "CENTRAL/MAINLINE_AUTHORIZATION.json",
      "CENTRAL/ARCHITECTURE_REVIEW_STATE.json"
    ],
    "generated_task_suffixes": [
      ".md",
      ".json",
      ".rollback.json",
      ".jev.json"
    ],
    "actions": {
      "MODEL_VALIDATE": [
        "SKILLS/validation/SKILL.md"
      ],
      "MODEL_SEMANTIC_CHANGE": [
        "SKILLS/validation/SKILL.md"
      ],
      "DATA_READINESS": [
        "SKILLS/data/SKILL.md"
      ],
      "DATA_CERTIFY": [
        "SKILLS/data/SKILL.md"
      ],
      "DATA_SEMANTIC_CHANGE": [
        "SKILLS/data/SKILL.md"
      ],
      "GOVERNANCE_SEMANTICS": [
        "SKILLS/workspace-hygiene/SKILL.md",
        "SKILLS/rule_audit/SKILL.md"
      ],
      "HISTORY_REWRITE": [
        "SKILLS/workspace-hygiene/SKILL.md",
        "SKILLS/rule_audit/SKILL.md",
        "SKILLS/backup/SKILL.md"
      ],
      "UNIQUE_LOCAL_MUTATION": [
        "SKILLS/backup/SKILL.md"
      ],
      "EXTERNAL_MUTATION": [
        "SKILLS/backup/SKILL.md"
      ],
      "RAW_REPRESENTATION_MUTATION": [
        "SKILLS/backup/SKILL.md"
      ],
      "UNIQUE_EVIDENCE_DELETE": [
        "SKILLS/workspace-hygiene/SKILL.md",
        "SKILLS/rule_audit/SKILL.md",
        "SKILLS/backup/SKILL.md"
      ],
      "FREEZE": [
        "SKILLS/validation/SKILL.md"
      ],
      "PRODUCTION": [
        "SKILLS/validation/SKILL.md",
        "SKILLS/data/SKILL.md"
      ]
    },
    "owners": [
      {
        "owner": "LIFECYCLE_STATE",
        "patterns": [
          "CENTRAL/CURRENT_STATUS.md",
          "CENTRAL/ACTIVE_JOB_CONTRACT.json",
          "CENTRAL/MAINLINE_AUTHORIZATION.json",
          "CENTRAL/ARCHITECTURE_REVIEW_STATE.json"
        ],
        "skills": []
      },
      {
        "owner": "NAVIGATION",
        "patterns": [
          "README.md",
          "AGENTS.md"
        ],
        "skills": [
          "SKILLS/workspace-hygiene/SKILL.md"
        ]
      },
      {
        "owner": "MODEL_AUTHORITY",
        "patterns": [
          "MODEL/**",
          "CODE/research/**",
          "tools/model_*.py",
          "tools/migrate_model*.py"
        ],
        "skills": [
          "SKILLS/validation/SKILL.md"
        ]
      },
      {
        "owner": "DATA_AUTHORITY",
        "patterns": [
          "DATA/*.md",
          "DATA/*.csv",
          "DATA/*.json",
          "DATA/raw/**",
          "DATA/source/**",
          "DATA/sources/**",
          "tools/data_*.py"
        ],
        "skills": [
          "SKILLS/data/SKILL.md"
        ]
      },
      {
        "owner": "RESEARCH_AUTHORITY",
        "patterns": [
          "CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json"
        ],
        "skills": [
          "SKILLS/research/SKILL.md"
        ]
      },
      {
        "owner": "GOVERNANCE_POLICY_ENFORCEMENT",
        "patterns": [
          "CENTRAL/WORKSPACE_POLICY.md",
          "CENTRAL/DISPATCH_CONTRACT.md",
          "CENTRAL/SKILL_ROUTING_POLICY.json",
          "CENTRAL/AI_RUNTIME_LEVELS.json",
          "SKILLS/**",
          ".github/**",
          "tools/skill_router.py",
          "tools/workflow_policy_projection.py",
          "tools/execution_readiness.py",
          "tools/do_job_preflight.ps1",
          "tools/finalize_dispatch.ps1",
          "tools/ack_dispatch.ps1",
          "tools/validate_*",
          "tools/job_controller.py",
          "tools/set_executor_status.ps1",
          "tools/gpt_dispatch*",
          "tools/remote_governance_verification.py",
          "CENTRAL/**"
        ],
        "skills": [
          "SKILLS/workspace-hygiene/SKILL.md",
          "SKILLS/rule_audit/SKILL.md"
        ]
      },
      {
        "owner": "EVIDENCE",
        "patterns": [
          "RESULTS/**",
          "DATA/derived/**"
        ],
        "skills": []
      },
      {
        "owner": "IMPLEMENTATION",
        "patterns": [
          "CODE/**",
          "tools/**",
          "tests/**"
        ],
        "skills": []
      }
    ],
    "reuse": "Exact task/input/base/status, Skill semantics, check/command/source and relevant input fingerprint; unknown inputs require fresh execution."
  }
}
```

## Temporary Research-Artifacts Lane

- `gpt-dispatch/TEMPORARY/` is the non-canonical execution/control scratch lane, distinct from `gpt-dispatch/DATA/Download/`. Use it only when intermediate work has real recovery value; trivial scratch files need no manifest ceremony. Canonical governance, model, code, data, and results remain forbidden to GPT.
- Its `TEMPORARY/MANIFEST.csv` owns `task_id,main_base_commit,path,created_at,topic,artifact_type,purpose,source_or_basis,status`; status is `TEMPORARY`, `PROMOTED`, `SUPERSEDED`, or `DISCARDABLE`.
- A managed, fully mapped `PROMOTED`, `SUPERSEDED`, or `DISCARDABLE` temporary set is non-blocking. Unmanaged, ambiguous, conflicting, or `TEMPORARY` active-owned files fail closed at preflight.
- A Temporary Sweep is required only before canonical promotion, formal phase/job closure, or approved cleanup execution.
- Cleanup planning may precede sweep closure. Approved scenario classes may execute guarded MOVE/MERGE/ARCHIVE/SLIM after sweep, classification, reference checks, and backup without another routine approval. Unique-evidence deletion and out-of-envelope destruction remain reserved. Cleanup never deletes a temporary artifact without a manifest disposition and mapping.

## Folder Ownership

- `CENTRAL/` is limited to active authority and concise current recovery aids; `gpt-dispatch` solely owns active control files. Completed audits belong in `RESULTS/`; historical decision/execution streams and dated superseded deltas belong in `HISTORY/`.
- `tools/` is limited to repository/local operational tooling. Model and research runners belong with their branch implementation under `CODE/`.
- `CODE/` owns model/research implementation and branch-local runners.
- `RESULTS/` owns reports and completed audit evidence, not active governance authority.
- `HISTORY/` owns archived decisions, logs, superseded evidence, legacy ingress records, and backups. `HISTORY/ingress/` is retired as a normal workflow lane: do not add newly consumed transport there. Existing items remain only when durable value is active or uncertain and must be classified in the applicable result before any deletion.
- Main has no `DATA/Download/` lane. A local managed `TEMPORARY/` scratch lane is permitted only under the manifest contract; `gpt-dispatch/DATA/Download/` is temporary ingress only and must never become canonical truth.

Repository-architecture rule audits must inventory these folders and classify every unexpected file; textual consistency alone is insufficient.

## Model Validation And Remote CI Gate

`SKILLS/validation/SKILL.md` owns the Candidate/Freeze promotion transaction. Candidate/Freeze promotion cannot bypass Validation; direct MODEL/LATEST writes that skip declared/effective dependency completeness checks are prohibited. `tools/model_version_audit.py` and `tools/model_reference_audit.py` are selected Validation Skill CI guards. During an explicit migration gate, CI verifies that the gate is present; ordinary model research/promotion remains fail-closed until a validated module Version cutover.

During any model research, optimization, or comparison, if an alternative has a clear purpose **or** a concrete benefit in any meaningful dimension, preserve it as traceable Candidate/Job evidence before it is discarded or the phase closes. Candidate creation, modification, comparison, combination, retention, promotion within the active Job, replacement, and rejection are autonomous unless the active Job Contract explicitly reserves an irreducible material trade-off. Freeze alone remains user-owned. Candidate status never replaces the current/frozen pointer or Validation requirements where those apply.

Normal model-research lifecycle is `research/data -> optimize -> Candidate -> validation -> profit_sum/performance as applicable -> iterate optimize when evidence warrants -> finalist Candidate(s) -> GPT coordinator review -> user Freeze -> validation Freeze profile -> release`. Not every task needs every procedure. `profit_sum` is the Job2 stacked/yearly-reset lens; Performance evaluates a fixed Candidate/package; Validation owns integrity/governance rather than performance. Project-local TW_Stock skills are the domain procedures; global methods are supporting HOW, and coordinator planning is never recreated as Codex HITL.

- The sole terminal-main-push path is `tools/finalize_dispatch.ps1`: validate the selected evidence's exact full task id/status and any terminal `CURRENT_STATUS` token locally, commit/push that final evidence, verify the exact pushed `main` SHA has a completed successful `.github/workflows/governance.yml` run, then control-plane ACK. Authentication discovery for that verification prefers `GITHUB_TOKEN`/`GH_TOKEN`, then the configured Git credential helper for `https://github.com`; credential material is never logged, stored, or committed. Authentication, query, missing run, pending run, cancelled run, failed run, wrong branch, or wrong commit all fail closed. No main change is permitted between this remote-green check and the control-plane ACK.

## Bootstrap Gate

Normal mainline work may begin only after bootstrap reaches the user approval gate.

Bootstrap must complete governance skeleton, Mission migration, Initial Files classification, `MIGRATION_COMPLETENESS_AUDIT`, `NEW_PROJECT_FIT_AUDIT`, final governance/rule audit where applicable, bootstrap archival under `DATA/Initials/`, Git exclusion for `DATA/Initials/`, GitHub repository identity verification, and Genesis Backup.

## Default Local Tool Architecture

- `GOVERNANCE_REOPEN` is the first-class corrective path from a terminal COMPLETE/BLOCKED/FAILED Contract; its default remains same-Job. It requires a task-bound `USER_AUTHORIZED_REOPEN` ingress, identical `reopen_job` and optional `reopen_from_job` metadata in the READY pair and ingress, no conflicting active task, false and matching 2026 state, canonical Contract reference, ROADMAP_JOB scope, and an exact main base/input. The target `reopen_job` must equal dispatch `mainline_job`. Omitted `reopen_from_job` means that same target must match the current Contract and MAINLINE_AUTHORIZATION. An explicitly named `reopen_from_job` must match both current owners; a different target must be the immediately preceding Roadmap phase, never an arbitrary backward jump or forward transition. This authorization is exact-task/input and one-use through the durable RUNNING lock; it never carries to later tasks. Preflight acquires RUNNING before the same owning executor may reactivate the authorized target Job and synchronize its canonical authority; prior terminal evidence and forward-transition history remain immutable. Subsequent target-Job work inherits its normal authority, and later forward re-entry requires a new normal explicit GOVERNANCE_TRANSITION. Reopen does not grant Freeze, production promotion, Job5/6, 2026 access, paid access/credentials, hard-guard relaxation, unique-evidence deletion, or an automatic research READY. Evidence-dominant research-baseline choices follow the composed authorized Job envelope and lifecycle guards. Future corrective reopens use normal preflight without a separate activation workaround. ACTIVE_JOB and forward GOVERNANCE_TRANSITION remain distinct fail-closed paths.

- `gpt-dispatch` authoritatively owns only `CENTRAL/CODEX_INPUT.md`, `CENTRAL/CODEX_JOB_STATE.md`, `DATA/Download/**`, and `TEMPORARY/**`; inherited repository files on that branch are a non-authoritative snapshot. Main never merges dispatch transactions.
- `main` owns canonical implementation, research, governance, results, and checkpoints. Local execution reads `origin/gpt-dispatch` through Git objects/runtime copies only.
- Feasibility is available for dispatches that need it, but is not mandatory for every READY transaction. When declared as a `FEASIBLE` reference, it must validate against the task and starting main commit; a declared required feasibility proof may not be deferred to execution.
- `do job` names the common executor entry, whether initiated manually or by a supervisor. At task start it reads fresh remote dispatch metadata before evaluating local hygiene, validates the exact main base and a READY pair, then atomically publishes `READY → RUNNING` on `origin/gpt-dispatch` with `executor_status: ACTIVE`. ACTIVE means the executor is continuing in its present control flow, not merely that a lock was once acquired; the executor must not intentionally end its turn with a progress-only response while lawful execution remains possible; an intermediate commentary checkpoint does not end execution. Normal work remains ACTIVE through its genuine `COMPLETE`, evidence-backed `BLOCKED`, or evidence-backed `FAILED` durable main checkpoint and matching terminal dispatch publish.
- Normal READY execution inherits a matching ACTIVE Job Contract. A first-class `GOVERNANCE_TRANSITION` READY is the post-terminal forward cross-Job path and is not a generic bypass: it requires a task-bound `USER_AUTHORIZED_TRANSITION` ingress, exact `transition_from_job` and `transition_to_job` metadata bound identically in the READY pair, a terminal non-ACTIVE Contract matching the current authorization, no conflicting active task, the next consecutive Roadmap phase, matching 2026 state, `ROADMAP_JOB` scope, and the exact main base. It cannot implicitly authorize Freeze, production promotion, unique-evidence deletion, or 2026 access. Preflight publishes RUNNING before the executor activates the target Job authority under that same task and outer lock; no separate activation commit or task is required.
- `execution_scope` defaults to `TASK` for legacy bounded dispatches. `ROADMAP_JOB` means the composed SPEC + ROADMAP(active Job) + MAINLINE_AUTHORIZATION + thin ACTIVE_JOB_CONTRACT + task delta is the Decision Envelope and the one outer RUNNING lock spans its internal work units. Internal `COMPLETE` and `BLOCKED_PATH` states are traceable checkpoints, never gpt-dispatch terminals; a blocked path must enumerate and continue an actionable in-envelope alternative. A Roadmap-Job outer `BLOCKED` requires one evidence package containing the blocked prerequisite, attempted in-envelope paths, every unattempted path and its non-actionability, exact evidence needed to unblock, and proof that no other productive in-envelope path remains. `PENDING` remains limited to a Contract-reserved user decision. A supervisor runtime may watch and resume through the existing control plane, but cannot become a second canonical controller, acquire a second lock, or create unsynchronized truth. `CENTRAL/ACTIVE_JOB_CONTRACT.json` owns only the active pointer/authorization/runtime state. It cannot duplicate SPEC KPI or ROADMAP Job objectives/search/completion rules.
- `PENDING` is only for an exact decision outside the active Job Contract or one of its explicit reserved-user decisions; record that decision and request with `set_executor_status.ps1 -Action PENDING`. In-envelope bugs, test failures, implementation choices, authorized source substitutions, candidate elimination, refactors, review findings, and repairable research failures are autonomous and must be repaired/rechecked without PENDING. `INTERRUPTED` is only for an external verification/result not yet available (including exact-SHA remote CI), an unavailable external dependency/input, an involuntary or unavoidable execution-environment/session ending, or a recoverable blocker that requires a future resume without a user decision. Completing a phase, backup, checkpoint, long duration, context conservation, or preference to stop never justifies `INTERRUPTED`. Once ACTIVE, continue through pre-check, backup, migration, post-check, local tests, commit, and push until a genuine external/user/blocker gate. Both activity markers are zero-side-effect and do not alter lock ownership, main checkpoints, or terminal ACK. `Continue` returns genuine PENDING/INTERRUPTED to ACTIVE on that same RUNNING lock without preflight or broad recovery. A second executor rejects a RUNNING task without rewriting it. Legal commits made by that same task do not self-stale it. An involuntary hard termination cannot always record a transition; the normal intentional path must therefore never yield while ACTIVE.
- Activity and reserved approval are separate facts. PENDING -> ACTIVE, generic Go / Continue / resume, inferred intent, executor notes, advisory booleans and executor-written "user-approved" claims never approve a reserved action. A resumed executor may continue diagnostics and the non-destructive decision package while the named reserved proposal remains unresolved. Before ref deletion, force/history publication, unique-evidence deletion, Freeze/production or another reserved action, consume a separate coordinator-published exact task/input/base/pending-decision/action/target/current-identity/proposed-identity APPROVE receipt and explicit user authority evidence through the existing `job_controller.py` guard. Missing, DENY, stale or mismatched receipts fail closed. Preserve the pending proposal across Continue; retain exact atomic current-identity guards at the operation itself. The sole control plane owns receipt ingress; the executor cannot author or self-certify that approval. `CENTRAL/DISPATCH_CONTRACT.md` owns its construction/consumption procedure. Historical execution facts and failed approval claims remain immutable evidence, corrected by a new incident result rather than rewritten away.
- Open-ended work is executed as bounded dependency or source-family units. Focused checks/replays are normal during those units; full-system replay is reserved for phase/terminal gates or a dependency change that requires it. Parallel agents are optional only for independent non-overlapping scopes.
- Codex acquisition stays inside `RUN_TWO_ROOT`: unaccepted acquisition may use managed `TEMPORARY/`, while accepted durable raw may be written directly to `DATA/raw` with provenance. Windows Downloads is not a Codex staging lane.
- Git history and backups are provenance, not current dispatch authority.
- ChatGPT/PGT dispatches and orchestrates; Codex/local executor performs repository implementation work.
- does not own project mission, model truth, data truth, or current strategy results
- must not mutate Run One evidence
- must preserve Job 0-5 gates and 2026 holdout discipline

Runtime copies under `tools/.runtime/codex/` are generated local artifacts and must not be Git-tracked; supervisor capability must be verified from the installed runtime, not inferred from this path.

### Execution, Handoff And Recovery Guards

- New READY preparation binds the literal actual `execution_checkout`, `target_repo`, exact main base and original executor UUID. Immediately before publication, run `tools/validate_dispatch_content.ps1 -CheckExecutionReadiness -ExecutionRepoPath <actual checkout>` with the existing input/authority/required-skill checks. This read-only entry does not acquire RUNNING. `tools/execution_readiness.py` observes the same target before launch; a clean staging checkout cannot substitute for it. The control-plane publisher must use this preparation guard; an independent remote CI cannot observe the local desktop's cleanliness.
- Normal preflight checks native Git exit codes, the full validated READY transaction, non-force publication, exact RUNNING parent/task/input/base/executor ownership and fresh remote main. CLI exit or EXECUTE text alone is insufficient evidence. A failed owned publication worktree/commit remains reachable through its runtime failure pointer; never overwrite moved refs or steal a lock.
- A preflight failure after RUNNING publication remains STOP. Before yielding, fresh exact task/input/base/original-thread/checkout and the expected published transaction must be confirmed before the existing activity helper may persist same-lock INTERRUPTED through checked native Git and non-force publication. The helper pins the caller's expected ref/thread/base, checks the literal new commit's direct parent, and uses a task-local per-command native pre-push guard to require the exact advertised old OID/ref while preserving the configured original hook's arguments/input and rejection. Receive-pack checks that old OID atomically; ordinary non-force publication and fresh durable verification remain required. No persistent hook/configuration replacement, force or verification bypass is permitted. Preserve the failed publication worktree/commit and exact reason/checkpoint. A prepublication failure leaves READY; changed, foreign, unreadable or unconfirmed ownership/transition records HOLD without claiming interruption persistence; changes observed before publication remain untouched.
- Before staging terminal evidence, main push and ACK, finalizer/terminal validation observe actual checkout readiness. Only explicitly task-bound staged paths in the terminal manifest (exact current input blob), the named result and finalizer-owned cadence state are eligible. Unstaged, unknown, unrelated or orphan generated backups stop handoff and remain intact. Existing managed TEMPORARY/runtime semantics remain in force; classification does not authorize ignore, auto-stage or deletion.
- Cleanup permission comes only from the current approved task and exact file-level retention rows. Validate literal paths, hashes, live references, provenance, unique evidence and rollback before an approved move/delete. Validation alone grants no movement authority. Unknown rows are preserved while independent safe rows continue; no generic relocation framework is a research prerequisite.
- Host/queue observations are diagnostic for a proposed automated transport/recovery action. They cannot certify released writer ownership or grant execution permission. Unsupported idle/released observations prohibit that unverified activation; they do not block an already authorized original-thread executor or research eligibility. Caller JSON, empty queues/locks and delivery receipts are not ownership certificates. Existing exact-lock CONTINUE and native commands remain the manual recovery path.

### Bounded Governance And Finding Severity

Governance may diagnose, repair, retry, resume and wait for CI inside the same explicitly approved task. Dot/supervisor must not automatically publish a follow-on governance READY. Audit -> repair -> acceptance -> repair recursion is prohibited. A new governance task requires a new explicit user command. Same-Job research/implementation autonomy remains governed by its canonical envelope. Scope outside the approved task is a `PROPOSED_SCOPE_EXPANSION` proposal and a user gate, not a new lifecycle state.

`EXECUTION_BLOCKER` requires deterministic wrong authority/writer, false EXECUTE/COMPLETE, lock corruption, canonical/data corruption or comparable execution-safety failure. `HARDENING`, `CAPABILITY_GAP`, `EVIDENCE_ONLY` and `BACKLOG` do not block research by default. A theoretical concern, unavailable host observability or more desired evidence is not itself an execution blocker. Classify and cite the actual failure before imposing HOLD; unresolved critical blockers stay fail-closed. Routine approved deterministic repairs remain in the same task; noncritical findings do not spawn tasks.

### Evidence Budget And Retention

Default durable output is one human result, one machine manifest, necessary code/tests/policy/contract, a minimal required rollback manifest and unique non-rebuildable evidence. Existing lifecycle-required typed checkpoint/source records are permitted; do not duplicate their facts into derived packages. Disposable Git repositories, fixture stdout, repeated red/green logs, CI excerpts and reviewer scratch belong in temporary/CI/external storage unless uniquely necessary. Keep only a compact command/verdict/hash pointer when sufficient.

Whole-repo cleanup uses exact file rows KEEP / COMPACT / DELETE / NEEDS_REVIEW, never age or DATA location alone. Record owner, live references, uniqueness, rebuildability, current model/Job reproducibility, PIT/source/lineage/registry dependency, supersession and rollback. NEEDS_REVIEW remains intact. Delete a directory only after every contained file is individually DELETE. Preserve current source/model/replay authority, major rollback checkpoints and unique evidence. Redundant backup bytes may be deduplicated only against retained exact bytes and a pinned Git rollback; no large duplicate backup is required merely to remove a duplicate. Preserve non-Git local bytes externally with readback/restore before destructive cleanup. A clean starting tree requires no gratuitous snapshot. Download remains transport-only and completed TEMPORARY artifacts need an explicit disposition/expiry.

### Single Canonical Artifact Rule

One logical artifact has exactly one canonical physical repository copy. Every
other consumer references that owner; copy-as-dependency is prohibited. Relative
symlinks are references when Git records mode 120000, they resolve inside the
repository, and consumers read the owner's verified bytes. Recovery and CI must
materialize these references rather than treating their target text as payload.
An immutable historical snapshot or a separately timed source observation has
its own identity; identical bytes alone do not prove identical artifacts.
References are read-only consumers. A writer forming a distinct new artifact
must replace its reference before writing, preserving the prior canonical bytes;
it must not write through a reference and silently mutate other consumers.
The one task-owned rollback copy/index and the verified external crash snapshot
serve rollback only and do not create another current artifact owner. Historical
citations retain their event meaning; they do not make old backups live authority.

## Agent Reuse And Parallel Dispatch

This section is the sole detailed owner of Reuse-First Agent Policy. The coordinator owns decomposition, shared definitions, integration, conflict detection, and the reuse-versus-new-agent decision; workers do not broaden scope or spawn cascades without a task need.

- When the runtime can resume an existing child agent or thread, and new work remains in the same task lineage and problem domain, resume that handle before spawning a replacement. Continuation instructions are delta-only: goal, method, new constraints/delta, and exact artifact/state pointers. Do not resend broad task history unless the prior context is demonstrably insufficient.
- When resumption is unavailable, failed, untrustworthy, or intentionally reset, create a replacement from the smallest task-local compact baton or state manifest that permits recovery. Do not require a persistent global agent registry, watcher, daemon, or background service; manage any compact baton under the existing temporary-artifact rules and supersede or remove it when no longer needed.
- Create a new agent only for a genuinely independent problem domain, independent review/validation, an intentional context reset, or a failed/unavailable prior agent. A stage, fold, candidate, or small substep change alone does not justify a new agent in the same domain. Related or shared-state work remains with one owner or runs sequentially.
- If two or more new independent agents can work without shared-state or sequential dependency, dispatch them as one parallel wave. Agent count is not the target metric: optimize repeated-context ratio through useful reuse, focused scopes, and the minimum self-contained context for each new domain.
- Reuse-first reduces repeated initialization and context transfer, but never relaxes PIT, safety, verification, or genuinely independent-review requirements. Parallel dispatch remains appropriate only for independent non-overlapping scopes.

## Run One Boundaries

Run One repository:

`https://github.com/WCDAI-0319/001_stock-strategy`

Run One is evidence, research history, failure memory, regression reference, source/PIT/data-gap record, and source of validated contracts/reusable code/tests/skills where independently verified.

Run One is not writable workspace, automatic Run Two architecture authority, or automatic formal-performance truth.

Formal local roots:

- `RUN_ONE_EVIDENCE_ROOT = 飆股`
- `RUN_ONE_EVIDENCE_ROOT` access: READ ONLY
- `RUN_TWO_ROOT = TW_Stock`
- `RUN_TWO_ROOT` access: WRITE ALLOWED

Do not mutate Run One.

## Data Download Ingress

`gpt-dispatch/DATA/Download/` is the sole temporary GPT -> Codex attachment inbox. Files are consumed from remote Git objects/runtime copies without a main-side transient lane.

Every Job must run this ingress preflight before substantive work:

1. Scan the declared remote ingress through Git objects/runtime copies.
2. Determine each file's canonical destination from the active Job and repository contracts.
3. Validate the file sufficiently for ingestion, then route it through `TEMPORARY/` only if it has execution-time recovery value; otherwise materialize it into the correct canonical location or delete it after required provenance/hash/source metadata is preserved.
4. Repair every active reference so no code, spec, manifest, audit, or output depends on a `DATA/Download/...` path.
5. Delete the consumed ingress copy on `gpt-dispatch` through terminal ACK.
6. Verify main has no `DATA/Download/` files and the dispatch inbox copy is removed at terminal ACK.

This ordering is a hard gate: do not perform the main Job first and clean Download afterward. It prevents ghost references to transient ingress paths.

Before any checkpoint/push, verify main has no `DATA/Download/` files. A terminal ACK removes the dispatch ingress.

Do not use the inbox as canonical storage and do not archive new consumed transport into `HISTORY/ingress/`. The normal lifecycle is `Download → TEMPORARY if needed → canonical location or delete`; terminal ACK removes consumed inbox content.

## Research Autonomy

Durable research knowledge is owned by `CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json`. Keep only conclusions that constrain future research, with scope, KNOWN/SUPPORTED/FALSIFIED/OPEN status, exact evidence/hashes, remaining uncertainty, rejected repairs and allowed reopen conditions. New research must inherit applicable conclusions before experimenting. A conclusion change or revival of a rejected path requires a named allowed condition and new contrary or compatibility-reconciliation evidence; preserve the prior measured result. Unknown transferability is not permission to relabel an established scoped finding as unknown. `tools/research_conclusion_regression_audit.py` checks the current registry against the previous revision and typed terminal inheritance/path claims. Research contracts point to `terminal_manifest`; the selected Research Skill owns this audit and its completion receipt. Generic lifecycle/CI enforce that receipt. Human reports must agree with the typed claims; independent semantic review checks prose, which a deterministic schema checker cannot interpret universally.

Strategy-content research is autonomous within constraints. Agents may propose hypotheses, formulas, module challengers, interaction tests, and repair strategies.

Agents may not bypass PIT/source constraints, anti-overfit rules, validation gates, user approval, traceability, path/write boundaries, or 2026 holdout.

## Coordinator Authority

Coordinator may review outputs, check gates, detect conflicts, recommend GO/STOP, recommend candidates, and prepare next-job packages.

Coordinator may not substitute for user approval, self-authorize job transitions, treat recommendations as consent, or choose final on the user's behalf.

## Champion / Challenger Standard

Validated/reproducible strong priors are mandatory incumbents/champions and must be included in comparison. They are not automatically frozen authority.

Challenge only with concrete failure, PIT/source defect, materially different credible hypothesis, or meaningful chance to improve return, robustness, density, or execution.

Replacement requires `CLEAR_ROBUST_WIN`: relevant Stage C validation passes; improvement is not one exceptional year or a few trades; primary KPI improves broadly across years/regimes or shows comparable structural advantage; no material worsening of downside, execution, concentration, parameter stability, PIT, or source; trade-offs are explicit.

## Interaction Analysis

When modules interact, use attribution, ablation, staged factorial, sequential conditional optimization, and frozen-module comparisons.

Important interactions include Select x Entry, Select x G, Entry x G, Profit x Exit, Exit x G, Crash x Recovery, Crash x G, Market Safety x Allocation, Crash x Sizing, Allocation x capital utilization, and Profit x holding period.

## Execution And Liquidity

No fixed stock-selection liquidity threshold exists by default.

Use execution-feasibility constraints such as ADV/turnover fraction, slippage, price limits, suspension, and fill feasibility.

Daily action count has no fixed hard cap. Compare action burden, turnover and costs while preserving economic quality; SPEC owns the <=15 simultaneous active-holdings ceiling from Job4 onward. Historical Action10 evidence keeps its original assumptions but is not a prospective hard rule.

Daily Action Plan should include ticker, action, buy/sell/hold/cancel, trigger, limit/execution constraint, size, priority, validity, cancel condition, reason, market state, crash/risk state, and model version.

## Git Discipline

- Confirm repository identity before connecting or pushing to a remote.
- Do not push merely because remote connectivity succeeds.
- Do not mix unrelated work into a checkpoint.

## Backup

Backup owns only exact rollback pins/manifests, necessary unreconstructible bytes, restore verification and rollback notes. Ordinary tracked edits use the reachable exact Git base/blob, with no physical backup generation. Select Backup for history-unreachability, unique non-Git/local state, external state, unreconstructible raw representation or a destructive unique-evidence guard requiring retained rollback. The procedure chooses a verified Git pin/manifest and compact reconstruction metadata before physical copies; copy only bytes Git plus that exact metadata cannot reproduce. Declaration/selection grants no reserved action approval.

Genesis Backup is required after bootstrap audits and GitHub verification.

## Audits

<!-- MODEL_LIFECYCLE_COMPLETENESS: V1 -->

Model lifecycle completeness remains fail-closed for Candidate/baseline/definition events, model representation migration and Candidate/Freeze validation under the Skill-trigger table. `SKILLS/validation/SKILL.md` solely owns reverse completeness, source/formation coverage, transaction/predecessor/reference checks and major/full validation. Historical snapshots/evidence remain immutable; no Candidate, Freeze or baseline permission changes. An unrelated governance or read-only terminal does not invoke validation. Generic lifecycle enforces selected-Skill receipts, including changed-owner omissions, rather than duplicating the procedure.

`SKILLS/rule_audit/SKILL.md` solely owns scoped governance/authority/folder responsibility classification and duplicate WHEN/HOW detection. Workspace hygiene owns observations, backup owns raw rollback coverage, and cleanup owns authorized disposition. Bootstrap's historical audit requirements remain provenance and are not daily recovery triggers.

Unresolved governance conflicts must be visible in `CENTRAL/CURRENT_STATUS.md` or the relevant audit record.

## Autonomous Same-Job Continuation (GOVAUTO2)

Task COMPLETE is not Job COMPLETE. SPEC owns global objective/benchmark/2026/holdings/G-defense rules; ROADMAP owns active Job objective/search/completion; MAINLINE_AUTHORIZATION owns cross-Job/user history; the thin active contract owns instance pointers/runtime only. The task delta cannot override canonical hard constraints.

While alive/ACTIVE, Codex continuously diagnoses, repairs, compares, creates/rejects research Candidates and tests lawful in-envelope paths. Candidate failure, ordinary bugs/test failures, several unsuccessful iterations, task completion, or inconvenient context/session length do not justify Job closure. Stop only for JOB_OBJECTIVE_SATISFIED, evidence-backed EXHAUSTED_IN_ENVELOPE, RESERVED_USER_DECISION, recoverable EXTERNAL_WAIT_OR_DEPENDENCY, or exact UNREPAIRABLE_GOVERNANCE_OR_SOURCE_CONFLICT.

Dot is the primary continuity supervisor/orchestration layer; Codex remains the canonical repo executor and single writer; GitHub/main remains canonical durable truth. Dot session state is not authority. It may initiate the same READY -> do job entry, monitor RUNNING without taking its lock, resume verified INTERRUPTED same-task work, wait/recheck external results/CI, recover runtime loss, and publish/trigger a lawful next same-Job research/implementation thin READY after valid terminal completion. A governance terminal never authorizes another governance READY; a new explicit user command is required. It cannot mutate main directly or invent authority. Manual and Dot entry resolve identical permission from identical canonical state. The permission role is vendor-independent `SUPERVISOR`; the current actor is `DOT`. Dot may use a connected local computer only when environment support and existing deterministic authorization permit it; this naming migration grants no new security or source-access permissions. Runtime availability and recoverability must be verified; a lost desktop connection alone does not prove an executor has stopped.

`tools/job_controller.py` owns the one pure deterministic continuation resolver. It returns START_READY, MONITOR_RUNNING, RESUME_INTERRUPTED, WAIT_EXTERNAL_OR_CI, PUBLISH_NEXT_SAME_JOB_READY, USER_GATE, JOB_COMPLETE, BLOCKED_EXHAUSTED or REJECT_CONFLICT, with reason/evidence/fingerprint/notification requirements. The host adapter must supply fresh authoritative task/input/base identity; a label or cached session is not proof. Existing READY/RUNNING CAS and exact terminal-SHA/ACK gates remain mandatory. No daemon, watcher, background service or second controller is added to this repository.

At every material research/implementation task terminal with an active Job and plausible next action, collect bounded candidates from terminal evidence, CURRENT_STATUS, ROADMAP and the Research Knowledge Registry. Deterministically exclude out-of-Job, reserved, closed, duplicate, missing-prerequisite and hard-constraint-violating paths first. Mandatory NEXT_TASK_REVIEW then invokes Jev on the lawful set for should-do/priority/value/bottleneck/information gain/effort/dependencies/uncertainty/runtime advisory. Codex verifies technical/source/data/runtime/acceptance/recovery feasibility before READY publication.

Next-task order is deterministic lawful set -> Jev should-do/priority review -> Codex feasibility -> Dot continuity/publish. Typed dispositions are DO_NOW, DEFER, NO_ACTIONABLE_VALUE and CLOSED_BY_EVIDENCE. Closure requires independently verified deterministic corroboration; Jev alone never permanently closes a material path. Unavailable/malformed Jev is explicitly recorded and deterministic fallback may continue, but cannot prove exhaustion or closure. Deterministic guards always outrank advisory output. Jev cannot alter KPI, scope, PIT/source truth, cross-Job/2026/Final/Freeze/production or user gates.

A next READY contains only task id, same Job and canonical authority pointers, bounded goal/scope, measurable acceptance, skill/runtime, exact base/hash/fingerprint and recovery note. No re-inline of KPI, full Job rules or history. Final/Freeze/production, cross-Job and Job6 opening, Primary KPI changes, new paid access/credentials, unique evidence deletion, material unresolved strategy/G-defense trade-offs, exhausted Job4 below 30% or Job5 below 50%, and exhausted annual/jackpot Finalization deficits remain user-owned.

GOVAUTO1 (`GOV-AUTONOMOUS-JOB-EXECUTION-CONTRACT-20260930`) is superseded and cannot execute. This migration does not authorize strategy replay inside GOVAUTO2, accept annual deficits as Final, lower stage floors, open 2026, or promote any model.
