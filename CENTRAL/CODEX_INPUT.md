status: READY
watcher_execution: MANUAL
task_id: CODEX_CONTROL_LAYER_SINGLE_INBOX_REPAIR_20260909
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input — Repair Dispatch Mode Only

## Single Task

`CODEX_CONTROL_LAYER_SINGLE_INBOX_REPAIR_20260909`

This task supersedes the previous active Job 1 dispatch for now. **Do not execute Job 1.** The only purpose of this task is to repair and simplify the Codex dispatch/control architecture so the next Job 1 dispatch can be issued cleanly.

## Hard Scope

You may modify only the control-layer files required for this repair:

- `CENTRAL/CODEX_INPUT.md` — only for final task state after this repair
- `CENTRAL/CODEX_JOB_STATE.md`
- `CENTRAL/CODEX_INPUT_CONFIRM.md` — remove legacy file
- `CENTRAL/CODEX_INPUT_AUTO.md` — remove legacy file
- `CENTRAL/WORKSPACE_POLICY.md`
- `tools/watch_codex_input.ps1`
- `start_watcher_sync.bat` only if required for compatibility with the simplified watcher
- `HISTORY/backup/<timestamp>/...` and `HISTORY/backup/backup_history.md` as required by existing backup policy

Do not modify `CODE/`, `MODEL/`, `DATA/`, `RESULTS/`, `HANDOFF.md`, `README.md`, `AGENTS.md`, `CENTRAL/SPEC.md`, `CENTRAL/ROADMAP.md`, `CENTRAL/CURRENT_STATUS.md`, model/data truth, Job 1 results, Job 2, or any 2026 strategy material.

Run One remains read only.

## Read Order

1. `README.md`
2. `AGENTS.md`
3. `CENTRAL/WORKSPACE_POLICY.md`
4. `tools/watch_codex_input.ps1`
5. `start_watcher_sync.bat`
6. `CENTRAL/CODEX_JOB_STATE.md`
7. `CENTRAL/CODEX_INPUT_CONFIRM.md`
8. `CENTRAL/CODEX_INPUT_AUTO.md`
9. Search only exact live references to `CODEX_INPUT_CONFIRM`, `CODEX_INPUT_AUTO`, `CONFIRM`, `AUTO`, and `auto_authorized_by_user` outside `HISTORY/`.

Do not broadly rescan the repo.

# 1. Backup Gate

Before changing any workflow/governance/control file, follow the existing repo backup policy.

Create a timestamped backup under `HISTORY/backup/` preserving the original relative paths of every file that will be affected. Create/update `backup.md` and `HISTORY/backup/backup_history.md` as required by the existing backup contract.

The backup is evidence only and must not become active authority.

# 2. Target Architecture

After this repair, the active dispatch architecture must be exactly:

```text
start_watcher_sync.bat
tools/watch_codex_input.ps1
CENTRAL/CODEX_INPUT.md        # only human-readable/manual dispatch inbox
CENTRAL/CODEX_JOB_STATE.md    # matching transaction state
```

Legacy active files must not exist:

- `CENTRAL/CODEX_INPUT_CONFIRM.md`
- `CENTRAL/CODEX_INPUT_AUTO.md`

There must be no active `CONFIRM` mode, `AUTO` mode, or `auto_authorized_by_user` path.

Historical copies under `HISTORY/` are allowed and must remain provenance only.

# 3. Watcher Semantics

Simplify `tools/watch_codex_input.ps1` to a **single manual inbox / sync-only architecture**.

Required behavior:

1. Watch only `CENTRAL/CODEX_INPUT.md`.
2. `watcher_execution` must be `MANUAL` for the active inbox.
3. Supported statuses:
   - executable: `READY`
   - non-executable: `IDLE`, `DONE`, `BLOCKED`, `SUPERSEDED`
4. A `READY` inbox requires:
   - non-empty, non-`IDLE` `task_id`
   - exact `target_repo`
   - exact `target_branch`
