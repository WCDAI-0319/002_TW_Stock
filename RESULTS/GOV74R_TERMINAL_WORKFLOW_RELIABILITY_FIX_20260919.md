# GOV74R Terminal Workflow Reliability Fix

Status: `GOV74R_TERMINAL_WORKFLOW_RELIABILITY_FIX_COMPLETE`
Task ID: `GOV74R-TERMINAL-WORKFLOW-RELIABILITY-FIX-20260919`
Terminal status: `COMPLETE`

## Scope and outcome

This governance/tooling-only repair closes the two terminal failures exposed by
JOB2A2.  It changes no MODEL, DATA trust, source, research, 2026 outcome, or
Job2A3 reconciliation truth.

1. `tools/validate_terminal_evidence.ps1` is the fail-closed pre-push validator.
   It requires the selected evidence to contain the exact full task id and
   terminal status, and validates the terminal `CURRENT_STATUS` token when one
   is declared.
2. `tools/finalize_dispatch.ps1` now has the enforced order: local validation,
   final evidence commit/push, exact-SHA governance verification in
   `ack_dispatch.ps1`, then control-plane ACK.  It cannot stage or push final
   evidence before the validator passes.
3. `tools/remote_governance_verification.py` now resolves authentication in
   priority order: `GITHUB_TOKEN`, `GH_TOKEN`, then `git credential fill` for
   `https://github.com`.  It parses only the helper's password field in memory,
   never prints/stores it, and returns `REMOTE_AUTH_UNAVAILABLE` when no usable
   credential exists.
4. The local lifecycle fixture invokes ACK in `-TestMode`, preserving its
   intended isolated/local behavior while production ACK retains exact-SHA CI.

## Focused verification

- New terminal-workflow tests prove environment-token priority, credential-helper
  fallback, generic no-leak failure, exact task-id/status rejection before push,
  and valid exact evidence acceptance.
- Existing remote-governance tests, executor lifecycle fixture, model version /
  cutover / reference audits, repository ownership audit, and `git diff --check`
  pass locally.
- A live verification run with `GITHUB_TOKEN` and `GH_TOKEN` intentionally
  removed succeeded through the configured Git credential helper for existing
  main SHA `c59cea840e61275a9c3a3ed5d0b79c8882065491` (governance run
  `35393834881`).  No credential material is recorded here.

## Rule audit

| Category | Count |
| --- | ---: |
| Semantic Conflicts | 0 |
| Logic Conflicts | 0 |
| AGENTS Conflicts | 0 |
| WORKSPACE_POLICY Conflicts | 0 |
| README Responsibility Violations | 0 |
| Rule/Authority Duplications | 0 |
| Responsibility Overlaps | 0 |
| Legacy Residues | 0 |
| Wrong-location Artifacts | 0 |
| Version/Generation Conflicts | 0 |
| Dead/Stale References | 0 |
| Missing Registrations/Documentation | 0 |
| Orphan/Redundant Artifacts | 0 |
| Unexpected Conflicts | 0 |
| Repairs Applied | 6 |
| User Decisions Required | 0 |
| Total Unresolved | 0 |

Status: `PASS`.

## Backup and next gate

The scoped rollback snapshot is
`HISTORY/backup/2026-09-19T00-00-00+08-00-gov74r-terminal-workflow-reliability/`.
The exact-SHA governance requirement is unchanged.  The project remains at
`JOB2A2_G_RELEASE_GATE_AWAITING_USER_DECISION`; this repair does not select or
canonize a G release gate.
