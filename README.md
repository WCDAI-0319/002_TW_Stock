# TW Stock

## Start Here

Read order for normal recovery:

1. `README.md`
2. `AGENTS.md`
3. `CENTRAL/SPEC.md`
4. `CENTRAL/ROADMAP.md`
5. `CENTRAL/CURRENT_STATUS.md`
6. `HANDOFF.md`
7. `CENTRAL/WORKSPACE_POLICY.md` only when workflow semantics are needed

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

- `CENTRAL/` contains active authority, current recovery aids, job dispatch, and PGT/Codex communication control files only.
- `DATA/` contains data catalogs, source manifests, working data areas, and local-only bootstrap archives.
- `MODEL/` contains current model/module contracts and future model version files.
- `RESULTS/` contains compact reports, completed audit evidence, and job outputs.
- `CODE/` contains implementation.
- `tests/` contains verification.
- `SKILLS/` contains repo-local skills after explicit inheritance audit.
- `tools/` contains repository-operational tooling only, including PGT/Codex communication and ownership-audit helpers. Model/research runners live with their modules under `CODE/`.
- `HISTORY/` contains archived decisions, execution streams, ingress evidence, and backups. `HISTORY/backup/` contains checkpoint and rollback snapshots.

## Local Tooling

- `do job` is the default manual path: pull, run `tools/do_job_preflight.ps1`, then execute only an eligible READY dispatch.
- `start_watcher_sync.bat` and `tools/watch_codex_input.ps1` are optional PGT/Codex sync/preview convenience tools; they do not launch Codex.
- `.codex-watcher/` is generated runtime state/log output and is not Git-tracked.

## Bootstrap State

This repository is being initialized from bootstrap inputs. Active project truth must live in the formal authority files above after migration.
