# GOV75R — Matt Pocock Skills Global Installation

**Task:** `GOV75R-INSTALL-MATT-POCOCK-SKILLS-20260919`
**Terminal status:** `GOV75R_MATT_POCOCK_SKILLS_INSTALL_COMPLETE`
**Scope:** global Codex skill installation/audit only; this file is an audit record, not the owner of the installed skills.

## Source and installation

- Upstream: `mattpocock/skills` at immutable commit `c55ee46073ed923f86ce59a5eb3b6d895095d1b7`.
- Published CLI inspected: `skills` npm package `1.7.0` (the upstream README documents `npx skills@latest add mattpocock/skills` for Codex and other agents).
- The normal `npx` executable is not installed on this machine. The bundled `pnpm dlx skills@latest --help` retry failed certificate verification against the npm registry; TLS verification was not weakened.
- Installed with Codex's documented GitHub skill installer equivalent, pinned to the upstream commit and using its global default destination: `C:\Users\User\.codex\skills`.
- No copy was made under this repository. The repository-local `SKILLS/**` tree was unchanged.

## Installed stable set

All 29 upstream `skills/engineering`, `skills/productivity`, and `skills/misc` skill directories outside `skills/in-progress` were installed. The installed `SKILL.md` hash for every directory matches the pinned upstream source.

`ask-matt`, `code-review`, `codebase-design`, `diagnosing-bugs`, `domain-modeling`, `git-guardrails-claude-code`, `grill-me`, `grill-with-docs`, `grilling`, `handoff`, `implement`, `improve-codebase-architecture`, `migrate-to-shoehorn`, `prototype`, `research`, `resolving-merge-conflicts`, `scaffold-exercises`, `setup-matt-pocock-skills`, `setup-pre-commit`, `tdd`, `teach`, `to-questionnaire`, `to-spec`, `to-tickets`, `triage`, `wait-what`, `wayfinder`, `wizard`, `writing-for-agents`.

The required minimum list is present: `setup-matt-pocock-skills`, `grill-me`, `grilling`, `grill-with-docs`, `to-spec`, `to-tickets`, `implement`, `tdd`, `code-review`, `improve-codebase-architecture`, and `diagnosing-bugs`.

## Discovery and exclusions

- Codex's configured global skill root is `C:\Users\User\.codex\skills`; it is the same discovery root already used for globally installed skills. Each required installed `SKILL.md` was read successfully from that root.
- No source directory under `skills/in-progress` was installed: `claude-handoff`, `implement-spec`, `loop-me`, `pr`, `retro`, `setup-ts-deep-modules`, `writing-beats`, `writing-fragments`, or `writing-shape`.
- Upstream `skills/deprecated` at the pinned commit contains only a README and no installable `SKILL.md`; no deprecated skill was installed.
- `setup-matt-pocock-skills` was read to validate discovery but not executed. It is an interactive per-repository configuration flow that proposes `AGENTS.md`/`CLAUDE.md` and `docs/agents/**` changes; executing it would exceed this installation-only task and could alter TW_Stock governance.

## Repository boundary and verification

- `git diff -- SKILLS` and `git diff --cached -- SKILLS`: empty.
- No model, data, research, source, dispatch protocol, authority ownership, or 2026 outcome was changed.
- Repository ownership audit: `PASS` with no violations.
- Terminal-evidence/current-status validation: `PASS`; focused terminal-workflow and dispatch-write-scope tests: 10/10 `OK`; `git diff --check`: clean.
- Workspace hygiene found only the expected result record, terminal current-status synchronization, and its scoped pre-change backup/manifest/index. The result is correctly placed as completed evidence and is not active authority.

## Result

`GOV75R_MATT_POCOCK_SKILLS_INSTALL_COMPLETE`
