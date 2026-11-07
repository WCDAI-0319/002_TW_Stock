# Local Tools

This folder contains repository/local operational tooling only. Model and research runners live with their branch modules under `CODE/monster50/` and `CODE/rapid20/`.

## Operations

- `do_job_preflight.ps1` validates a READY `gpt-dispatch` transaction at its exact starting main base, checks declared safety requirements and write scope, then publishes its durable `RUNNING` lock. It does not revalidate a task against its own legal later commits.
- `set_executor_status.ps1` performs the zero-side-effect activity transition for an already locked task: use `PENDING -Reason` only for an exact user decision/input; use `INTERRUPT -Reason` only for an unavailable external result/dependency, unavoidable session ending, or recoverable blocker; and use `CONTINUE` to restore ACTIVE on the same lock. It never changes task lifecycle state or acquires a new lock; detailed semantics are owned by `CENTRAL/WORKSPACE_POLICY.md`.
- `finalize_dispatch.ps1` is the sole terminal-main-push path: it invokes `validate_terminal_evidence.ps1` before staging/pushing, then requires exact-SHA remote governance success through `ack_dispatch.ps1` before the control-plane ACK. Remote verification prefers environment tokens and otherwise uses the configured Git credential helper without exposing credentials.
- Dispatch authors run `validate_dispatch_content.ps1 -ValidateRequiredSkills` against the dispatch base before publishing READY. Preflight repeats required-skill existence validation as the second line of defense.
- `validate_dispatch_content.ps1` checks a proposed dispatch against its named canonical owner for verbatim authority duplication without using arbitrary payload-size limits.
- `repository_ownership_audit.py` inventories governed folders and fails on wrong-location artifacts or non-empty Download ingress.

## Dispatch execution

`origin/gpt-dispatch` solely owns `CENTRAL/CODEX_INPUT.md`, `CENTRAL/CODEX_JOB_STATE.md`, `DATA/Download/**`, and `TEMPORARY/**`. Feasibility is optional unless a dispatch explicitly declares it required. The executor reads those paths through Git objects into ignored runtime copies; it never checks out or merges that branch. `tools/.runtime/codex/` remains an ignored runtime-copy location only.

These tools do not own project mission, model truth, data truth, or strategy results.