5. A `READY` inbox is executable/syncable only when `CENTRAL/CODEX_JOB_STATE.md` also has:
   - `status: READY`
   - same `task_id`
   - `input_path: CENTRAL/CODEX_INPUT.md`
   - `input_hash_or_blob` exactly equal to the current remote blob of `CENTRAL/CODEX_INPUT.md`
   - matching repo/branch when present
6. Preserve dirty-working-tree protection before pull/sync.
7. Preserve `git fetch` and `git pull --ff-only` discipline.
8. Preserve preview/log/state tracking under `.codex-watcher/`.
9. Preserve `-Once` and `-DryRun` behavior where useful.
10. The watcher must **not auto-launch Codex** and must not ask for local `YES`. Its role is to sync/validate the manual dispatch and tell the operator to open Codex / execute the task manually.
11. `start_watcher_sync.bat` must continue to provide the simple user entrypoint. Keep its behavior compatible with the simplified sync-only watcher; avoid unnecessary rename/churn.
12. Remove obsolete multi-inbox loops, CONFIRM/AUTO branches, Codex executable resolution/launch logic, and auto-authorization handling if no longer needed.

Prefer the smallest clean implementation over preserving dead compatibility code.

# 4. Governance Alignment

Update `CENTRAL/WORKSPACE_POLICY.md` only as necessary so current authority cannot recreate the legacy three-inbox architecture.

The authoritative control-layer statement should be concise:

- `CENTRAL/CODEX_INPUT.md` is the single human-readable/manual dispatch inbox.
- `CENTRAL/CODEX_JOB_STATE.md` is the matching machine transaction state.
- `CODEX_INPUT_CONFIRM.md`, `CODEX_INPUT_AUTO.md`, CONFIRM mode, AUTO mode, and auto-authorization are legacy/superseded and not active architecture.
- Git history / backups are provenance, not current dispatch authority.

Also preserve the existing project execution boundary: ChatGPT/PGT is dispatcher/orchestrator; actual repo implementation work is performed by Codex/local executor. Do not duplicate equivalent rules if already authoritative; normalize rather than stack conflicting text.

# 5. Live Reference Cleanup

Search exact live references outside `HISTORY/` to:

- `CODEX_INPUT_CONFIRM.md`
- `CODEX_INPUT_AUTO.md`
- `CONFIRM`
- `AUTO`
- `auto_authorized_by_user`

Update only references that would recreate or depend on the obsolete architecture. Do not rewrite unrelated documentation.

# 6. Verification

Before completion, prove all of the following:

1. `CENTRAL/CODEX_INPUT_CONFIRM.md` does not exist in active repo paths.
2. `CENTRAL/CODEX_INPUT_AUTO.md` does not exist in active repo paths.
3. `tools/watch_codex_input.ps1` watches only `CENTRAL/CODEX_INPUT.md`.
4. No active CONFIRM/AUTO/auto-authorization execution branch remains.
5. PowerShell parser reports zero syntax errors for `tools/watch_codex_input.ps1`.
6. `start_watcher_sync.bat` still invokes the watcher successfully under the new interface.
7. Exact live-reference search outside `HISTORY/` shows no stale dependency on the removed inboxes/modes, except explanatory governance text explicitly marking them legacy/superseded.
8. No Job 1/Job 2/model/data/result file was changed.
9. Run One was not modified.

If practical, run the watcher in a non-destructive dry-run/once path. Do not launch Codex recursively from inside this task.

# 7. Completion State

After verification:

1. Run the repo's normal relevant checks for this workflow change.
2. Commit/push the repair through the normal `check and push` discipline.
3. In the same final checkpoint, set `CENTRAL/CODEX_INPUT.md` to a non-executable completed state (`DONE` or `IDLE`) and update `CENTRAL/CODEX_JOB_STATE.md` so its `input_hash_or_blob` matches the final inbox blob exactly.
4. Ensure no active task remains after this repair.
5. Stop. **Do not dispatch or execute Job 1.**

## Final Output

Report only:

- dispatch-mode repair result
- files changed/deleted
- verification result
- final `CODEX_INPUT` / `CODEX_JOB_STATE` status
- pushed commit identifier

Do not start any next job.
