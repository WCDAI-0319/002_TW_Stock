---
name: rule_audit
description: Procedure for rule_audit after selection by CENTRAL/WORKSPACE_POLICY.md.
---

# Rule Audit Skill

Run a read-only classification before backup and governance mutation. After the scoped Backup Skill requirement is satisfied, repair authorized governance defects and run the final rule audit.

Use the policy-selected rollback mode. A reachable exact Git base/blob is sufficient
for ordinary tracked repairs; a physical backup is required only for protected
unreconstructible state. Verify cause, exact task-owned paths and affected checks
for a bounded same-lock repair; continue inside the published envelope. An unknown
cause/scope, altered authority or exhausted causal budget fails at its existing gate.

Rule Audit classifies governance semantics and owns task-authorized governance repair. It does not execute evidence movement; cleanup does. For each proposed disposition, identify canonical owner, live references, duplicate or unique status, guard, and rollback requirement before backup/cleanup acts.

## Authority Inputs

Read the current task, then use:

- `README.md` as the human-facing responsibility and navigation map.
- `AGENTS.md` as the thin agent operating contract and protected constraints.
- `CENTRAL/WORKSPACE_POLICY.md` as the authoritative owner for management rules, workflow, commands, backup, cleanup, dispatch, checkpoint, and release semantics.
- Current job state files when the task changes gate status.

Anything that conflicts with `AGENTS.md`, conflicts with `CENTRAL/WORKSPACE_POLICY.md`, violates the README responsibility map, mutates Run One, or bypasses the 2026 holdout is NG.

An accepted Module migration requires a recorded pre-check/readiness decision, a
durable rollback checkpoint, post-check evidence, and no unresolved authority
conflict. A partial or failed migration left current after a rollback-required
NG is a governance failure.

For active authority/recovery signposts, verify that each destination exists,
its label matches its actual role, routing is one-directional toward canonical
owners, and no circular, bidirectional, stale, or duplicate navigation path
creates competing truth. Report Navigation/Signpost Violations separately.

## Lifecycle

For governance / management-rule / file-architecture changes:

1. `SCAN`
2. `CLASSIFY`
3. Complete the policy-selected `backup` procedure before authorized mutation
4. `REPAIR`
5. `RE-SCAN`
6. `PASS` only when `Total Unresolved` is `0`

Invocation/dependency conditions come only from the WORKSPACE_POLICY table; this procedure does not define a second Backup trigger.

## Required Scan Surface

Use the affected-owner scope and top-level governed folder metadata. Check active role, pointer direction, exact source/authority, stale defaults and unique versus duplicate evidence. Do not expand a bounded governance audit into DATA/model/research validation. Repository-wide governance/cleanup may require a full folder-system audit; that is the selected Rule Audit procedure, not a generic terminal trigger.

Classify semantic/logical conflicts, AGENTS/policy/README ownership, duplicate WHEN/HOW, generic paths bypassing selection, conditional-policy versus unconditional-runtime checks, wrong-location/stale/orphan truth and navigation/signpost violations. WORKSPACE_POLICY solely owns invocation and composition; each selected Skill owns its reads, work, post-checks and full checks. An intentional complementary integrity check is distinguished from competing procedure/trigger ownership. `tools/gov_ai_routing_audit.py` provides deterministic responsibility/projection subchecks; semantic source inspection and the complete category report remain required.

## Report Format

Every audit report must include counts for:

- Semantic Conflicts
- Logic Conflicts
- AGENTS Conflicts
- WORKSPACE_POLICY Conflicts
- README Responsibility Violations
- Rule/Authority Duplications
- Responsibility Overlaps
- Legacy Residues
- Wrong-location Artifacts
- Version/Generation Conflicts
- Dead/Stale References
- Missing Registrations/Documentation
- Orphan/Redundant Artifacts
- Unexpected Conflicts
- Repairs Applied
- User Decisions Required
- Total Unresolved
- Status

`Status` is `PASS` only when `Total Unresolved` is `0`; otherwise it is `NG`.

## Complete procedure and completion evidence

Invocation and dependency selection belong solely to `CENTRAL/WORKSPACE_POLICY.md`.

1. Read only: README, AGENTS, exact WORKSPACE_POLICY routing/owner sections and the changed governance surfaces. Use top-level path metadata; inspect MODEL/DATA/foundation authority only if that ownership or meaning changed, through the policy-selected domain Skill. Do not open unrelated cold history.
2. Record scoped pre-check authority, protected boundaries, inputs and blockers; do not convert an unsupported assumption into PASS.
3. Perform this Skill's procedure above and retain exact reproducible output/evidence pointers. Another selected Skill retains its own HOW; do not duplicate it here.
4. Run the Skill-owned checks below. At a policy-defined major node, include `major_checks`; these are part of this procedure, not generic lifecycle work. Domain-only procedures with no universal command use the named manual result covering the full applicable package.
5. Record every executable exit/result and the named manual observations with exact task/input/base/status, scoped evidence path/hash, relevant source identities and unresolved findings. Missing/failed/skipped work cannot claim COMPLETE; FAILED/BLOCKED retains its exact reason and partial results. Stop on a violated guard, preserve evidence and restore only when the authorized rollback procedure requires it.

