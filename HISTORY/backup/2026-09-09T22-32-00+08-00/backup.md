# Backup Record

Timestamp: 2026-09-09T22:32:00+08:00

## Purpose

Simplify the Codex control layer before the next Job 1 dispatch. Remove legacy CONFIRM/AUTO inbox architecture and leave one inactive manual inbox plus one transaction state file.

## Preserved Before Mutation

- `CENTRAL/CODEX_INPUT.md`
- `CENTRAL/CODEX_JOB_STATE.md`
- `CENTRAL/CODEX_INPUT_CONFIRM.md`
- `CENTRAL/CODEX_INPUT_AUTO.md`
- `CENTRAL/WORKSPACE_POLICY.md`
- `tools/watch_codex_input.ps1`

Exact pre-change blobs are copied below this timestamped backup folder with original folder structure.

## Change Scope

| Target | Change |
|---|---|
| `CENTRAL/CODEX_INPUT.md` | Reset to non-executable IDLE; no Job 1 dispatch |
| `CENTRAL/CODEX_JOB_STATE.md` | Reset to IDLE transaction state |
| `CENTRAL/CODEX_INPUT_CONFIRM.md` | Delete legacy inbox |
| `CENTRAL/CODEX_INPUT_AUTO.md` | Delete legacy inbox |
| `CENTRAL/WORKSPACE_POLICY.md` | Make single manual inbox + transaction state the only supported control architecture |
| `tools/watch_codex_input.ps1` | Remove CONFIRM/AUTO modes, polling, validation, and auto authorization logic |

No Job 1 execution is authorized by this change. No Job 2 work. 2026 remains sealed.
