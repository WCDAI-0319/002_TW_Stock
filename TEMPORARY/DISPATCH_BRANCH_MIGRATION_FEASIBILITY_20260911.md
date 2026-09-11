status: FEASIBLE
scope: GOV-DISPATCH-BRANCH-MIGRATION-20260911-33
checked_at: 2026-09-11

# Dispatch Branch Migration Feasibility

- `main` exists and current control/preflight/watcher/test surfaces are present.
- `gpt-dispatch` exists and was created from current `main`.
- Migration depends only on local Git, PowerShell, Python tests, and existing repository skills; no external research/data source is required.
- Codex/local executor can mutate `main`, run tests, create backups, and push both `main` and `gpt-dispatch`.
- The first migration cannot use the old `do job` path because it still reads dispatch from `main`; one explicit bootstrap execution from `origin/gpt-dispatch` is required.
- Acceptance is reachable: remote dispatch can be read with `git show`/temporary runtime files without merging the dispatch branch into `main`.

Verdict: FEASIBLE. It is valid to create the migration dispatch now; feasibility is complete before READY and is not executor work.
