# Job40 Structural Cleanup

Task: `GOV-STRUCTURAL-CLEANUP-20260911-40`
Main base: `27f4ab68ca8d38c20e9100ad82b7ab456b88947c`

## Authority / boundaries
- Job39 terminal finalizer is COMPLETE; use it for final state.
- Job37 remains `HOLD` under `FREE_ONLY`; do not re-arm or research it here.
- No strategy/model/research-truth changes; no 2026, Job2, allocation, sizing, NAV, optimization, performance, or release.
- Preserve Job34 official raw cache and never Git-track large raw bytes.

## Execute
1. Preflight first; no main mutation before `EXECUTE`. Use backup skill before structural mutation.
2. Branches: audit every branch except `main`/`gpt-dispatch`; record unique commits/files and disposition under `HISTORY/branch_retirement/`. Preserve materially unique evidence before deleting stale local/remote branches. Desired remote set: exactly `main` + `gpt-dispatch`. If one branch cannot be retired safely, finish independent cleanup and report it.
3. DATA: active semantics are `DATA/raw/`, `DATA/cleaned/`, `DATA/derived/`, `DATA/DATA_CATALOG.md`, `DATA/SOURCE_MANIFEST.md`. Move tracked `DATA/REQUESTS/**` -> `HISTORY/requests/**`; `DATA/evidence/**` -> `HISTORY/ingress/**`; repair live references/catalogs. Main must have no tracked `DATA/Download/**` or `TEMPORARY/**`.
4. Local-only lanes if present: remove old `DATA/Download/**` only after proving consumed/archived or preserving unique content; relocate `DATA/Initials/**` -> ignored `HISTORY/bootstrap_inputs/**`; relocate `DATA/raw_backup/**` -> ignored `HISTORY/backup/local_raw/**` after count/byte/hash verification. Keep `DATA/raw/tw_g/acquisition_breaker_20260911/` intact.
5. Runtime: move `.codex-watcher/` semantics -> `tools/.runtime/codex/`; update preflight/docs/tests/.gitignore/references; remove obsolete local runtime; no watcher service.
6. Docs: preserve the sole Monster50 historical plan under `HISTORY/plans/`, remove obsolete `docs/` hierarchy, repair references.
7. Tools: keep referenced operational tools including preflight/ack/finalize/write-scope/ownership helpers; delete only proven dead tools. No gratuitous refactor.
8. Reconcile README/WORKSPACE_POLICY/AGENTS/HANDOFF/CURRENT_STATUS/ownership audit only as required. Job34 remains blocked research truth; Job37 remains FREE_ONLY HOLD.
9. Verify targeted governance/tool tests, full tests, `git diff --check`, ownership/rule/workspace audits, stale-path grep, remote branches, and no large ignored data tracked.
10. Produce one durable result and finish through `tools/finalize_dispatch.ps1`; do not print `COMPLETE/BLOCKED` before remote main + dispatch verification.

## COMPLETE
- Remote branches exactly `main` + `gpt-dispatch`.
- No material unique evidence lost; branch retirement history records original SHAs/disposition.
- Tracked DATA has no `REQUESTS`, `evidence`, `Download`, `Initials`, `raw_backup` lanes.
- Runtime is `tools/.runtime/codex/`; no active `.codex-watcher` reference.
- `docs/` retired after plan archival; tools audited.
- Job34 cache + Job37 HOLD intact; tests/audits/diff checks pass.

If irreducibly blocked, finish all safe independent cleanup, write one consolidated BLOCKED result with exact residual branch/path and recovery action, then finalize through the terminal finalizer.
