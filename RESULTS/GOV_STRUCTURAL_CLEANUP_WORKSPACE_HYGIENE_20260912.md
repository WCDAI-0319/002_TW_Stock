# GOV Structural Cleanup — Workspace Hygiene

Task: `GOV-STRUCTURAL-CLEANUP-20260911-40`
Status: `ACTIONABLE`

- Tracked structural lanes: no tracked `DATA/REQUESTS`, `DATA/evidence`, `DATA/Download`, `DATA/Initials`, or `DATA/raw_backup` paths remain.
- Runtime owner: active executor copies are ignored under `tools/.runtime/codex/`.
- Backups: the pre-mutation Job40 backup is committed at `HISTORY/backup/2026-09-11T22-25-00+08-00-structural-cleanup/`; raw bytes remain ignored and untracked.
- Remote branches: exactly `main` and `gpt-dispatch`.
- Actionable residue: `.codex-watcher/` contains 136 generated legacy runtime entries. Its removal was rejected by local execution safety policy; it remains ignored pending a permitted local removal.
