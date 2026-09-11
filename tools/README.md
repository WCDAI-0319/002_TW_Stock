# Local Tools

This folder contains repository/local operational tooling only. Model and research runners live with their branch modules under `CODE/monster50/` and `CODE/rapid20/`.

## Operations

- `do_job_preflight.ps1` validates the independent `gpt-dispatch` transaction, its exact main base, feasibility binding, and allowed transaction paths.
- `repository_ownership_audit.py` inventories governed folders and fails on wrong-location artifacts or non-empty Download ingress.

## Dispatch execution

`origin/gpt-dispatch` solely owns control files, feasibility, `DATA/Download/**`, and `TEMPORARY/**`. The executor reads them through Git objects into ignored runtime copies; it never checks out or merges that branch. `tools/.runtime/codex/` remains an ignored runtime-copy location only.

These tools do not own project mission, model truth, data truth, or strategy results.
