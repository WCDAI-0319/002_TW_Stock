# Job40 Structural Cleanup — Residual Closure

Task: `GOV-STRUCTURAL-CLEANUP-20260911-40`
Main base: `27f4ab68ca8d38c20e9100ad82b7ab456b88947c`

## Starting truth
- Same Job40. Do not create Job41.
- Prior execution retired stale remote branches; current remote branch set is `main`, `gpt-dispatch`, plus stray `__do_not_create__`.
- `DATA/evidence/tw_g_gpt_handoff_20260910/**` is still tracked and is a live input because `CODE/tw_g/run_historical_foundation.py` sets `evidence_root = repo_root / "DATA" / "evidence" / "tw_g_gpt_handoff_20260910" / "run_one"`.
- Job34 research truth and official raw cache remain unchanged. Job37 remains `HOLD` under `FREE_ONLY`.

## Execute
1. Preflight first. Do not mutate main before `EXECUTE`. Use backup skill before structural mutation.
2. Reference-safe evidence migration:
   - inventory/hash every tracked file under `DATA/evidence/tw_g_gpt_handoff_20260910/**`;
   - move the tree to `HISTORY/ingress/tw_g_gpt_handoff_20260910/**` without changing bytes;
   - change `CODE/tw_g/run_historical_foundation.py` and every active reference/catalog/test to the new canonical path;
   - preserve `EVIDENCE_MANIFEST.md` and provenance.
3. Prove migration safety before deleting the old lane: verify pre/post file count and SHA256 identity; run the relevant TW-G foundation/path/hash tests; verify trusted-input hash checks still resolve the same files; run deterministic/foundation regression already required by the current TW-G test suite. No formula/source-contract/model changes.
4. Finish remaining original Job40 cleanup on main: move tracked `DATA/REQUESTS/**` to `HISTORY/requests/**`; migrate runtime `.codex-watcher/` semantics to ignored `tools/.runtime/codex/`; archive the historical Monster50 plan under `HISTORY/plans/`; repair README/WORKSPACE_POLICY/AGENTS/HANDOFF/CURRENT_STATUS/catalog/ownership references; audit tools and delete only proven-dead tools.
5. Preserve local ignored lanes safely: keep official Job34 `DATA/raw/tw_g/acquisition_breaker_20260911/`; never track large raw bytes. Handle `Initials`, `raw_backup`, or old Download residues only with inventory/hash preservation as required by the original Job40 contract.
6. Delete stray remote/local branch `__do_not_create__` after confirming it contains no unique material. Desired remote branches: exactly `main` + `gpt-dispatch`.
7. Verify targeted governance/TW-G tests, full repo tests, ownership/rule/workspace audits, stale-path grep, `git diff --check`, remote branch set, and no large ignored data tracked.
8. Write one durable Job40 result. Finish only through `tools/finalize_dispatch.ps1`; do not print `COMPLETE` or `BLOCKED` until remote main and gpt-dispatch verification succeeds.

## COMPLETE
- `DATA/evidence/**` retired with byte/hash-preserving move and live TW-G references repaired.
- Tracked DATA has no `REQUESTS`, `evidence`, `Download`, `Initials`, or `raw_backup` structural lanes.
- Runtime uses `tools/.runtime/codex/`; docs plan archived; tools audited.
- Remote branches exactly `main` + `gpt-dispatch`.
- Job34 cache and Job37 FREE_ONLY HOLD unchanged.
- Tests/audits/diff checks pass and terminal state is remotely verified.

If an irreducible blocker remains, finish all independent safe cleanup first, write one consolidated BLOCKED result with exact residual path/recovery action, then finalize remotely.
