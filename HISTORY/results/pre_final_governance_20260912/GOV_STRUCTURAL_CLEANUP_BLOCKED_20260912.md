# GOV Structural Cleanup — Blocked Checkpoint

Task: `GOV-STRUCTURAL-CLEANUP-20260911-40`
Status: `BLOCKED`

## Completed durable work

- The existing scoped backup and prior stale-branch retirement checkpoint at `e645211d6ff49fbef4589baabcf2d15457bba3c9` were preserved without re-creation.
- The 30-file TW-G Run One evidence package was moved byte-identically from `DATA/evidence/tw_g_gpt_handoff_20260910/` to `HISTORY/ingress/tw_g_gpt_handoff_20260910/`. Pre- and post-move package manifest SHA256 are both `218c444b8eb6ecbb97a202bf41a4d19d5030b4af5d38e593fe8e7333c512173b`.
- The archived request and historical Monster50 plan preserve SHA256 `85dc68edc3d1c4503b3d8afef98bc969e27fae760ae5313833e2227ba5842827` and `ccbba98f59ac6c3ce54bd1d9df0adb69f91a8d17da4fc2c40a31a0b44b82ad9b`, respectively.
- Live TW-G foundation code now resolves the archived ingress path; active catalog and governance references use the archival and `tools/.runtime/codex/` runtime locations.
- An isolated foundation replay read the archived evidence successfully. Its built-in replay matched exactly for 2,194 decision dates. It was not promoted or used to overwrite the non-canonical Job34 checkpoint.
- The old checkpoint differs only because the current ignored cache provides a longer P2.5 margin interval (through 2024-07-11) and the current source manifest records P6.5 provenance. Contract statuses remain 29 materialized, 28 original pending, and 12 replacement pending.
- `__do_not_create__` was deleted only after audit proved it had zero commits absent from `origin/gpt-dispatch`; remote now contains exactly `main` and `gpt-dispatch`.

## Verification

- Focused dispatch/TW-G tests: 51 passed.
- Full repository tests: 178 passed after the terminal-manifest repair.
- `git diff --check`: passed before checkpoint generation.
- Deterministic ownership audit: passed with no violations.

## Irreducible blocker

The obsolete generated local directory `.codex-watcher/` was verified to be inside this workspace and contain 136 runtime-only entries. Its deletion was explicitly rejected by the local execution safety policy. No bypass was attempted. The active executor has already migrated to ignored `tools/.runtime/codex/`; `.codex-watcher/` remains ignored only to prevent the safety-policy residue from blocking future preflight. Physical removal remains required before this structural-cleanup task can be certified complete.
