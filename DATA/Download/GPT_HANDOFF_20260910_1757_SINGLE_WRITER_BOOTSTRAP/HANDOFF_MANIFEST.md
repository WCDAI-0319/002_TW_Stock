status: PROPOSED
handoff_id: GPT-HANDOFF-SINGLE-WRITER-BOOTSTRAP-20260910-1757
task_id: GOV-SINGLE-WRITER-DOWNLOAD-INTAKE-20260910-17
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
created_by: GPT
created_at: 2026-09-10T17:57:00+08:00
authority: NON_CANONICAL_INGRESS

# Handoff Manifest

This package is a GPT proposal/dispatch payload, not repository authority. It exists only to bootstrap the final transition from dual-writer behavior to the single-writer workflow.

## Package files

- `HANDOFF_MANIFEST.md` — this manifest.
- `WORKFLOW_CHANGE_SPEC.md` — complete design, implementation contract, tests, migration rules, and final Rule Audit gate.
- `ACCEPTANCE_MATRIX.md` — compact acceptance checklist.

## Bootstrap note

Current `tools/do_job_preflight.ps1` cannot execute from a Download-only handoff because it still requires `CENTRAL/CODEX_INPUT.md` and `CENTRAL/CODEX_JOB_STATE.md` to be READY before execution.

Therefore this transaction is the LAST permitted bootstrap using the old remote READY mechanism. The matching canonical READY records exist only to let the current `do job` reach this migration task.

After this task passes:

- GPT/PGT remote writes are restricted by project contract to `DATA/Download/**` only.
- GPT may read the formal repo but may not directly write canonical/governance/model/code/result/control paths.
- `CENTRAL/CODEX_INPUT.md` and `CENTRAL/CODEX_JOB_STATE.md` are materialized by Codex/local intake, not by GPT.
- Codex/local executor is the sole canonical repository writer.
- Future user operation remains: GPT prepares handoff -> user opens Codex -> `do job`.

## Required disposition

Codex must ingest every file in this package, record its disposition, materialize the approved workflow contract into canonical repo files, then delete this package from `DATA/Download/` before final checkpoint/push.

No substantive package content may disappear solely because the transient Download copy is deleted.