```skill-postchecks
{
  "checks": [
    {
      "id": "workflow_projection",
      "argv": [
        "python",
        "tools/workflow_policy_projection.py",
        "--repo",
        "{repo}"
      ],
      "sources": [
        "tools/workflow_policy_projection.py"
      ],
      "inputs": [
        "CENTRAL/WORKSPACE_POLICY.md",
        "CENTRAL/SKILL_ROUTING_POLICY.json",
        "CENTRAL/AI_RUNTIME_LEVELS.json",
        "tools/workflow_policy_projection.py",
        "tools/runtime_levels.py"
      ],
      "validation_layers": [
        "UNIT",
        "MILESTONE",
        "TERMINAL"
      ]
    },
    {
      "id": "responsibility_audit",
      "argv": [
        "python",
        "tools/gov_ai_routing_audit.py",
        "--repo",
        "{repo}"
      ],
      "sources": [
        "tools/gov_ai_routing_audit.py"
      ],
      "inputs": [
        "tools/**",
        "tests/**",
        "SKILLS/**",
        "CENTRAL/WORKSPACE_POLICY.md",
        "CENTRAL/SKILL_ROUTING_POLICY.json",
        "CENTRAL/AI_RUNTIME_LEVELS.json",
        "CENTRAL/SPEC.md",
        "CENTRAL/ROADMAP.md",
        ".github/workflows/**",
        "README.md",
        "AGENTS.md"
      ],
      "validation_layers": [
        "UNIT",
        "MILESTONE",
        "TERMINAL"
      ]
    },
    {
      "id": "responsibility_regressions",
      "argv": [
        "python",
        "-m",
        "unittest",
        "tests.test_lean_validation",
        "tests.test_workflow_policy_projection",
        "tests.test_skill_router_architecture_review",
        "tests.test_skill_routing_minimality",
        "tests.test_workflow_skill_integration_v2"
      ],
      "sources": [
        "tests/test_lean_validation.py",
        "tests/test_workflow_policy_projection.py",
        "tests/test_skill_router_architecture_review.py",
        "tests/test_skill_routing_minimality.py",
        "tests/test_workflow_skill_integration_v2.py"
      ],
      "inputs": [
        "tools/**",
        "tests/**",
        "SKILLS/**",
        "CENTRAL/WORKSPACE_POLICY.md",
        "CENTRAL/SKILL_ROUTING_POLICY.json",
        "CENTRAL/AI_RUNTIME_LEVELS.json",
        "CENTRAL/SPEC.md",
        "CENTRAL/ROADMAP.md",
        ".github/workflows/**",
        "README.md",
        "AGENTS.md"
      ],
      "validation_layers": [
        "MILESTONE",
        "TERMINAL"
      ]
    }
  ],
  "major_checks": [
    {
      "id": "governance_full_regressions",
      "argv": [
        "python",
        "-m",
        "unittest",
        "tests.test_preflight_governance_transition",
        "tests.test_preflight_governance_reopen",
        "tests.test_execution_recovery_guards",
        "tests.test_host_execution_evidence",
        "tests.test_relocation_validation",
        "tests.test_preflight_owned_interruption",
        "tests.test_governance_reconcile",
        "tests.test_jev_checkpoints",
        "tests.test_jev_adapter",
        "tests.test_jev_delegation",
        "tests.test_gov_ai_routing_dot",
        "tests.test_bounded_retry_routing",
        "tests.test_work_unit_router",
        "tests.test_governance_contract_audit",
        "tests.test_govauto2_continuation",
        "tests.test_job_scoped_controller",
        "tests.test_job2_autonomy_contract",
        "tests.test_governance_simplification"
      ],
      "sources": [
        "tests/test_preflight_governance_transition.py",
        "tests/test_preflight_governance_reopen.py",
        "tests/test_execution_recovery_guards.py",
        "tests/test_host_execution_evidence.py",
        "tests/test_relocation_validation.py",
        "tests/test_preflight_owned_interruption.py",
        "tests/test_governance_reconcile.py",
        "tests/test_jev_checkpoints.py",
        "tests/test_jev_adapter.py",
        "tests/test_jev_delegation.py",
        "tests/test_gov_ai_routing_dot.py",
        "tests/test_bounded_retry_routing.py",
        "tests/test_work_unit_router.py",
        "tests/test_governance_contract_audit.py",
        "tests/test_govauto2_continuation.py",
        "tests/test_job_scoped_controller.py",
        "tests/test_job2_autonomy_contract.py",
        "tests/test_governance_simplification.py"
      ],
      "inputs": [
        "tools/**",
        "tests/**",
        "SKILLS/**",
        "CENTRAL/WORKSPACE_POLICY.md",
        "CENTRAL/SKILL_ROUTING_POLICY.json",
        "CENTRAL/AI_RUNTIME_LEVELS.json",
        "CENTRAL/SPEC.md",
        "CENTRAL/ROADMAP.md",
        ".github/workflows/**",
        "README.md",
        "AGENTS.md"
      ]
    }
  ],
  "manual_checks": [
    "scoped_rule_audit"
  ],
  "owner": "SKILLS/rule_audit/SKILL.md"
}
```
