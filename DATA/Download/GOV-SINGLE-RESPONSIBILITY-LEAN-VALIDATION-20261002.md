status: USER_AUTHORIZED_REOPEN
task_id: GOV-SINGLE-RESPONSIBILITY-LEAN-VALIDATION-20261002
authority_mode: GOVERNANCE_REOPEN
reopen_job: JOB4_5
mainline_job: JOB4_5
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

# GOV-SINGLE-RESPONSIBILITY-LEAN-VALIDATION-20261002

## User authorization

The user explicitly authorizes one governance refactor to remove duplicated/conflicting post-check triggers and enforce responsibility uniqueness, token/read minimization, clear ownership boundaries, and semantic consistency.

This is governance/workflow architecture only. No research/model/baseline/KPI/G/holdings/2026/Freeze/production/Job transition change is authorized.

## Root problem

The active workflow currently contains a real semantic conflict:

- Skill-first policy says task classification / selected skills decide which domain procedures are required.
- Separate global terminal/finalizer/CI paths independently require model/research/governance post-checks for every terminal, including tasks that did not select those skills.

This creates duplicate trigger ownership, no-op proof burden, excessive reads/tests/tokens, and contradictory semantics. Prior rule audits missed it because they checked authority duplication without systematically comparing WHEN/trigger ownership across policy -> skill -> runtime -> CI.

## Governing principles

The repair must make these principles mechanically true:

1. Responsibility uniqueness: one canonical trigger owner and one procedure owner for each semantic check.
2. Skill owns HOW: domain-specific validation runs only because the resolved task/skill profile requires it.
3. Global lifecycle owns only universal lifecycle integrity; it must not silently own model/research/rule/data procedures.
4. Token/read minimization: normal recovery and validation read the smallest exact authority/evidence set needed for the active scope.
5. No semantic conflict: policy, skill, runtime enforcement and CI must agree on WHEN a check runs and WHO owns it.
6. No negative-proof tax: a task that did not touch a domain should not run that domain's full validator merely to prove it did not touch it; global write-scope / changed-owner checks are the boundary proof.
7. Remote trust is preserved: exact-main remote CI remains authoritative, but runs only the validation profile actually required by the task.

## Mandatory architecture work

Before mutation, Codex/coordinator must decompose this composite governance task under the current work-unit routing rules and review the plan through Jev when available. Use an interaction matrix, not isolated fixes.

### A. Trigger Ownership Matrix

Inventory the active execution/terminal chain at minimum:

preflight -> skill router -> work execution -> skill post-check -> validate_terminal_evidence -> finalize_dispatch -> governance CI -> ACK.

For each semantic check, record:
- semantic/check name;
- trigger owner (WHEN);
- procedure owner (HOW);
- runtime enforcement point;
- CI enforcement point;
- current duplication/conflict;
- target disposition: KEEP_GLOBAL / SKILL_OWNED / CONDITIONAL / REMOVE_DUPLICATE.

Cover at least:
- task/input/base/lock identity;
- write scope;
- terminal evidence/status/token;
- exact pushed SHA / remote CI / ACK;
- workspace hygiene;
- rule/authority audit;
- backup;
- model lifecycle/version/reference validation;
- research conclusion regression;
- data/PIT/source validation;
- Jev checkpoint/readiness validation;
- architecture review;
- runtime routing / MISS_MODEL.

### B. Global Minimal Gate

Define and implement one minimal universal terminal gate. It may own only lifecycle invariants that apply to every task, such as exact task/input/base/lock ownership, allowed write scope, terminal evidence/status identity, exact pushed SHA, remote CI result and matching ACK.

It must not unconditionally invoke model, research, data, rule-audit, cleanup, architecture-review or other domain procedures.

### C. Skill/profile-driven validation

The resolved task_class / skill chain becomes the only trigger source for domain post-checks.

- Skills own HOW and exact validation procedure.
- Finalizer/terminal validator verifies that the required selected-skill receipts/profile checks completed; it does not independently decide to run domain validators.
- CI replays the required validation profile remotely against exact main rather than running every domain suite for every task.
- Add a lightweight verification-only profile/class for smoke/read-only/integrity tasks that need targeted receipt/proof checks but no governance/model/research audit.
- Do not create another generic orchestration framework.

### D. Remove current unconditional conflicts

