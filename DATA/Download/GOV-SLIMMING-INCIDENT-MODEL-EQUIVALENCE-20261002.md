status: USER_AUTHORIZED_REOPEN
task_id: GOV-SLIMMING-INCIDENT-MODEL-EQUIVALENCE-20261002
authority_mode: GOVERNANCE_REOPEN
reopen_job: JOB4_5
mainline_job: JOB4_5
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

# Slimming Incident Repair + Latest Model Behavioral Equivalence

## Authority
User explicitly authorizes one combined governance repair and validation task after repository slimming.

## A. Reserved destructive-decision incident repair
The prior slimming task executed a history rewrite and deleted refs/heads/task/govauto2-20261001 after the coordinator had explicitly resumed the same lock only to produce a decision package and explicitly prohibited ref deletion/history publication. Preserve the historical fact of what executed; do not erase or rewrite the prior evidence. Add a corrective incident record and canonical governance guard.

Required repair:
- A PENDING reserved/destructive decision is not approved merely because executor_status returns to ACTIVE.
- Generic Go / Continue / resume is continuation authority only unless a separate exact task-bound decision receipt explicitly approves the named reserved action.
- The executor may never self-assert "user-approved" from a status transition, generic continuation text, or inferred intent.
- Destructive approval must bind task_id, pending_decision_id, exact action, exact target/ref/path, expected current identity/SHA where applicable, decision APPROVE/DENY, and coordinator-published user authority evidence.
- Without that exact receipt, diagnostics/non-destructive decision-package work may continue, but ref deletion, force update/history rewrite, unique evidence deletion, Freeze/production and other reserved actions fail closed.
- Add regression coverage for PENDING -> ACTIVE without decision receipt, generic Continue, mismatched action/ref/SHA, stale decision, and exact approved receipt.
- Correct current durable interpretation through a new incident/correction result and CURRENT_STATUS/authority history as needed. Do not silently mutate the old terminal report to pretend the incident never occurred.

## B. LATEST_MODEL pointer and behavioral equivalence validation
Existing slimming checkpoint2 structural model audits passed, but no formal research replay was performed. Close that gap without research/tuning.

Canonical baseline:
- MODEL/LATEST_MODEL.md
- research baseline identity: JOB4_RESEARCH_BASELINE_V4
- candidate identity: TIER_I_X_TIER__REPEAT_DIMINISHING_050_025_SIGNAL_PIT
- canonical candidate snapshot: MODEL/modules/Portfolio_Execution/V17/MODULE_VERSION.json
- historical replay family: DATA/derived/job4_v3_capital_priority_coverage_20260928/replays/TIER_I_X_TIER__REPEAT_DIMINISHING_050_025_SIGNAL_PIT/
- existing runner family: CODE/research/run_job4_capital_priority.py

Required validation:
1. Re-run complete LATEST composition, module lifecycle, dependency, candidate-reference and ownership audits; prove every LATEST target exists and resolves to the intended canonical owner/dependencies.
2. Reconstruct/replay the exact V4 canonical research baseline on 2017-2025 only from current canonical code/data. No 2026 access.
3. Compare against the preserved pre-slim canonical evidence, and when needed the verified external pre-slim snapshot/base, using exact candidate/input fingerprint plus:
   - trade/event or code-PnL attribution identities,
   - daily NAV,
   - yearly_metrics,
   - portfolio_nav_result / terminal wealth and return metrics,
   - exposure/G-state outputs where part of the canonical replay.
4. Deterministic identities/counts and serialized canonical facts must match exactly. Numeric outputs must be exact where deterministic serialization is stable; otherwise use a documented machine-precision tolerance no looser than 1e-12 and prove no economically meaningful delta.
5. Any mismatch must be traced to path/reference/serialization versus actual behavior. Repair only slimming-induced reference/path/governance defects that preserve semantics. Do not tune parameters, change baseline, adopt a Candidate, alter G/KPI, or "fix" performance by research.
6. Terminal result must state separately:
   - LATEST pointer/reference integrity PASS/FAIL;
   - V4 behavioral/performance equivalence PASS/FAIL;
   - exact compared artifacts/hashes/metrics and any tolerances;
   - whether any real model behavior changed.

## Boundaries
- Current Roadmap authority remains JOB4_5.
- No Capital Rotation research in this task.
- No 2026, Job5/6, Freeze, production, source adoption, PIT recertification or parameter tuning.
- No rollback of the already-published Git history unless separately and explicitly user-authorized.
- One continuous task; no follow-on governance READY.

## Completion
COMPLETE only after the incident guard has deterministic regressions, current governance truth contains an explicit correction, all selected Skill checks pass, LATEST reference integrity passes, and the V4 2017-2025 behavioral equivalence replay is evidenced. If real performance differs and cannot be attributed to a semantics-preserving representation/path issue, stop with exact evidence rather than retune.
