# Sibling quarantine disposition audit

Date: 2026-09-27
Scope: the three existing sibling quarantine roots only. No whole-repository semantic scan was performed.

## Outcome

All 533 files were reconciled by original relative path, byte size, and SHA256. Each quarantined source file matched its source manifest before archival; each of the 507 evidence files was rechecked after being moved to the formal sibling archive. The 26 remaining PID markers were rechecked in place, and each recorded PID was absent from the live process table when queried individually.

The formal archive is `C:/Users/User/Desktop/OPEN_AI/TW_Stock_EVIDENCE_ARCHIVE_20260927/`. Original relative paths are preserved below separate `JOB3_RESCUE/`, `JOB4_PREFLIGHT_RECOVERY/`, and `WORKSPACE_RECOVERY/` buckets. Each bucket includes a byte-identical `SOURCE_MANIFEST.csv`; `ARCHIVE_MANIFEST.csv` records the archive destination, original path, size, SHA256, and disposition for all 533 entries. Archive-manifest SHA256: `1aa1397c1f708425b2e2bad5cb915934f2863c502a08c54c2a0f37f54fbb6484`.

| Source root | Files | Unique/ambiguous evidence retained | Byte-identical copies | Stale runtime markers | Final source-folder state |
|---|---:|---:|---:|---:|---|
| `TW_Stock_JOB3_RESCUE_QUARANTINE_20260925` | 105 | 105 | 0 | 0 | `SAFE_TO_DELETE_AFTER_APPROVAL` |
| `TW_Stock_quarantine_JOB4_PREFLIGHT_RECOVERY_20260926_131500` | 146 | 90 | 30 | 26 | `SAFE_TO_DELETE_AFTER_APPROVAL` |
| `TW_Stock_WORKSPACE_RECOVERY/JOB3_CORRECTIVE_20260923` | 282 | 156 | 126 | 0 | `SAFE_TO_DELETE_AFTER_APPROVAL` |
| **Total** | **533** | **351** | **156** | **26** | **Approval still required** |

“Byte-identical” means a SHA256 match against a tracked canonical-main file and/or a file under `HISTORY/`; the matching paths are recorded per row in `DATA/derived/gov_twstock_20260927/workspace_quarantine_file_disposition.csv`. The comparison used file-size prefiltering, then SHA256 on 130 canonical tracked-file candidates and 107 HISTORY candidates. There were 48 matching candidate paths and 156 manifest rows with matching content; many are repeated empty output logs or the same standard warning log. A hash match identifies identical bytes, not equivalent provenance or semantic role, so these copies remain preserved and are only marked discardable after user approval.

## File-level disposition

- The 351 unique/ambiguous evidence files (3,352,052,107 bytes) are retained in the formal sibling archive.
- The 156 byte-identical archive copies (159,869 bytes) are mapped to canonical/HISTORY copies and may be discarded only after user approval.
- The 26 PID files (177 bytes) in the Job4 preflight quarantine were confirmed stale; they may be discarded only after user approval.
- No source quarantine root, archive item, or PID marker was deleted. The three source roots now contain only their original manifest(s), plus the 26 PID markers in the Job4 root. Their cleanup status is therefore `SAFE_TO_DELETE_AFTER_APPROVAL`, not `DELETED`.

The detailed 533-row mapping is `DATA/derived/gov_twstock_20260927/workspace_quarantine_file_disposition.csv` (SHA256 `7d4b4a0dc86ef4d0776eb46cddd99e9a05f930ea6023350206e2775cd4d8c7ae`). It includes source/archive relative paths, size, SHA256, exact same-hash canonical/HISTORY paths, classification, verification result, and the deletion-approval gate. The three source manifests retain their original hashes: Job3 Rescue `462db89839f199d8d25796b1e191c65b7bba1b74fdb676651a0be5620c279c47`; Job4 preflight `11981d36504f6e805348c3111ae83cb1eacd65e2a4eaf80e2ba65148b33129eb`; Workspace Recovery `1c0e65e39801c90655c169169a6999a8aec3a0c5d6b793b021cef59453609a83`.

## Other reported residues

`CENTRAL/CURRENT_STATUS.md` previously said to wait for READY publication, while the exact task pair already showed `JOB3-LOSER-DILUTION-THREE-STAGE-CONTINUATION-20260927` as `RUNNING + ACTIVE`. The status entry is corrected to the actual same-task handoff state; no new task or lock was created.

The data/model package remains `PIT_PROXY_RESEARCH_ONLY`, not `PIT_CERTIFIED`. This is expected for the current research stage and is not evidence of a completed production-certification gate. This audit does not certify PIT, promote a model, Freeze, open Job4, or access 2026 outcomes.

## Verification state

Source and archive hash/size checks passed for all 533 entries; the 2-row scoped backup manifest also verifies. Exact-hash comparison and per-row mapping passed. The repository ownership audit returned `PASS` with no violations, and `git diff --check` passed. The executor lifecycle regression initially exposed stale test assertions expecting `Continue -> INTERRUPTED`; the repository policy and executor require `Continue -> ACTIVE`, so only the test expectations were corrected, and `tools/test_executor_lifecycle.ps1` then passed. The bundled Python runtime has no `pytest` package, so the broad local pytest suite was unavailable; no Python behavior was changed. The published checkpoint's exact-SHA `governance.yml` run passed, including the repository's specified unittest, model audits, ownership audit, and whitespace check. Final main/dispatch lock alignment and clean-worktree checks passed before handoff.
