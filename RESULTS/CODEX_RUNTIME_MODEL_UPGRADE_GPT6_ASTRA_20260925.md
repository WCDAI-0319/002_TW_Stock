# Codex project runtime upgrade

task_id: GOV-CODEX-RUNTIME-UPGRADE-GPT6-ASTRA-20260925
status: COMPLETE
conclusion: CODEX_GPT6_ASTRA_HIGH_CONFIGURED
terminal_status_sync_token: CODEXASTRA

## Configuration and scope

Created native project configuration `.codex/config.toml` containing only:

```toml
model = "gpt-6-astra"
model_reasoning_effort = "high"
```

This config did not exist before the task. No external user config, credentials,
trust, sandbox, approval, source, strategy, backtest or frozen evidence was changed.
Job3 Rescue and T86 terminal conclusions remain unchanged; Job4 is not authorized
and 2026 strategy outcomes were not read.

## Native runtime verification

- Installed CLI: `codex-cli 0.155.0-alpha.9.2`.
- Executable: `C:\Users\User\AppData\Local\OpenAI\Codex\bin\247581e40ee272fb\codex.exe`.
- Live `codex debug models` catalog and app-server `model/list` both list
  `gpt-6-astra`; supported reasoning efforts include `high`.
- Before change, app-server `config/read` for the repository cwd resolved
  `gpt-6-astra` / `medium` from the user configuration.
- After change, the same native request resolved `gpt-6-astra` / `high`.
  Both field origins identify the project layer at
  `C:\Users\User\Desktop\OPEN_AI\TW_Stock\.codex`, with `disabledReason: null`.
- Project-layer version:
  `sha256:f4277d1c81966bb1f238ccfd2309fe0e29dc3c800e125ca606d814b9a659531d`.
- No fallback or inference request was used. Effective-config introspection
  verifies the task's future-session default, not a completed model inference.
  Explicit session/CLI overrides or existing thread choices can supersede defaults;
  this task does not claim to switch an already-running conversation.

## Preservation and rollback

External `C:\Users\User\.codex\config.toml` was not modified. Its before-change
SHA256 is `459871019A46425316C64BEF1BC045AC8999FA7C60F27EF3DFB9D2F5AE6153B9`;
the post-change check matched exactly. No external backup is needed because no external
configuration was mutated, and none is committed here.

Pre-change authority copies and hashes are in
`HISTORY/backup/2026-09-25-astra-runtime-terminal/README.md`.
Rollback removes the newly created two-field project config and restores the
two backed-up authority files. Unrelated user settings remain untouched.

## Verification / publication gates

Local gates passed: exact two TOML fields, unchanged external config hash,
backup hashes, ownership audit (zero violations), terminal-evidence
validation and `git diff --check`. The normal finalizer must additionally verify
successful governance CI for the exact pushed main SHA before control-plane ACK.

Native project configuration and precedence are documented in the
[official configuration guide](https://learn.chatgpt.com/docs/config-file/config-basic).
Runtime observations above, rather than documentation alone, establish that this
installation loads the project layer and exposes Astra with High reasoning.
