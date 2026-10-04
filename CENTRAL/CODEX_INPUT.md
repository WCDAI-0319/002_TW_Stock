status: COMPLETE
task_id: JOB4-CAPITAL-ROTATION-REOPEN-20261002
task_class: research
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 5f928e92b8bdf74823483021f78c292de51d9d92
dispatch_parent_commit: 8d3f127184d8fafb9ed2fb7db5aec17cb75f580d
mainline_job: JOB4
reopen_from_job: JOB4_5
reopen_job: JOB4
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB4CAPROT1
ingress: DATA/Download/JOB4-CAPITAL-ROTATION-REOPEN-20261002.md
intent_schema: EXECUTION_INTENT_V1
recommended_level: LEVEL_4
recommended_runtime_display: GPT-6.1 Sol / XHigh
recommended_profile: SOL_XHIGH
recommended_profile_reason: whole-Job cross-module Capital Rotation research envelope; Planner may route individual work units lower when lawful
execution_profile: SOL_XHIGH
runtime_model: gpt-6.1-sol
runtime_reasoning_effort: xhigh
executor_thread_id: 01a0f953-5512-7d02-afad-80fd2b960e33
execution_checkout: C:/Users/User/Desktop/OPEN_AI/TW_Stock

# Job4 Capital Rotation thin intent

Detailed research authority is supplied in the exact task ingress plan. Mechanical
work-unit decomposition, exact mutation scope, Skills, rollback, per-unit runtime,
validation timing and terminal reuse are derived by the accepted Execution Planner.

```execution-intent
{
  "goal": "Reopen Job4 and execute the attached W0-W14 Capital Rotation research spine as one ROADMAP_JOB outer lock, while recording the approved deferred Open Problems backlog without spawning a separate governance task.",
  "priorities": [
    "Reuse existing V4/Job4.5 evidence first; do not replay unchanged semantics.",
    "Improve 2024 and 2025 strong-market capture before returning to 2019 unless dependency evidence requires otherwise.",
    "Optimize SAME_CHAIN_CAGR and FINAL_RETURN / TERMINAL_WEALTH as co-primary on the same formal evaluation chain.",
    "Preserve serious Candidates, comparators and causal controls rather than forcing one early winner.",
    "Keep internal W0-W14 checkpoints inside one outer task; only genuine reserved decisions, exhausted lawful paths or external/CI waits may stop it.",
    "Write the supplied Open Problems backlog payload early, then do not let deferred maintenance interrupt Job4 research."
  ],
  "hard_boundaries": [
    "Research outcomes are limited to 2017-2025; 2026 remains sealed.",
    "Long-only, no leverage, simultaneous active holdings <=15, and no minimum holding count.",
    "No fixed daily action hard cap; historical Action10 is comparator evidence only.",
    "G/RED and tradability constraints remain binding.",
    "No Freeze, production, Job5, Job6, primary KPI change, hard-guard relaxation, history rewrite/ref deletion, unique-evidence deletion or new paid credential without an explicit user decision.",
    "No Repository/GitHub/Data cleanup or slimming execution inside this Job4 research task; only record the deferred opportunity policy in OPEN_PROBLEMS.",
    "Do not fake identity/lot equivalence or unavailable source/PIT truth."
  ],
  "acceptance": [
    "Consume DATA/Download/JOB4-CAPITAL-ROTATION-REOPEN-20261002/TW_Stock_Job4_Capital_Rotation_Research_Plan_20261002.txt as the detailed W0-W14 research source and complete or explicitly evidence-close W0-W14.",
    "Capital Auction is functional and explainable; K is an output, concentration is score-distribution driven, Main idle capital and Main-empty Activation are separate, Add/Reduce are endogenous target deltas, and Replacement is distinct from Exit.",
    "Replay every serious integrated survivor on the formal 2017-2025 same-wallet same-chain chain at 5/10/25 bps with the plan's matched 0050 and robustness diagnostics.",
    "Report SAME_CHAIN_CAGR and FINAL_RETURN / TERMINAL_WEALTH with holdings <=15 and 2026 sealed.",
    "Jev / independent review finds no remaining high-value material lawful Job4 path.",
    "Normal Job4 completion requires CAGR >=30%; exhaustive below-floor evidence escalates USER_DECISION_REQUIRED.",
    "CENTRAL/OPEN_PROBLEMS.md contains the supplied deferred backlog and natural-node opportunity-review content without creating a separate governance task."
  ],
  "reserved_decisions": [
    "FREEZE",
    "PRODUCTION",
    "JOB5",
    "JOB6",
    "2026_OUTCOMES",
    "HARD_GUARD_RELAXATION",
    "PRIMARY_KPI_CHANGE",
    "HISTORY_REWRITE",
    "UNIQUE_EVIDENCE_DELETE",
    "JOB4_BELOW_30_CAGR_AFTER_EXHAUSTION",
    "Canonical reserved decision classes not repeated here remain governed by exact pointer CENTRAL/WORKSPACE_POLICY.md."
  ],
  "authority_envelope": {
    "paths": [
      "MODEL/**",
      "CODE/research/**",
      "DATA/derived/**",
      "DATA/REQUESTS/**",
      "DATA/*.md",
      "DATA/*.csv",
      "DATA/*.json",
      "RESULTS/**",
      "tests/**",
      "CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json",
      "CENTRAL/OPEN_PROBLEMS.md"
    ],
    "actions": [
      "MODEL_VALIDATE",
      "MODEL_SEMANTIC_CHANGE",
      "DATA_READINESS",
      "DATA_SEMANTIC_CHANGE"
    ]
  },
  "dynamic_branches": {
    "JOB4_RESEARCH_CANDIDATE": {
      "paths": [
        "MODEL/**",
        "CODE/research/**",
        "DATA/derived/**",
        "RESULTS/**",
        "tests/**"
      ],
      "actions": [
        "MODEL_VALIDATE"
      ],
      "task_type": "optimize"
    },
    "JOB4_DATA_DIAGNOSTIC": {
      "paths": [
        "DATA/derived/**",
        "DATA/REQUESTS/**",
        "DATA/*.md",
        "DATA/*.csv",
        "DATA/*.json",
        "RESULTS/**"
      ],
      "actions": [
        "DATA_READINESS"
      ],
      "task_type": "research_data"
    },
    "JOB4_SEMANTIC_PARITY": {
      "paths": [
        "MODEL/**",
        "CODE/research/**",
        "RESULTS/**",
        "tests/**"
      ],
      "actions": [
        "MODEL_SEMANTIC_CHANGE",
        "MODEL_VALIDATE"
      ],
      "task_type": "validation"
    }
  }
}
```
