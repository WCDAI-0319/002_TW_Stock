# Codex Runtime Upgrade — GPT-6 Astra + High

status: USER_AUTHORIZED_BOUNDED_RUNTIME_UPGRADE
task_id: GOV-CODEX-RUNTIME-UPGRADE-GPT6-ASTRA-20260925
execution_scope: TASK
mainline_job: JOB3
uses_2026_outcomes: false

## Goal

Configure future Codex sessions for this TW_Stock project to use GPT-6 Astra with High reasoning effort when the installed Codex runtime and current account allow it.

This is an execution-environment upgrade only. It does NOT modify:
- strategy/model logic;
- Job1/Job2 frozen history;
- terminal Job3 Rescue or T86 conclusions;
- data/PIT contracts;
- backtests;
- Job4 authorization.

Deferred prompt/skill/README/AGENTS/governance slimming is intentionally OUT OF SCOPE.

## Required order

### R0 — Runtime discovery

Inspect the installed Codex runtime:
- Codex CLI/app version;
- exact local help/config/model-selection mechanism;
- exact supported model identifier for GPT-6 Astra;
- exact supported reasoning-effort syntax/value for High;
- whether project-scoped model config is supported.

Do not assume config paths or field names from memory when the installed runtime can report them.

### R1 — Scope decision

Prefer, in order:
1. project-scoped Codex config if natively supported;
2. otherwise the narrowest supported user-level Codex config.

If only user-level config exists, explicitly record that the setting may affect other Codex projects.

Do not create an unsupported project config merely to reduce scope.

### R2 — External config backup

Before changing any existing external Codex configuration:
- create a timestamped backup beside or outside the original config;
- record original path and backup path in the terminal report;
- preserve unrelated settings byte-for-byte where practical;
- never print/copy auth tokens, API keys, credentials, or secret fields into repo evidence.

Do not commit external config or backup into TW_Stock.

### R3 — Configure

Set only:
- model = the runtime's exact GPT-6 Astra identifier, expected `gpt-6-astra` if confirmed;
- reasoning effort = High using the runtime's exact supported syntax.

Do not silently modify unrelated agent defaults, permissions, sandboxing, approval policy, MCP, auth, or tool settings.

Do not silently fall back to GPT-6 Sol / GPT-5.6 Sol / another model.

### R4 — Verify

Use non-destructive local introspection or equivalent supported command to verify:
- effective future-session model resolves to GPT-6 Astra;
- effective reasoning effort resolves to High;
- no secrets were exposed;
- TW_Stock worktree remains clean except task-owned canonical evidence.

If a newly launched future-session smoke check is the only reliable verification path, use the smallest non-mutating check available.

### R5 — Terminal evidence

Create:
RESULTS/CODEX_RUNTIME_MODEL_UPGRADE_GPT6_ASTRA_20260925.md

Terminal conclusion must be exactly one:
- CODEX_GPT6_ASTRA_HIGH_CONFIGURED
- CODEX_GPT6_ASTRA_BLOCKED

For BLOCKED, report the exact reason and detected available model/config mechanism. Do not choose a fallback without a new user decision.

Synchronize CENTRAL/CURRENT_STATUS.md and terminalize this TASK.

## Boundaries

- Do not perform broad documentation/skill/prompt/governance slimming.
- Do not alter strategy or model research.
- Do not start Job4.
- Do not inspect/use 2026 strategy outcomes.
- Do not expose credentials.
