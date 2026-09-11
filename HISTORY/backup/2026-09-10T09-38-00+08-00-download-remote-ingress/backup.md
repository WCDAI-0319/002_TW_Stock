# Backup

Time: 2026-09-10T09:38:00+08:00
Purpose: change DATA/Download from local-only ignored ingress to the tracked GPT↔Codex data ingress lane, with mandatory pre-job consume/relocate/delete and pre-push empty gates.

## Change scope

| File | Planned change |
|---|---|
| `.gitignore` | remove `DATA/Download/**` ignore rule |
| `CENTRAL/WORKSPACE_POLICY.md` | define Download as sole temporary data ingress; require consume→canonicalize→delete→empty before job work and before push |
| `DATA/Download/job1_industry_residual_124_rebuilt_chain_v2.csv` | temporary tracked ingress for active Job 1; Codex must consume and delete before implementation work |
| `CENTRAL/CODEX_INPUT.md` | point active Job 1 to the exact `DATA/Download/...` path and enforce ingress preflight |
| `CENTRAL/CODEX_JOB_STATE.md` | refresh input hash/state after dispatch update |

## Invariants

- `CENTRAL/CODEX_INPUT.md` remains the sole dispatch inbox.
- `DATA/Download/` remains the sole GPT/Codex data ingress.
- No canonical code/spec/manifest/output may permanently reference `DATA/Download/...`.
- Download must be empty before substantive Job execution and again before checkpoint/push.
- Run One remains read-only; Job 2 remains unauthorized; 2026 holdout remains sealed.
