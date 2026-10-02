# Scoped pre-change backup

- Task: `GOV-JOB3-TERMINAL-JEV-OPERATIONALIZATION-20260927`
- Base main: `de36208f9b421aed275785c9d10643cea237bcb1`
- Purpose: preserve authority, terminal validation, CI wiring, and backup index before the authorized Job3 terminal-authority/Jev workflow repair.
- Rollback: restore only affected paths from this folder if the post-change governance audit fails; do not restore research results or unrelated state.
- Post-change verification: PASS. Every copied file re-hashed to the recorded pre-change SHA256; the manifest is non-empty and the rollback paths remain readable.

| Source path | Backup path | Action | Pre-change SHA256 |
|---|---|---|---|
| `CENTRAL/ACTIVE_JOB_CONTRACT.json` | same path | copied | `ec6ec2055046ca74ca90cbeee9fd9fb3f786f491ae63876d3b4fc5912adedbb4` |
| `CENTRAL/MAINLINE_AUTHORIZATION.json` | same path | copied | `474de297cf3d63e6fbd5f91ff1141242dd586ffe69e162ad3968449df20baf92` |
| `CENTRAL/CURRENT_STATUS.md` | same path | copied | `84592d02b1f6622e8ef4ae8e02ca37a8a29acaa8104b9a971762719d878231fb` |
| `CENTRAL/WORKSPACE_POLICY.md` | same path | copied | `1d950e384852f5a80a4e52a4d5559d8c8fff43095cf5750fa8397e6c777de589` |
| `CENTRAL/SKILL_ROUTING_POLICY.json` | same path | copied | `0a95ab274b48fd6d08eddebf72d7b1ac1ae6a4d7c759bc482e2ed858d1c3d0e2` |
| `tools/validate_terminal_evidence.ps1` | same path | copied | `bd2a84506b9c42fc578fe056d08beeaa1a201cf640eeca81f6d70abdaa204e52` |
| `.github/workflows/governance.yml` | same path | copied | `02e4cb195471da6bb27c852d286dc81e94f972a9fe3b11d6e68defdccb9618e3` |
| `HISTORY/backup/BACKUP_HISTORY.md` | same path | copied | `221fd7b57443af2932893c0ddac7958f2fd9587abdfd3f8b670c9b4b212756ed` |
