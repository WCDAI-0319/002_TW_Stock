status: READY
task_id: GOV-JOB45-OVERDO-AI-JEV-REPAIR-20261006
task_class: governance_repair
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: acf95f628105491049de9301425bba39d0de97c7
dispatch_parent_commit: 99d66d6d82af5051c7634f2cd078ea055a221e80
mainline_job: JOB4_5
reopen_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOVJOB45OVERDO1
ingress: DATA/Download/GOV-JOB45-OVERDO-AI-JEV-REPAIR-20261006.md
intent_schema: EXECUTION_INTENT_V1
recommended_level: LEVEL_4
recommended_runtime_display: GPT-6.1 Sol / XHigh
recommended_profile: SOL_XHIGH
recommended_profile_reason: cross-cutting governance repair; LEVEL_4 parent ceiling while compiled child units must down-route by actual capability
execution_profile: SOL_XHIGH
runtime_model: gpt-6.1-sol
runtime_reasoning_effort: xhigh
executor_thread_id: 01a106b4-ac34-7aa0-92ac-d4b9d4388910
execution_checkout: C:/Users/User/Desktop/OPEN_AI/TW_Stock
read_paths: CENTRAL/CURRENT_STATUS.md, CENTRAL/OPEN_PROBLEMS.md, CENTRAL/WORKSPACE_POLICY.md, CENTRAL/DISPATCH_CONTRACT.md, CENTRAL/SKILL_ROUTING_POLICY.json, CENTRAL/AI_RUNTIME_LEVELS.json, tools/execution_planner.py, tools/work_unit_router.py, tools/jev_checkpoints.py, RESULTS/JOB4-JOB45-CLOSURE-EXECUTION-EFFICIENCY-20261005.json

# Job4.5 governance overdo / AI routing / Jev repair

