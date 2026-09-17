# GOV65R — Remote CI and Foundation Sync Guards

Task: `GOV65R-REMOTE-CI-AND-FOUNDATION-SYNC-GUARDS-20260917`  
Status: `BLOCKED__REMOTE_AUTH_UNAVAILABLE_FOR_TERMINAL_VERIFICATION`  
Main base: `f23e85ee811ab1b69550e1ed2024d20294304fd3`

## Root-cause audit

GitHub Actions run `35112822959` reported the Windows preflight failure in `test_managed_superseded_temporary_artifacts_do_not_block_preflight`. The local path trace is now reproducible with a nested managed artifact:

`git status` Windows path text (`TEMPORARY\\nested\\replay.csv`) → existing literal `.Replace("\\\\", "/")` (does not replace a single backslash) → `Test-ManagedTemporaryRoot` expected/actual mismatch → preflight `STOP: working tree dirty before task start`.

The flat fixture had masked the defect because the `TEMPORARY/` prefix supplied its only separator. The new nested fixture was RED before the repair, returning the same STOP decision, and GREEN after changing all three managed-root normalizations to the existing regex convention `-replace '\\', '/'`.

## Guards delivered

- `tools/remote_governance_verification.py` queries only the exact `main` SHA and `.github/workflows/governance.yml`; a missing token/query, missing run, pending run, non-success conclusion, wrong branch, or wrong SHA returns non-zero.
- `tools/ack_dispatch.ps1` now requires `HEAD == origin/main`, invokes that remote verifier before `COMPLETE`, and changes no main file after remote green before its control-plane ACK.
- `DATA/FOUNDATION_COMPATIBILITY_PROMOTION_MANIFEST.csv` is the authoritative machine-checkable model/module-data-source-PIT binding. It declares explicit frozen/research reuse and blocked TW-G reuse without claiming numerical equality or promoting a release.
- `tools/foundation_integrity_audit.py` validates its registration, schema, one generation, current-owner path, complete owner coverage, reference IDs, generation/PIT/declaration fields, and allowed reuse/promotion modes.

## Verification

- RED: `test_managed_superseded_nested_temporary_artifacts_do_not_block_preflight_on_windows` returned preflight STOP before the repair.
- GREEN: the original and nested managed-temporary tests passed after the repair.
- GREEN: all deterministic foundation-compatibility and remote-workflow state tests passed locally.
- GREEN: `foundation_integrity_audit.py --mode ci`, `repository_ownership_audit.py`, and `git diff --check` passed.
- BLOCKED: no `GITHUB_TOKEN` or `GH_TOKEN` was available. The verifier produced `REMOTE_AUTH_UNAVAILABLE`; unauthenticated GitHub REST calls to this private repository returned 404. Therefore no terminal `COMPLETE` ACK has been attempted.

## Boundaries preserved

Job1 selectors, thresholds, and exits were not changed. Job2 Block A acquisition, allocation, sizing, portfolio/NAV, release promotion, and 2026 strategy outcomes were not run or changed.

## Required unblock

Provide a read-only GitHub token in `GITHUB_TOKEN` or `GH_TOKEN` with permission to read Actions for `WCDAI-0319/002_TW_Stock`, then resume this same GOV65R lock. The terminal gate will require the post-push exact main SHA's governance workflow to complete successfully before it can ACK `COMPLETE`.
