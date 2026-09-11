# TW Stock

## Start Here

Read order for normal recovery:

1. `README.md`
2. `HANDOFF.md`
3. `CENTRAL/CURRENT_STATUS.md`
4. Handoff-referenced evidence only

Do not read bootstrap archives or raw initial packages during normal work unless a task explicitly requires provenance recovery.

## Authority Map

- `CENTRAL/SPEC.md` owns the project objective, success criteria, and global hard constraints.
- `CENTRAL/ROADMAP.md` owns the approved mainline sequence.
- `CENTRAL/CURRENT_STATUS.md` owns current mainline state and blockers.
- `CENTRAL/OPEN_PROBLEMS.md` owns non-mainline backlog.
- `CENTRAL/WORKSPACE_POLICY.md` owns workflow, Git, backup, audit, cleanup, and operational rules.
- `DATA/DATA_CATALOG.md` and `DATA/SOURCE_MANIFEST.md` own data provenance and source inventory.
- `HANDOFF.md` owns immediate recovery pointers.

## Folder Map

- `CENTRAL/` contains active authority and concise current recovery aids only; dispatch controls live only on `gpt-dispatch`.
- `DATA/` contains data catalogs, source manifests, working data areas, and local-only bootstrap archives.
- `MODEL/` contains current model/module contracts and future model version files.
- `RESULTS/` contains compact reports, completed audit evidence, and job outputs.
- `CODE/` contains implementation.
- `tests/` contains verification.
- `SKILLS/` contains repo-local skills after explicit inheritance audit.
- `tools/` contains repository-operational tooling only, including PGT/Codex communication and ownership-audit helpers. Model/research runners live with their modules under `CODE/`.
- `HISTORY/` contains archived decisions, execution streams, ingress evidence, and backups. `HISTORY/backup/` contains checkpoint and rollback snapshots.

## Local Tooling

- `do job` is the sole manual execution path: pull, run `tools/do_job_preflight.ps1`, then execute only an eligible READY transaction from `origin/gpt-dispatch`.
- Preflight is read-only and absolute: a `STOP` result is reported, never repaired by the executor.
- `tools/.runtime/codex/` is an ignored runtime-copy location retained for executor internals, not a watcher service.

## Bootstrap State

Bootstrap is complete. Active project truth lives in the formal authority files above; archived bootstrap inputs are provenance only.
