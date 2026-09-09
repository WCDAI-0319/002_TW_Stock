status: READY
task_id: CODEX_CONTROL_LAYER_SINGLE_INBOX_REPAIR_20260909
input_path: CENTRAL/CODEX_INPUT.md
input_hash_or_blob: dc7e130358272ecde4c9b84fd864c5c23dfaa352
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Job State

Status: `CONTROL_LAYER_REPAIR_DISPATCHED__USER_AUTHORIZED`

## Task

`CODEX_CONTROL_LAYER_SINGLE_INBOX_REPAIR_20260909`

## Scope

Repair/simplify the Codex dispatch architecture only.

Required target:

- one manual inbox: `CENTRAL/CODEX_INPUT.md`
- one matching transaction state: `CENTRAL/CODEX_JOB_STATE.md`
- remove legacy `CENTRAL/CODEX_INPUT_CONFIRM.md`
- remove legacy `CENTRAL/CODEX_INPUT_AUTO.md`
- remove CONFIRM/AUTO/auto-authorization watcher branches
- align `CENTRAL/WORKSPACE_POLICY.md`
- preserve backup/check-and-push discipline

## Hard Stop

Do not execute Job 1. Do not start Job 2. Do not modify model/data/result content. Stop after the control-layer repair is verified and pushed.