Specifically inspect and correct current unconditional behavior in:
- tools/validate_terminal_evidence.ps1;
- tools/finalize_dispatch.ps1;
- .github/workflows/governance.yml;
- SKILLS/validation/SKILL.md;
- CENTRAL/WORKSPACE_POLICY.md;
- CENTRAL/SKILL_ROUTING_POLICY.json projection;
- relevant routing/terminal tests.

Expected semantic direction:
- research_conclusion_regression runs only for a research/research-knowledge relevant profile;
- model lifecycle/version/reference checks run only for validation/model-lifecycle relevant profiles;
- rule_audit/workspace-hygiene/backup run only when the routed governance skill bundle requires them;
- universal lifecycle integrity remains global.

### E. Rule Audit blind-spot repair

Extend Rule Audit so future audits cannot report PASS while trigger semantics conflict.

Add explicit classifications/checks for at least:
- Trigger Ownership Conflicts;
- Skill Bypass / Unconditional Domain Gate;
- Duplicate Validation;
- Redundant Execution / No-op Proof Burden;
- Responsibility/Trigger Overlap;
- Unconditional Expensive Gate where information gain is not task-relevant.

Rule Audit must compare policy -> selected skill -> runtime enforcement -> CI trigger semantics, not only file/authority ownership.

### F. Read/token minimization

Refine required read behavior:
- normal recovery remains README -> CURRENT_STATUS -> active control pair -> exact pointer only;
- selected skills declare only the extra authority/evidence they actually need;
- Rule Audit defaults to scoped audit of touched/current-owner surfaces; full-repo/system audit only for explicit repository/architecture-wide audit/cleanup tasks;
- unchanged verified hashes/pointers are reused; cold RESULTS/HISTORY remain on-demand;
- no full Job/model/research scan merely because a task reaches terminal.

### G. Responsibility map

End with one concise canonical responsibility table, with no duplicated normative owner:
- policy/authority;
- task classification / trigger selection;
- skill procedure;
- runtime enforcement;
- CI remote verification;
- terminal publication/ACK.

README/AGENTS/status may point to owners but must not restate procedures.

## Boundaries

- Preserve single-writer, exact READY/RUNNING CAS, task/input/base identity, write-scope, exact-main remote verification and matching ACK.
- Preserve retry ceiling and MISS_MODEL semantics.
- Preserve dynamic LEVEL mapping and actual runtime receipts.
- Preserve Jev advisory boundaries and manual-only runtime gates.
- Preserve Job4.5/V4 and all model/research/data truth.
- Do not weaken PIT/source validation when a task actually selects the relevant skill/profile.
- Do not turn optional domain validation into silent best-effort; when selected, it remains fail-closed.
- Do not add follow-on governance READY.
- Unrelated findings remain exact-pointer EVIDENCE_ONLY; no scope cascade.

## Acceptance

PASS requires all of the following:

1. Trigger Ownership Matrix has exactly one trigger owner per semantic check.
2. Global terminal gate contains only universal lifecycle checks.
3. Domain validators execute only through selected task/skill validation profiles.
4. validate_terminal_evidence no longer unconditionally runs research/model domain audits.
5. remote CI no longer runs unrelated model/research/Job4 suites for a verification-only or unrelated task.
6. governance_repair still correctly invokes its governance skill bundle and backup when it mutates governance.
7. validation/research/data skills still fail closed when actually selected.
8. a verification-only fixture proves targeted checks can terminal without rule/model/research over-validation.
9. Rule Audit detects an injected duplicate/conflicting trigger-owner fixture and passes the corrected real repo.
10. recovery/read-path tests prove minimal default reads and scoped Rule Audit behavior.
11. relevant lifecycle/CAS/exact-SHA/ACK security regressions remain PASS.
12. no protected research/model/data semantics change.
13. exactly one independent terminal review focused on trigger ownership and regression risk; do not perform an unrelated full-repo audit.
14. terminal report includes before/after responsibility matrix and measured test/profile reduction for the verification-only fixture without inventing token savings.
15. exact-main remote CI and matching COMPLETE ACK succeed under the new profile-driven design.

## Recovery

Use incremental read and current canonical owners. The current task itself may need to pass the legacy full terminal path one final time while replacing it; do not treat that legacy burden as evidence the new design should retain it. Critical defects in this refactor may be repaired inside the same task. Noncritical adjacent findings do not spawn tasks.

At terminal, re-read current canonical authority and confirm Job4.5/V4, 2026 seal, Job5/6, Freeze and production boundaries are unchanged.
