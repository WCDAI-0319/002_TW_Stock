# Local Tools

This folder contains repository/local operational tooling only. Model and research runners live with their branch modules under `CODE/monster50/` and `CODE/rapid20/`.

## Operations

- `do_job_preflight.ps1` validates a READY `gpt-dispatch` transaction at its exact starting main base, checks declared safety requirements and write scope, then publishes its durable `RUNNING` lock. It does not revalidate a task against its own legal later commits.
- `repository_ownership_audit.py` inventories governed folders and fails on wrong-location artifacts or non-empty Download ingress.

## Dispatch execution

`origin/gpt-dispatch` solely owns `CENTRAL/CODEX_INPUT.md`, `CENTRAL/CODEX_JOB_STATE.md`, `DATA/Download/**`, and `TEMPORARY/**`. Feasibility is optional unless a dispatch explicitly declares it required. The executor reads those paths through Git objects into ignored runtime copies; it never checks out or merges that branch. `tools/.runtime/codex/` remains an ignored runtime-copy location only.

These tools do not own project mission, model truth, data truth, or strategy results.
