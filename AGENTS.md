# Agent Operating Contract

## Authority Precedence

1. Current explicit user instruction
2. Active repository authority files
3. Verified evidence and source manifests
4. Historical logs, backups, and bootstrap archives

## Required Recovery

Use the read order in `README.md`. Keep recovery minimal and task-scoped.

## Protected Rules

- Do not treat `DATA/Initials/`, `PROJECT_GOVERNANCE_STANDARD.md`, `PROJECT_MISSION_DIRECTIVE.md`, or original `Initial_Files/` as daily authority after bootstrap archival.
- Do not promote releases, alter global governance, or change authority ownership without explicit user approval unless a formal authority file delegates that decision.
- Verify relevant evidence before claiming work is complete, migrated, audited, backed up, pushed, or passing.

Workflow details are owned by `CENTRAL/WORKSPACE_POLICY.md`.

## Local Tooling

`start_watcher_sync.bat` and `tools/watch_codex_input.ps1` are approved PGT/Codex communication tools. Treat `.codex-watcher/` as generated local runtime state.

For an applicable repository skill, follow the Skill-First Dispatch Contract in `CENTRAL/WORKSPACE_POLICY.md`; dispatch defines the task and the skill defines the procedure.
