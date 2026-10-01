status: USER_AUTHORIZED_REOPEN
task_id: GOV-PRIOR-JOB-REOPEN-PATH-20261002
authority_mode: GOVERNANCE_REOPEN
reopen_job: JOB4_5
mainline_job: JOB4_5
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

# GOV-PRIOR-JOB-REOPEN-PATH-20261002

## User decision

The user has explicitly decided that current Capital Rotation / model-tuning work belongs back in Job4, not Job4.5. Historical Job4 -> Job4.5 work remains valid evidence; the current active research owner must be able to return to Job4 before the Capital Rotation research dispatch is published.

## Problem

Current governance supports:
- same-Job GOVERNANCE_REOPEN; and
- forward-only next-phase GOVERNANCE_TRANSITION.

It has no lawful path for an explicit user-authorized reopen of the immediately previous Roadmap Job. Therefore a direct Job4 READY would deterministically STOP even though the user has explicitly reopened Job4.

## Target

Make the smallest governance repair necessary to support an explicit, fail-closed prior-Job reopen without adding a new lifecycle/state/controller.

Prefer extending the existing GOVERNANCE_REOPEN semantics rather than creating a parallel workflow.

Required semantics:
1. Default GOVERNANCE_REOPEN remains same-Job.
2. A prior-Job reopen is allowed only when the ingress explicitly names both current/from Job and exact reopen/target Job.
3. Target must be the immediately preceding legal Roadmap phase; no arbitrary jump.
4. Current MAINLINE_AUTHORIZATION + terminal ACTIVE_JOB_CONTRACT must match the from Job.
5. Exact task/input/base/lock/2026 checks remain mandatory.
6. User authorization is task-bound and one-use; no automatic persistence.
7. Historical evidence and the prior forward transition remain immutable history.
8. Reopening Job4 does not authorize Freeze, production, Job5/6, 2026, hard-guard relaxation, data purchase/credential, or deletion.
9. Once Job4 is reopened, future Job4 work uses normal same-Job authority; re-entry to Job4.5 later again requires the normal explicit user transition.
10. Do not auto-publish the Capital Rotation research READY in this governance task.

## Scope

Audit/repair only the minimum current authority/tooling/tests needed:
- CENTRAL/WORKSPACE_POLICY.md
- projected routing/policy only if required
- tools/do_job_preflight.ps1 and directly coupled validators/resolver
- exact focused tests
- CURRENT_STATUS / MAINLINE_AUTHORIZATION / ACTIVE_JOB_CONTRACT only as required for the governance terminal; do not perform the actual Job4 research reopen in this task unless current terminal semantics require it for the new-path regression fixture.

Do not touch MODEL/DATA research truth, strategy Candidates, V4, KPI, G, holdings rules, or research results.

## Acceptance

PASS requires:
- existing same-Job reopen still passes unchanged;
- existing forward transition still passes unchanged;
- explicit current Job4.5 -> immediate-prior Job4 reopen fixture passes only with exact user-bound metadata;
- missing authorization, wrong current Job, non-adjacent backward jump, stale base, active conflicting task, 2026 mismatch, or reserved authority all fail closed;
- no new lifecycle state/controller;
- one focused independent governance review;
- exact-main selected governance CI + matching COMPLETE ACK.

After this task completes, the already-discussed Capital Rotation Job4 research dispatch may be published separately. File/repo slimming is out of scope.
