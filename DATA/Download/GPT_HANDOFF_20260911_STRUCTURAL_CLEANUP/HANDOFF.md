# Job40 Structural Cleanup

Task: `GOV-STRUCTURAL-CLEANUP-20260911-40`
Main base: `27f4ab68ca8d38c20e9100ad82b7ab456b88947c`

## Starting facts

- Job39 terminal finalizer is COMPLETE; use it for this job's terminal state.
- Job37 is `HOLD` under `FREE_ONLY`; do not re-arm or research its sources here.
- Remote branches currently include `main`, `gpt-dispatch`, `audit/monster50-active-suppression`, `do-not-use`, `job1-completion-20260909`, `job1-input-backup-marker`, `mistake-branch-4` through `mistake-branch-8`, `unused-ignore`, plus any stray branch present at execution time. The desired long-term branch set is `main` + `gpt-dispatch` only.
- Tracked `DATA/` currently contains `DATA_CATALOG.md`, `SOURCE_MANIFEST.md`, `REQUESTS/`, `derived/`, `evidence/`. Local ignored lanes may additionally include `raw/`, `cleaned/`, `Initials/`, `raw_backup/`, and old `Download/` residues.
- `docs/` currently contains only the Monster50 historical plan.
- `.codex-watcher/` is retired as a service but still used as runtime scratch by tooling.

## Execute as one consolidated cleanup

1. **Preflight first.** Do not mutate main before `EXECUTE`. Use backup skill before structural mutation.
2. **Branch retirement.** Audit every branch other than `main`/`gpt-dispatch` against current main and relevant history. For each branch, inventory unique commits/files. Preserve any materially unique evidence/content under `HISTORY/branch_retirement/<branch-safe-name>/` with original commit SHAs and disposition before deletion. If unique content is provably obsolete/mistake-only, record that disposition instead of copying junk. After preservation, delete safe stale local/remote branches. Do not use branches as backups. If any branch cannot be safely retired, finish all independent cleanup and report the exact remaining branch/blocker.
3. **DATA normalization.** Target active semantics are `DATA/raw/`, `DATA/cleaned/`, `DATA/derived/`, `DATA/DATA_CATALOG.md`, `DATA/SOURCE_MANIFEST.md`; raw/cleaned remain local ignored lanes when empty/untracked. Move tracked `DATA/REQUESTS/**` to `HISTORY/requests/**`; move tracked `DATA/evidence/**` to `HISTORY/ingress/**`; repair all live references/catalog entries. Main must have no tracked `DATA/Download/**` or `TEMPORARY/**`.
4. **Local-only DATA cleanup if paths exist.** For old local `DATA/Download/**`, prove each item is consumed/archived or preserve unique content before removal. Relocate local `DATA/Initials/**` to an ignored historical bootstrap location such as `HISTORY/bootstrap_inputs/**`, preserving inventory/hash/provenance. Relocate `DATA/raw_backup/**` to ignored `HISTORY/backup/local_raw/**` only after before/after file-count/byte/hash verification. Keep the official Job34 cache under `DATA/raw/tw_g/acquisition_breaker_20260911/` intact and usable. Never Git-track large raw bytes.
5. **Runtime relocation.** Move generated runtime semantics from `.codex-watcher/` to `tools/.runtime/codex/`; update `do_job_preflight.ps1`, documentation, tests, `.gitignore`, and every active reference. Remove obsolete local `.codex-watcher/` runtime after migration. No watcher service may be reintroduced.
6. **Docs retirement.** Preserve the unique Monster50 plan under `HISTORY/plans/` and remove the empty `docs/` hierarchy. Repair references.
7. **Tools audit.** Keep operational tools that are referenced/required (`do_job_preflight`, `ack_dispatch`, `finalize_dispatch`, write-scope/ownership helpers, etc.). Delete only tools proven dead by reference/search/tests. No gratuitous refactor.
8. **Governance/reference reconciliation.** Update README/WORKSPACE_POLICY/AGENTS/ownership audit/HANDOFF/CURRENT_STATUS only as required by the new paths. Mainline research truth remains Job34 blocked; Job37 remains FREE_ONLY HOLD. Governance status should reflect this cleanup when complete.
9. **Verification.** Run targeted governance/tool tests, full repo tests, `git diff --check`, ownership/rule/workspace audits, stale-path grep, and remote branch verification. Verify no large ignored data became tracked.
10. **Terminal finalization.** Produce one durable result. Use `tools/finalize_dispatch.ps1`; do not print `COMPLETE`/`BLOCKED` before main push, dispatch ACK, and remote verification succeed.

## COMPLETE criteria

- Remote branch set is exactly `main` + `gpt-dispatch`.
- No material unique evidence was lost; retirement manifest/history names original branch SHAs where applicable.
- Tracked DATA has no `REQUESTS`, `evidence`, `Download`, `Initials`, or `raw_backup` structural lanes; historical content is under HISTORY and active raw/cleaned semantics remain documented/ignored.
- No active `.codex-watcher` path/reference remains; runtime uses `tools/.runtime/codex/` and is ignored.
- `docs/` is retired after plan archival; tools are audited.
- Job34 cache and Job37 HOLD remain intact; no model/research truth changed.
- Tests/audits/diff checks pass and terminal state is remotely verified.

If any irreducible blocker remains, finish all safe independent cleanup first, commit one consolidated BLOCKED result naming exact residual branch/path and recovery action, then finalize through the terminal finalizer.