```execution-intent
{
  "goal": "Repair the existing Job4.5 execution governance in one bounded pass so Planner decomposition, per-unit runtime routing, Jev advisory use, and terminal/recovery behavior are materially simpler and interact correctly; complete governance validation without running Job4.5 research.",
  "priorities": [
    "Reduce over-decomposition by batching same-phase source/replay/registration/coverage work and placing independent review at material milestone boundaries instead of after micro-steps.",
    "Keep lightweight research Candidates lightweight until a serious-survivor or material-architecture threshold actually requires full model lifecycle work.",
    "Use a bounded dynamic-branch/review budget: a new branch/review must have evidence that it can change the current decision; otherwise absorb it into the current milestone or backlog it.",
    "Route by actual work-unit capability: mechanical LEVEL_1, fixed replay/deterministic metrics LEVEL_2, bounded semantic research/implementation LEVEL_3, and reserve LEVEL_4 for real PIT semantics, hard causal, architecture, cross-module or terminal integration risk.",
    "Activate Jev safely when an existing credential is available to the execution process; never commit or log secrets. Preserve deterministic fallback when Jev is unavailable.",
    "Validate Planner x runtime routing x Jev x terminal/recovery interactions together in one Job4.5-like end-to-end regression, not only as isolated unit fixes.",
    "Use the existing Planner/router/Jev/checker seams; simplify them rather than creating a second framework or controller."
  ],
  "hard_boundaries": [
    "Do not execute new Job4.5 strategy research, replay the four unfinished held-robustness units, select R6/R7 centers, or mutate scientific/model result bytes in this governance task.",
    "Do not change Job4/Job4.5 objectives, primary KPI, hard guards, PIT/source semantics, 2026 seal, or current accepted research conclusions.",
    "Do not open Job5, Job6, Freeze, production, or 2026 outcomes.",
    "Do not add a parallel Planner/controller/checker framework, second durable truth, or second writer.",
    "Do not commit credentials, API keys, secret values, or credential-bearing logs. New paid access or credential acquisition remains user-reserved.",
    "Do not rewrite history, delete refs, or delete unique evidence.",
    "Do not weaken fail-closed authority, exact-base/hash checks, single-writer semantics, invalidation, terminal CI, or ACK requirements."
  ],
  "acceptance": [
    "A Job4.5-like Planner fixture shows materially fewer units, review units and execution waves than the observed 42 units / 18 reviews / 37 waves pattern for equivalent phased work, while preserving required terminal verification and dependency invalidation.",
    "Same-phase build/replay/registration/coverage no longer expands mechanically into build-review-replay-coverage-review unless distinct material risk is demonstrated.",
    "Representative routing regressions prove justified LEVEL_1, LEVEL_2, LEVEL_3 and LEVEL_4 use; fixed replay/deterministic coverage can route lower, ordinary bounded research/implementation routes LEVEL_3, and unjustified LEVEL_4 escalation fails audit.",
    "Jev is actually invoked for a smoke test and at least one real MULTI_PATH_NEXT_ACTION or CANDIDATE_TRIAGE checkpoint when an existing credential can be injected safely into the execution process; the record has jev_invoked=true, typed ranked choices and deterministic guard verification.",
    "If no safe existing Jev credential is available, no false success is claimed: deterministic fallback remains valid and the terminal report names one exact environment setup requirement. New credential purchase/access is not authorized.",
    "The interaction regression proves batching does not weaken invalidation, lower runtime routing cannot bypass semantic-risk escalation, Jev advice cannot grant authority, and terminal/recovery handling remains strict for current/live sources while correctly handling sealed historical provenance and unfinished future effects.",
    "Paused Job4.5 Plan V62, its 38/42 DONE science state, V5 baseline and retained unaccepted paused outputs are unchanged.",
    "Governance task finishes with focused tests, rule/governance audit with no material unresolved governance defect in scope, exact pushed-SHA governance CI PASS, terminal COMPLETE evidence and matching COMPLETE ACK.",
    "Terminal next gate explicitly permits coordinator dispatch of the already-authorized Job4.5 V62 resume without another user continuation command, while preserving the Job4.5 -> Job5 user gate."
  ],
  "reserved_decisions": [
    "JOB5",
    "JOB6",
    "FREEZE",
    "PRODUCTION",
    "2026_OUTCOMES",
    "PRIMARY_KPI_CHANGE",
    "HARD_GUARD_RELAXATION",
    "SCIENTIFIC_SEMANTIC_CHANGE",
    "NEW_PAID_ACCESS_OR_CREDENTIAL",
    "HISTORY_REWRITE",
    "REF_DELETE",
    "UNIQUE_EVIDENCE_DELETE",
    "NONAUTOMATIC_RUNTIME_ACTIVATION"
  ],
  "authority_envelope": {
    "paths": [
      "CENTRAL/WORKSPACE_POLICY.md",
      "CENTRAL/DISPATCH_CONTRACT.md",
      "CENTRAL/SKILL_ROUTING_POLICY.json",
      "CENTRAL/AI_RUNTIME_LEVELS.json",
      "CENTRAL/CURRENT_STATUS.md",
      "CENTRAL/ACTIVE_JOB_CONTRACT.json",
      "CENTRAL/MAINLINE_AUTHORIZATION.json",
      "CENTRAL/ARCHITECTURE_REVIEW_STATE.json",
      "SKILLS/execution-planner/**",
      "tools/execution_planner.py",
      "tools/work_unit_router.py",
      "tools/runtime_levels.py",
      "tools/jev_checkpoints.py",
      "tools/skill_router.py",
      "tools/workflow_policy_projection.py",
      "tools/execution_readiness.py",
      "tools/job_controller.py",
      "tests/**",
      ".github/workflows/governance.yml",
      "RESULTS/GOV-JOB45-OVERDO-AI-JEV-REPAIR-20261006*"
    ],
    "actions": [
      "GOVERNANCE_SEMANTICS"
    ]
  },
  "dynamic_branches": {}
}
```
