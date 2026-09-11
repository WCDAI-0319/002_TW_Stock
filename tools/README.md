# Local Tools

This folder contains repository/local operational tooling only. Model and research runners live with their branch modules under `CODE/monster50/` and `CODE/rapid20/`.

## Operations

- `do_job_preflight.ps1` validates the canonical dispatch transaction and protects branch/hash/dirty/Class-C boundaries.
- `repository_ownership_audit.py` inventories governed folders and fails on wrong-location artifacts or non-empty Download ingress.

## PGT/Codex Communication

- `watch_codex_input.ps1` watches and synchronizes Codex input control files.
- `../start_watcher_sync.bat` launches the watcher in sync mode.

Generated watcher runtime state belongs in `.codex-watcher/` and is not Git-tracked.

These tools do not own project mission, model truth, data truth, or strategy results.
