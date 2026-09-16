# GOV64R — Foundation Canonicalization and Guards

task_id: `GOV64R-FOUNDATION-CANONICALIZATION-AND-GUARDS-20260916`
completion: `GOV64R_FOUNDATION_CANONICALIZATION_AND_GUARDS_COMPLETE`
2026_outcomes: `SEALED`

## Stage 0 — Reconciliation rollback

`f7a863bcfc54763f63d0765acae1803a5d8c7cbc..9fffb9b2b633316da989bbaa905c000934662e8a` contained 30 unauthorized GOV64R direct-main commits and no independently legitimate post-base changes. Reconciliation commit `a95c1668dfb8022d04d470a4c012cf05251ae5f3` normally reverted that full range without rewriting history.

The staged reconciliation tree and the original running base both resolved to `33d95e220fb9cfb160e386cbae6369250ea9d669`; the active-scope delta count was zero. This removed the prior candidate manifest, validator, tests, workflow hooks, authority edits, and backups as implementation input while preserving incident provenance in Git history.

## Stage 1 — Fresh canonical closure

`DATA/FOUNDATION_REFERENCE_MANIFEST.csv` is the sole machine-readable integrity index. It has 31 rows: 28 tracked active/frozen references and 3 explicitly `EXTERNAL_HASHED_NOT_REPO_CONTAINED` references with retained immutable provenance. It pins the frozen Job1/Job2 contracts, JOB80/JOB82/JOB83 evidence, the TW-G3/JOB83R foundation evidence, and the known non-local Monster50 source dependencies.

Active authority was reconciled to the JOB83R current state: Job1 remains frozen, Job2 owns stacking, and TW-G remains `JOB2_G_GATE_BLOCKED` with 69 conceptual sensors, 34 research-integrity `COMPLETE`, 1 `PARTIAL`, 34 `PENDING`, and 0/69 formal historical verification. Historical Job34/Job37 artifacts remain provenance only; no source/PIT state was promoted.

`tools/foundation_integrity_audit.py` fails closed for a missing/invalid manifest, generation split, duplicate id, missing tracked path, invalid external identity/provenance, frozen Git-blob drift, required/forbidden marker drift, and active machine-local paths. It runs during normal preflight, terminal `COMPLETE` for foundation-sensitive changes, and governance CI. Terminal acknowledgement also requires a manifest delta whenever a foundation-sensitive canonical owner changes.

## Root cause and recurrence controls

The root cause was split current-generation ownership: JOB83R had established Job1/Job2 authority, while older active roadmap/data/TW-G text still presented historical checkpoint counts as current. The boundary incident separately showed that a direct-main candidate could exist without the local executor deriving it from the running lock.

The recurrence controls are: the foundation manifest plus validator, normal preflight gate, terminal manifest-sync gate, CI execution, scoped Rule Audit coverage, and the existing remote dispatch write-scope guard. These controls prevent silent terminalization on a mixed or untracked foundation; they do not treat a control-plane actor as model/data authority.

## Verification

- `tests.test_gpt_dispatch_write_scope`: 4 passing tests.
- `tests.test_foundation_integrity`: 4 passing tests, including external provenance, absolute-path, and frozen-hash failures.
- `tests.test_dispatch_payload_limits`: 15 passing tests in two bounded runs, including lifecycle resume, dirty-tree, managed-temporary, and terminal-ack behavior.
- `tools/foundation_integrity_audit.py --repo . --mode ci --json`: `PASS`, 31 rows, 28 tracked paths, 3 external dependencies, 0 unresolved.
- `tools/repository_ownership_audit.py`: `PASS`, 0 violations.
- `git diff --check`: no whitespace errors.

## Rule audit and next gate

| Category | Count |
| --- | ---: |
| Semantic Conflicts | 0 |
| Logic Conflicts | 0 |
| AGENTS Conflicts | 0 |
| WORKSPACE_POLICY Conflicts | 0 |
| README Responsibility Violations | 0 |
| Rule/Authority Duplications | 0 |
| Responsibility Overlaps | 0 |
| Legacy Residues presented as current | 0 |
| Wrong-location Artifacts | 0 |
| Version/Generation Conflicts | 0 |
| Dead/Stale Active References | 0 |
| Missing Registrations/Documentation | 0 |
| Orphan/Redundant Artifacts | 0 |
| Unexpected Conflicts | 0 |
| Repairs Applied | 1 |
| User Decisions Required | 0 |
| Total Unresolved | 0 |
| Status | PASS |

Workspace hygiene: `OK`; no `DATA/Download/` main path and no 2026 strategy outcome was read.

Only Job2 Block A — TW-G source and historical-ledger closure — remains eligible after this governance task. No stacking formalization, Crash, Recovery, allocation, sizing, portfolio/NAV, release, Job3/4/5, or 2026 work is authorized here.
