# TW Stock

## Start Here

Read order for normal recovery:

1. `README.md`
2. `CENTRAL/CURRENT_STATUS.md`
3. the active `origin/gpt-dispatch` control pair, when a task is active
4. `DATA/FOUNDATION_REFERENCE_MANIFEST.csv` when the task consumes or changes current model/reference-data foundations
5. only the exact authority or evidence pointers needed for that task

`CENTRAL/CURRENT_STATUS.md` provides concise current conclusions and blockers;
follow its evidence pointers only when the active gate requires underlying
proof. `RESULTS/` is cold completed evidence/history, not a normal recovery
read: do not open result files by default.

Do not read bootstrap archives or raw initial packages during normal recovery
unless a task explicitly requires a cited legacy artifact.

## Authority Map

- `CENTRAL/SPEC.md` owns the project objective, success criteria, and global hard constraints.
- `CENTRAL/ROADMAP.md` owns the approved mainline sequence.
- `CENTRAL/CURRENT_STATUS.md` owns current mainline state and blockers.
- `CENTRAL/OPEN_PROBLEMS.md` owns non-mainline backlog.
- `CENTRAL/WORKSPACE_POLICY.md` owns workflow, Git, backup, audit, cleanup, and operational rules.
- `MODEL/JOB1_RESEARCH_FREEZE.yaml` owns the frozen Job1 research contract.
- `MODEL/JOB2_ENTRY_OWNERSHIP_CONTRACT.yaml` owns the current Job2 entry/stacking ownership delta.
- `DATA/DATA_CATALOG.md` and `DATA/SOURCE_MANIFEST.md` own data provenance and source inventory.
- `DATA/FOUNDATION_REFERENCE_MANIFEST.csv` is the active integrity index joining current model authority to tracked reference artifacts or explicit external hashed dependencies. It does not replace semantic authority in MODEL/DATA files.

Before a normal task starts and before terminal `COMPLETE`, the foundation index must pass `tools/foundation_integrity_audit.py`. A missing current artifact, frozen hash drift, mixed current generation, active machine-local path, or un-hashed external dependency fails closed.

## Folder Map

- `CENTRAL/` contains active authority and concise current recovery aids only; dispatch controls live only on `gpt-dispatch`.
- `DATA/` contains data catalogs, source manifests, working data areas, and local-only/bootstrap provenance references.
- `MODEL/` contains current model/module contracts and future model version files.
- `RESULTS/` contains compact reports, completed audit evidence, and job outputs.
- `CODE/` contains implementation.
- `tests/` contains verification.
- `SKILLS/` contains repo-local skills after explicit inheritance audit.
- `tools/` contains repository-operational tooling only, including PGT/Codex communication, ownership-audit helpers, and foundation-integrity validation. Model/research runners live with their modules under `CODE/`.
- `HISTORY/` contains archived decisions, execution streams, legacy ingress records, and backups. `HISTORY/backup/` contains checkpoint and rollback snapshots.

## Local Tooling

- `do job` is the sole manual execution path: validate a READY transaction from `origin/gpt-dispatch`, publish its durable `RUNNING` lock, then execute it.
- A RUNNING task is `ACTIVE` only while the executor is continuing in the current control flow. It must not intentionally return a progress-only response while ACTIVE.
- Awaiting a user decision/input requires `executor_status: PENDING` with the exact request recorded first. A recoverable voluntary time/session boundary requires `INTERRUPTED` with a resumable note recorded first. `Continue` resumes either state to ACTIVE on the same lock without a second preflight.
- An involuntary hard termination cannot always publish an activity transition; the normal intentional path must therefore transition before yielding.
- Before the lock is acquired, preflight is read-only. A `STOP` result is reported, never repaired by the executor. Once locked, ordinary checks and task-owned changes continue until a genuine terminal publish.
- `tools/.runtime/codex/` is an ignored runtime-copy location retained for executor internals, not a watcher service.

## Bootstrap State

Bootstrap is complete. Active project truth lives in the formal authority files above; archived bootstrap inputs are provenance only. Historical local paths inside cold evidence may be preserved for provenance, but they must never be presented as current repo-contained dependencies; the foundation manifest must classify current external dependencies explicitly by retained hash.
