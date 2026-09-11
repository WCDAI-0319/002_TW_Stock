# Job40 Structural Cleanup — Resume from durable checkpoint

Task: `GOV-STRUCTURAL-CLEANUP-20260911-40`
Main base: `e645211d6ff49fbef4589baabcf2d15457bba3c9`

## Starting truth
- Same Job40. Do not create Job41.
- Commit `e645211d...` already preserves the Job40 backup snapshot and branch-retirement record. Treat those as completed durable progress; do not recreate them and do not stop because they exist.
- Prior branch-retirement work removed the old stale branches; only `main`, `gpt-dispatch`, and stray `__do_not_create__` remained at last verification.
- `DATA/evidence/tw_g_gpt_handoff_20260910/**` is still tracked and is a live TW-G foundation input through `CODE/tw_g/run_historical_foundation.py`.
- Job34 research truth/raw cache remain unchanged. Job37 remains `HOLD` under `FREE_ONLY`.

## Execution rule
Ordinary checks, passing validations, and internal stage boundaries are not stop points. Continue automatically while work is safe and authorized. Stop only for a genuine irreducible blocker, required user approval, or unrecoverable error. If stopping, publish durable status/reason before terminal output whenever current tooling permits.

## Execute remaining Job40 work
1. Preflight against this main base; do not redo completed backup/branch-retirement work.
2. Reference-safe evidence migration: inventory/hash tracked `DATA/evidence/tw_g_gpt_handoff_20260910/**`; move byte-identically to `HISTORY/ingress/tw_g_gpt_handoff_20260910/**`; update `CODE/tw_g/run_historical_foundation.py` plus every active reference/catalog/test; preserve provenance and `EVIDENCE_MANIFEST.md`.
3. Prove migration safety with pre/post file count + SHA256 identity and relevant TW-G foundation/path/hash/determinism regressions. No formula/source-contract/model changes.
4. Finish original structural cleanup still outstanding: move tracked `DATA/REQUESTS/**` to `HISTORY/requests/**`; migrate runtime `.codex-watcher/` semantics to ignored `tools/.runtime/codex/`; archive the Monster50 historical plan under `HISTORY/plans/`; reconcile README/WORKSPACE_POLICY/AGENTS/HANDOFF/CURRENT_STATUS/catalog/ownership references; delete only tools proven dead.
5. Preserve ignored/local data safely. Keep official Job34 `DATA/raw/tw_g/acquisition_breaker_20260911/`; never Git-track large raw bytes.
6. Verify and delete stray `__do_not_create__` if it has no unique material. Desired remote branch set: exactly `main` + `gpt-dispatch`.
7. Run targeted governance/TW-G tests, full repo tests, ownership/rule/workspace audits, stale-path grep, `git diff --check`, remote branch verification, and large-data tracking check.
8. Write one durable Job40 result and finish through `tools/finalize_dispatch.ps1`. Do not print terminal COMPLETE/BLOCKED before remote verification.

## COMPLETE
- `DATA/evidence/**` retired with byte/hash-preserving migration and live references repaired.
- Tracked DATA has no `REQUESTS`, `evidence`, `Download`, `Initials`, or `raw_backup` structural lanes.
- Runtime uses `tools/.runtime/codex/`; docs plan archived; tools audited.
- Remote branches exactly `main` + `gpt-dispatch`.
- Job34 cache and Job37 FREE_ONLY HOLD unchanged.
- Tests/audits/diff checks pass and terminal state is remotely verified.
