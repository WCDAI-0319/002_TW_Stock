# JOB58R workspace hygiene and temporary sweep

Task: `JOB58R-G-CRASH-REGIME-CANDIDATE-TOURNAMENT-20260913`

Status: `OK`

The checkpoint contains task-local runner/test code, frozen-data research
tables, terminal evidence, and a scoped `CURRENT_STATUS` backup. No raw or
derived data is modified; no source acquisition, 2026 input, canonical-model
change, PnL/allocation result, or `DATA/Download/` path is added to main.

Temporary Sweep: the remote manifest has only managed historical `PROMOTED`
or `SUPERSEDED` records, with no JOB58R record and no active `TEMPORARY`
entry. Preflight declared no active ingress. The historical dispatch inbox is
outside this task's declared ingress and is not referenced by JOB58R outputs.

Checkpoint verification passed: 48 tests, terminal status-token validation,
strict-JSON/row-count checks, immutable engine hash,
repository-ownership audit, and `git diff --check`.
