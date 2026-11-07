# TW Stock

## Active recovery after the cutover

Read README, CENTRAL/CURRENT_STATUS, main's CENTRAL/CODEX_INPUT and
CENTRAL/CODEX_JOB_STATE, then RESULTS/<task_id>/TASK.md. Read the exact owner
or evidence needed. Run tools/dispatch.py transaction status for the current
main SHA and both control blobs. Use transaction admit for the native Writer
entry once the task is published and the checkout is synced.
The old gpt-dispatch instructions below cover the bound cutover and history.
Job, SPEC, ROADMAP, PIT, G defense and model authority remain with the 002
owners. Job 5's administrative cancellation and unfinished research are
recorded in its original control-branch history.

## Start Here

Read order for normal recovery:

1. `README.md`
2. `CENTRAL/CURRENT_STATUS.md`
3. the active `origin/gpt-dispatch` control pair, when a task is active
4. only the exact authority or evidence pointers needed for that task

For dispatch creation, modification, repair, resume or readiness validation,
`CENTRAL/DISPATCH_CONTRACT.md` is a mandatory exact pointer in step 4.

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
- `CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json` owns durable research conclusions, exact evidence and allowed conditions for reopening them; task batons inherit applicable conclusions.
- `CENTRAL/WORKSPACE_POLICY.md` owns workflow, Git, backup, audit, cleanup, and operational rules.
- `CENTRAL/DISPATCH_CONTRACT.md` owns READY construction, publication and prevention of dispatch preparation failures; read it for dispatch creation, modification, repair, resume or readiness validation.
- `CENTRAL/AI_RUNTIME_LEVELS.json` owns concrete runtime mappings for stable capability levels; `CENTRAL/SKILL_ROUTING_POLICY.json` is a checked machine projection of the workflow policy for deterministic skill/runtime/Jev routing; `CENTRAL/ARCHITECTURE_REVIEW_STATE.json` owns deferred review cadence; `CENTRAL/ACTIVE_JOB_CONTRACT.json` owns only the thin active Job pointer/runtime; the effective Decision Envelope composes SPEC, active ROADMAP Job, MAINLINE_AUTHORIZATION, the thin pointer and task delta.
- `MODEL/ARCHITECTURE.md` owns active model architecture, functional Module boundaries, interactions, and Architecture Version.
- `MODEL/LATEST_MODEL.md` is the sole current Module Version composition owner.
- `DATA/DATA_CATALOG.md` and `DATA/SOURCE_MANIFEST.md` own data provenance and source inventory.
- `DATA/PROJECT_DATA_TRUST_POLICY.md` owns which source evidence is admissible for exploratory, formal and paper or LIVE use.
- Managed Module Version snapshots declare their data requirements through `MODULE_VERSION.json` `reference_dependencies`; DATA catalog, source manifest, and trust policy own the underlying facts.

## Folder Map

- `CENTRAL/` contains active authority and concise current recovery aids only; dispatch controls live only on `gpt-dispatch`.
- `DATA/` contains data catalogs, source manifests, canonical raw/derived data, and local-only bootstrap archives; derived audit matrices are evidence, not parallel policy.
- `MODEL/` contains `ARCHITECTURE.md`, the active `LATEST_MODEL.md` composition, complete functional Module Version snapshots under `modules/`, and legacy detail/pins that are non-authoritative for current Version selection.
- `RESULTS/` contains compact reports, completed audit evidence, and job outputs.
- Ordinary research Candidates have one lightweight definition/evidence/disposition record in their task evidence. Promoted/material model events retain complete Module Version transactions; `MODEL/LATEST_MODEL.md` alone owns current composition.
- `CODE/` contains implementation.
- `tests/` contains verification.
- `SKILLS/` contains repo-local skills after explicit inheritance audit.
- `tools/` contains repository-operational tooling only, including PGT/Codex communication and ownership-audit helpers. Model/research runners live with their modules under `CODE/`.
- `HISTORY/` contains archived decisions, execution streams, legacy ingress records, and backups. `HISTORY/backup/` contains checkpoint and rollback snapshots.
- `docs/` contains non-authoritative implementation planning notes and project documentation; a dated plan may preserve superseded context but cannot direct current work.

## Local Tooling

- `do job` is the manual execution path: validate a READY transaction from `origin/gpt-dispatch`, publish its durable `RUNNING` lock, then execute it. The primary Dot continuity supervisor may initiate the same path; it does not own a second controller or durable truth.
- `do job` resumes an already-owned RUNNING task through the same-lock activity path. `CENTRAL/WORKSPACE_POLICY.md` owns ACTIVE/PENDING/INTERRUPTED and terminal semantics; `CENTRAL/DISPATCH_CONTRACT.md` owns control construction and recovery. Follow those owners rather than reconstructing a second lifecycle here.
- Before the lock is acquired, preflight is read-only. A `STOP` result is reported, never repaired by the executor. Once locked, ordinary checks and task-owned changes continue until a genuine terminal publish.
- Unit/Milestone/Terminal invocation and reserved decisions belong to `CENTRAL/WORKSPACE_POLICY.md`; Planner and selected Skills own their procedure. Task terminal status, Job completion and exact CI/ACK remain separate facts.
- `tools/.runtime/codex/` is an ignored runtime-copy location retained for executor internals, not a watcher service.
- After acquisition, `SKILLS/execution-planner/SKILL.md` owns the single published task plan, bounded units and validation receipts. Resume that ledger; completed research is cold evidence and is not replayed to recover activity.
- Runtime proof uses the native thread index and its current journal, with strict identity and checkout checks. Historical matching filenames, queue delivery and profile labels do not establish a live executor or writer ownership.

## Bootstrap State

Bootstrap is complete. Active project truth lives in the formal authority files above; archived bootstrap inputs are provenance only.
