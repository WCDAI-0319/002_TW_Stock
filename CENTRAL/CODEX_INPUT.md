status: READY
task_id: GOV-MULTIAGENT-REUSE-CONFORMANCE-20261005
task_class: governance_repair
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 90515ef60703e0962ee3c38c40514a3a178b9f45
dispatch_parent_commit: f3c9a1fb94faf1ea23916fbd48ed93474e2c9df8
mainline_job: JOB4
reopen_from_job: JOB4
reopen_job: JOB4
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOVMULTIAG1
ingress: DATA/Download/GOV-MULTIAGENT-REUSE-CONFORMANCE-20261005.md
intent_schema: EXECUTION_INTENT_V1
recommended_level: LEVEL_4
recommended_runtime_display: GPT-6.1 Sol / XHigh
recommended_profile: SOL_XHIGH
recommended_profile_reason: cross-layer orchestration regression repair; LEVEL_4 is the ceiling/default while lawful child work must route to lower levels
execution_profile: SOL_XHIGH
runtime_model: gpt-6.1-sol
runtime_reasoning_effort: xhigh
executor_thread_id: 01a106b4-ac34-7aa0-92ac-d4b9d4388910
execution_checkout: C:/Users/User/Desktop/OPEN_AI/TW_Stock

# Multi-Agent reuse/conformance regression repair

The exact user requirements and inherited JOB53 behavior are bound in the task ingress.
Execution Planner owns decomposition and implementation HOW inside this envelope.
Do not open Job4.5 research.

```execution-intent
{
  "goal": "Restore the existing JOB53 reuse-first Multi-Agent orchestration behavior in Execution Planner and add executable cross-layer governance conformance checks so policy/implementation regressions cannot silently pass.",
  "priorities": [
    "Reuse existing canonical JOB53 policy and existing router/child/runtime seams; do not create a parallel framework.",
    "Restore real decomposition/reuse/new-agent/parallel-wave behavior while preserving the single canonical writer.",
    "Prevent agent explosion by maximizing same-lineage/domain handle reuse and forbidding stage/fold/Candidate/substep fan-out.",
    "Make AI-level routing operational through actual child runtime receipts rather than recommendation metadata only.",
    "Audit governance structure plus eight critical conformance seams from recent governance changes; repair only confirmed in-scope regressions."
  ],
  "hard_boundaries": [
    "Do not start Job4.5 research or transition Job4 to Job4.5.",
    "Do not alter strategy/model/data/scientific semantics, historical results, PIT labels, G semantics, Exit timing, wallet/accounting, holdings limits or 2026 sealing.",
    "Do not create a second Planner, coordinator, checker framework, persistent global agent registry, watcher or daemon.",
    "Do not allow child agents to replace the canonical repository writer for mutation.",
    "Do not authorize agent creation for stage, fold, Candidate or small-substep changes inside the same lineage/domain.",
    "Do not permit recursive child-to-child cascade spawning.",
    "Do not weaken exact identity, bounded retry, source/hash lineage, manual-only runtime gates, exact-SHA CI or matching ACK.",
    "Do not rewrite Git history/refs or delete unique evidence."
  ],
  "acceptance": [
    "Planner-level behavior reuses an available trustworthy same-lineage/domain handle before replacement and proves it with positive and negative tests.",
    "When reuse is unavailable, replacement requires an existing permitted new-agent reason and exact compact baton; same-domain fan-out does not create one agent per unit.",
    "The unit dependency graph produces lawful execution waves: independent non-overlapping work may run in parallel while dependencies/shared-state/shared-write work remains serial.",
    "Canonical mutation remains single-writer; child agents are limited to lawful delegated work and validated structured results return to the coordinator for integration.",
    "Actual child runtime receipts bind parent provenance, actual model/effort and routed profile; eligible lower-tier work is demonstrably executed below the whole-task ceiling when lawful.",
    "A synthetic anti-explosion regression demonstrates large same-domain unit counts do not cause large new-agent counts.",
    "Existing router/child-contract/runtime mechanisms are reused; no duplicate orchestration framework or global agent registry is added.",
    "An existing governance/routing audit is extended with executable policy-to-implementation conformance checks and its negative fixture catches the pre-patch hard-coded-parent behavior.",
    "The audit is limited to four classes: unclear/overlapping ownership or responsibility; conflicting governance rules/semantics; duplicated rules/checks/owners; and layered/parallel governance structures that duplicate an existing owner or mechanism.",
    "The audit classifies each finding PASS, DIRECT_REGRESSION_REPAIR or BACKLOG_ONLY with exact owner/evidence pointers.",
    "Run bounded conformance checks on exactly eight named seams: JOB53 reuse/parallel behavior; G10 recommendation versus actual child activation; G3 same-lock deterministic repair continuity; G9 Jev optional fallback; Unit/Milestone/Terminal validation boundaries; stage/check ownership duplication; checkpoint trigger semantics versus invocation scope; and single-writer canonical mutation versus lawful child-agent delegation.",
    "Do not expand beyond the four structural governance classes plus these eight named seams.",
    "Existing critical governance and scientific guards pass, followed by exact-main-SHA governance CI and matching COMPLETE ACK.",
    "Task terminal returns to the user; Job4 remains the mainline and Job4.5 research remains unopened."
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
    "UNIQUE_EVIDENCE_DELETE"
  ],
  "authority_envelope": {
    "paths": [
      "CENTRAL/WORKSPACE_POLICY.md",
      "CENTRAL/SKILL_ROUTING_POLICY.json",
      "CENTRAL/OPEN_PROBLEMS.md",
      "SKILLS/execution-planner/SKILL.md",
      "tools/execution_planner.py",
      "tools/work_unit_router.py",
      "tools/gov_ai_routing_audit.py",
      "tools/workflow_policy_projection.py",
      "tools/runtime_levels.py",
      "tools/host_execution_evidence.py",
      "tests/**",
      ".github/workflows/governance.yml",
      "RESULTS/**"
    ],
    "actions": [
      "GOVERNANCE_SEMANTICS",
      "MODEL_VALIDATE"
    ]
  },
  "dynamic_branches": {
    "ORCHESTRATION_REPAIR": {
      "paths": [
        "SKILLS/execution-planner/SKILL.md",
        "tools/execution_planner.py",
        "tools/work_unit_router.py",
        "tools/runtime_levels.py",
        "tools/host_execution_evidence.py",
        "tests/**"
      ],
      "actions": [
        "GOVERNANCE_SEMANTICS",
        "MODEL_VALIDATE"
      ],
      "task_type": "governance_repair"
    },
    "CONFORMANCE_AUDIT": {
      "paths": [
        "CENTRAL/WORKSPACE_POLICY.md",
        "CENTRAL/SKILL_ROUTING_POLICY.json",
        "CENTRAL/OPEN_PROBLEMS.md",
        "tools/gov_ai_routing_audit.py",
        "tools/workflow_policy_projection.py",
        "tests/**",
        "RESULTS/**"
      ],
      "actions": [
        "GOVERNANCE_SEMANTICS",
        "MODEL_VALIDATE"
      ],
      "task_type": "governance_audit"
    },
    "GOVERNANCE_VALIDATION": {
      "paths": [
        "tools/**",
        "tests/**",
        ".github/workflows/governance.yml",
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
