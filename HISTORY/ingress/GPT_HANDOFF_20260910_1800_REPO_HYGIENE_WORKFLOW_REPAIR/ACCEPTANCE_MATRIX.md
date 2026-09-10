# Acceptance Matrix

Task: `GOV-REPO-HYGIENE-WORKFLOW-REPAIR-20260910-18`

| Gate | Requirement | Pass condition |
| --- | --- | --- |
| Supersession | Previous `GOV-SINGLE-WRITER-DOWNLOAD-INTAKE-20260910-17` not executed | Explicitly classified SUPERSEDED; no Download->CODEX_INPUT translation layer implemented |
| Dispatch model | Preserve original workflow | `CODEX_INPUT` remains formal GPT-authored dispatch; matching `CODEX_JOB_STATE`; optional Download payload |
| Download Phase 0 | Codex consumes ingress first | Every active Download item scanned, validated, canonicalized/blocked, references repaired, Download empty before substantive work |
| Backup | Governance/structure mutation protected | Backup Skill executed before first mutation; complete backup manifest/history entry |
| CENTRAL ownership | Active folder is clean | Every CENTRAL file has an active authority/control reason; completed logs/audits/deltas migrated or explicitly justified |
| G delta preservation | No research knowledge loss | User-approved daily-G conditioning semantics preserved in proper authority/model owner; dated parallel authority removed/archived if redundant |
| Discussion brief | Current and compact | No 3,073-current baseline, obsolete year-switch mechanism, or stale Codex state presented as current |
| tools ownership | Operational tooling only | Monster50/Rapid20 research runners moved to CODE module locations; imports/tests/references repaired |
| Old runner refs | No stale paths | Search confirms no active references to old `tools/run_monster50_*` or `tools/run_rapid20_recovery.py` paths |
| Rule Audit skill | Wrong-location blind spot closed | Explicit folder-ownership scan added; unexpected governed-folder artifacts classified |
| do job regression | No overengineered intake | Existing dispatch-only and dispatch+Download semantics retained; dirty/hash/branch/Class-C protections retained |
| Tests | Fresh evidence | Focused tests + full repository suite pass; exact commands/results recorded |
| Download final | Temporary ingress consumed | `DATA/Download/` empty before final checkpoint/push |
| Boundaries | No research leakage | No tuning/D23/TW-G implementation/Rapid20/Job2/2026/Run One mutation |
| Final Rule Audit | Mandatory | `PASS`, `Total Unresolved = 0`, run after all repairs/tests/state reconciliation |
| Recovery state | Canonical pointers consistent | CODEX_INPUT/JOB_STATE/CURRENT_STATUS/HANDOFF agree on completion state |

Any failed hard gate -> repair and rerun. Any unresolved user-decision item -> `GOV_REPO_HYGIENE_WORKFLOW_BLOCKED` and STOP.
