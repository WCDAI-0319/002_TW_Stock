# Backup Record

Timestamp: 2026-09-09T23:00:27+08:00

## Purpose

Authorized simplification of the Codex dispatch control layer before any new Job 1 dispatch. This checkpoint preserves the legacy three-inbox watcher architecture so it can be restored exactly if needed.

## Scope

| Original path | Intended change |
|---|---|
| `CENTRAL/CODEX_INPUT.md` | Reset to non-executable IDLE single-inbox state; no Job 1 dispatch |
| `CENTRAL/CODEX_JOB_STATE.md` | Reset to matching IDLE transaction state |
| `CENTRAL/CODEX_INPUT_CONFIRM.md` | Remove legacy CONFIRM inbox |
| `CENTRAL/CODEX_INPUT_AUTO.md` | Remove legacy AUTO inbox |
| `tools/watch_codex_input.ps1` | Remove CONFIRM/AUTO modes and multi-inbox polling; keep single MANUAL inbox + job-state transaction |
| `CENTRAL/WORKSPACE_POLICY.md` | Make the single-inbox architecture authoritative so legacy inboxes are not recreated |

## Guardrails

- This change does not dispatch Job 1.
- This change does not run model research or backtests.
- Job 2 remains unauthorized.
- 2026 strategy outcomes remain sealed.
- Run One remains read only.

## Backup Mapping

Exact pre-change copies are stored below this directory using their original relative paths:

- `CENTRAL/CODEX_INPUT.md`
- `CENTRAL/CODEX_JOB_STATE.md`
- `CENTRAL/CODEX_INPUT_CONFIRM.md`
- `CENTRAL/CODEX_INPUT_AUTO.md`
- `CENTRAL/WORKSPACE_POLICY.md`
- `tools/watch_codex_input.ps1`
