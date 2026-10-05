status: COMPLETE
task_id: GOV-PRE-JOB45-GOVERNANCE-SIMPLIFICATION-20261005
task_class: governance_repair
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 7e77f80d94b1b757a1452b9a873c2cee0ac0bd8f
dispatch_parent_commit: 88bedd87cc5dab9dc1c521bd9137f9eba5293441
mainline_job: JOB4
reopen_from_job: JOB4
reopen_job: JOB4
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOVPREJ45FIX1
ingress: DATA/Download/GOV-PRE-JOB45-GOVERNANCE-SIMPLIFICATION-20261005.md
intent_schema: EXECUTION_INTENT_V1
recommended_level: LEVEL_4
recommended_runtime_display: GPT-6.1 Sol / XHigh
recommended_profile: SOL_XHIGH
recommended_profile_reason: cross-cutting governance seam simplification; LEVEL_4 is the task ceiling/default and child work must down-route when lawful
execution_profile: SOL_XHIGH
runtime_model: gpt-6.1-sol
runtime_reasoning_effort: xhigh
executor_thread_id: 01a106b4-ac34-7aa0-92ac-d4b9d4388910
execution_checkout: C:/Users/User/Desktop/OPEN_AI/TW_Stock

# Pre-Job4.5 governance repair thin intent

The exact user requirements are captured in the task-bound ingress. Execution
Planner owns decomposition, exact mutation scope, child Skills, reuse, validation
ordering and per-unit runtime. This is one governance task, not a new framework.

```execution-intent
{
  "goal": "Simplify and repair the existing TW_Stock governance/execution seams so the next research phase can run without the Job4 round's terminal, Planner/grant, Jev and AI-routing overdo, then perform bounded logical cleanup and stop at the explicit Job4 -> Job4.5 user decision gate.",
  "priorities": [
    "Repair existing Execution Planner/router/lifecycle/finalizer seams instead of adding a parallel governance system.",
    "Preserve every scientific correctness guard while removing administrative transport friction and repeated user-Go repairs.",
    "Make current-state ownership and terminal closure one-shot, concise and machine-verifiable.",
    "Make Jev advisory and make per-unit AI routing observable and actually usable below the whole-task ceiling.",
    "Use one canonical artifact per logical object and perform only safe logical cleanup at this natural Job4 terminal node.",
    "Finish governance validation before any Job4.5 research or transition action."
  ],
  "hard_boundaries": [
    "Do not start Job4.5 research, Candidate search, replay or strategy optimization.",
    "Do not transition Job4 -> Job4.5; that decision is reserved for a fresh explicit user command after this task is validated.",
    "Do not alter scientific research conclusions, KPIs, 2017-2025 measured results, causal Exit timing, G semantics, wallet/accounting semantics, <=15 holdings, PIT truth labels or 2026 sealing.",
    "Do not Freeze, promote to production, open Job5/Job6 or access 2026 outcomes.",
    "Do not add a second Planner, checker, controller, maintenance Skill, governance stack or duplicate canonical document.",
    "Do not reset retry budgets or bypass exact task/input/base/writer identity.",
    "Do not rewrite Git history, delete refs, delete unique evidence or perform destructive physical pack slimming in this task.",
    "Jev is advisory only and cannot create legality, waive deterministic gates or grant a reserved action.",
    "Logical cleanup must preserve final results, lineage, restore/rebuild classification and unique evidence.",
    "Single-writer and exact-SHA CI plus matching ACK remain terminal requirements."
  ],
  "acceptance": [
    "G0: terminal ACK/current-state synchronization is deterministic and regression-tested; stale active_task/current-status pre-ACK state cannot survive successful terminal closure.",
    "G1: ordinary research Candidate lifecycle is lightweight while promoted/material architecture survivors retain full lifecycle integrity.",
    "G2: Planner can append newly discovered lawful child work within the original intent envelope without a fresh user grant, while exact scope/retry/reserved gates remain fail-closed.",
    "G3: bounded same-lock deterministic repair can self-repair/verify/continue without repeated user Go when all preauthorization conditions hold, and negative cases still stop.",
    "G4: user grant, immutable authority base, canonical current plan and historical plan evidence are cleanly separated and successor proof preserves the consumption chain.",
    "G5: definition/evidence/disposition/current-composition ownership roles are explicit and audited with hash/lineage/transaction consistency.",
    "G6-G8: Unit/Milestone/Terminal validation layers, transitive terminal dependency closure and sealed-receipt terminal consumption prevent both early terminal-cost overdo and late sparse/dependency rediscovery.",
    "G9: Jev is optional advisory with deterministic skip and authorized independent-review fallback; unavailability is nonblocking and not repeatedly logged as pseudo-work.",
    "G10: per-unit recommended and actual model/effort are recorded, lower levels are used where lawful, escalation is justified, runtime/tokens are recorded when available, and a unjustified 100%-XHigh run fails routing validation.",
    "G11: CURRENT_STATUS contains only current truth, blocker/boundary/next gate and exact cold pointers; historical checkpoint narrative is not duplicated there.",
    "G12-G14: logical cleanup/retention classification is applied under Single Canonical Artifact Rule; only safe authorized cleanup executes; physical Git history/pack slimming is measurement-only and remains a separate conditional decision.",
    "OPEN_PROBLEMS is reconciled to DO_NOW / CONDITIONAL / DEFER dispositions without turning deferred backlog into current execution authority.",
    "Existing governance/responsibility/model/research regression suites pass with added focused positive/negative coverage for every repaired seam.",
    "Final exact-main-SHA governance CI passes and the matching COMPLETE ACK retires task transport.",
    "Terminal state returns to an explicit user gate for Job4 -> Job4.5; no Job4.5 research has started."
  ],
  "reserved_decisions": [
    "JOB4_TO_JOB4_5_TRANSITION",
    "JOB4_5_RESEARCH_START",
    "FREEZE",
    "PRODUCTION",
    "JOB5",
    "JOB6",
    "2026_OUTCOMES",
    "PRIMARY_KPI_CHANGE",
    "SCIENTIFIC_SEMANTIC_CHANGE",
    "HARD_GUARD_RELAXATION",
    "HISTORY_REWRITE",
    "REF_DELETE",
    "UNIQUE_EVIDENCE_DELETE",
    "DESTRUCTIVE_PHYSICAL_SLIMMING"
  ],
  "authority_envelope": {
    "paths": [
      "README.md",
      "CENTRAL/**",
      "SKILLS/**",
      "tools/**",
      "tests/**",
      ".github/**",
      "TEMPORARY/**",
      "DATA/derived/**",
      "HISTORY/backup/**",
      "RESULTS/**"
    ],
    "actions": [
      "GOVERNANCE_SEMANTICS",
      "MODEL_VALIDATE"
    ]
  },
  "dynamic_branches": {
    "GOVERNANCE_CORE": {
      "paths": [
        "README.md",
        "CENTRAL/**",
        "SKILLS/**",
        "tools/**",
        "tests/**",
        ".github/**",
        "RESULTS/**"
      ],
      "actions": [
        "GOVERNANCE_SEMANTICS",
        "MODEL_VALIDATE"
      ],
      "task_type": "governance_repair"
    },
    "LOGICAL_CLEANUP": {
      "paths": [
        "TEMPORARY/**",
        "DATA/derived/**",
        "HISTORY/backup/**",
        "RESULTS/**"
      ],
      "actions": [
        "GOVERNANCE_SEMANTICS"
      ],
      "task_type": "repository_cleanup"
    },
    "GOVERNANCE_VALIDATION": {
      "paths": [
        "CENTRAL/**",
        "SKILLS/**",
        "tools/**",
        "tests/**",
        ".github/**",
        "RESULTS/**"
      ],
      "actions": [
        "GOVERNANCE_SEMANTICS",
        "MODEL_VALIDATE"
      ],
      "task_type": "validation"
    }
  }
}
```
