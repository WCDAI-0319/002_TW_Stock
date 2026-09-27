# Governance, Jev Advisory, Data Hygiene, and Job3 Continuation Result

Task: `GOV-TWSTOCK-GOVERNANCE-JEV-DATA-HYGIENE-JOB3-CONTINUATION-20260927`

Status: `COMPLETE`

Terminal synchronization token: `GOVJEVJOB3`

## Outcome

The authorized governance transaction is complete. Roadmap and model-architecture ownership now agree that Job3 owns the year-agnostic general solution, including bounded downstream G participation and G x I/M/lifecycle research; Job3.5 owns action-burden/Add-Reduce/execution optimization; Job4 owns final integration and adversarial robustness. `CURRENT_G__IM_POWER_STRONG_120` remains a middle-layer research baseline only. No frozen Job1/Job2 history, 2026 outcomes, production Freeze, or research result was changed.

The dependency validator now treats module-only consumer scope as every required lane and fails closed on unknown module, lane, manifest scope, omitted lane, empty declaration, or extra dependency. Historical V2 snapshots were not rewritten: `MODEL/REFERENCE_DEPENDENCY_CORRECTIONS.json` provides snapshot-SHA-bound forward correction lineage for Crash, Recovery, and Portfolio / Execution.

Preflight now reads mutable authorization only after final ff-only main alignment, rejects an incomplete routing stack, records the initial and aligned main heads distinctly, and acquires a RUNNING lock with `executor_status: ACTIVE`. `Continue` restores ACTIVE; INTERRUPTED remains reserved for a genuine external or recoverable interruption. Dispatch worktrees use a scoped system-temporary root instead of assuming a writable global `C:\cw` directory.

## Jev advisory validation

The installed TypeSafe/Jev contract was verified with a synthetic typed `Choice` request. The service returned model `jev-1.13.0`, decision `DELETE_AFTER_APPROVAL`, and confidence `0.73`. Because policy requires `0.75`, the result correctly triggered deterministic fallback and did not change any repository disposition. Repository artifact facts were not transmitted after the outbound-data safety gate. Canonical precedence is now deterministic authority/tests/CI/hashes/PIT validation, then Jev advisory, then Luna/Sol escalation, with user-reserved decisions and Freeze remaining user-owned.

Exact cases are in `DATA/derived/gov_twstock_20260927/jev_advisory_validation.csv`; no API key or secret is recorded.

## Workspace and data hygiene

Three sibling quarantine roots were inspected read-only through their existing manifests:

- Job3 Rescue: 105 manifest rows, 1,660,332,699 bytes, manifest SHA256 `462db89839f199d8d25796b1e191c65b7bba1b74fdb676651a0be5620c279c47`.
- Job4 preflight recovery: 146 rows, 758,988,068 bytes, manifest SHA256 `11981d36504f6e805348c3111ae83cb1eacd65e2a4eaf80e2ba65148b33129eb`.
- Job3 corrective workspace recovery: 282 rows, 933,106,796 bytes, manifest SHA256 `1c0e65e39801c90655c169169a6999a8aec3a0c5d6b793b021cef59453609a83`.

None of the 533 manifest entries has a same-path, same-hash canonical file in current main. The directories are not Git repositories, so branch/HEAD/unique-commit fields are not applicable. No file was deleted or moved. Job3 Rescue is retained as `BACKUP_ONLY`; the latter two remain `UNKNOWN_BLOCKED` until file-level semantic restoration or explicit cleanup approval. Exact inventory is in `workspace_quarantine_inventory.csv`.

Model/data status is deliberately separated into definition completeness, reference completeness, bytes present, rebuildability, replay verification, and PIT certification. All ten current module snapshots are definition/reference complete after the forward correction overlay; this does not make the package PIT-certified. Select/Entry/Profit/Exit/G/Portfolio source bytes remain partial, and every current module remains within the existing `PIT_PROXY_RESEARCH_ONLY` package boundary.

## Architecture findings

The read-only architecture review covered the starting main SHA `8eb30b39cbaabe7eae2c4c682741877984d77445` plus this task's scoped changes.

1. Module dependency matching was the only confirmed fail-open validation seam. Expanding module-only scope through the canonical lane topology and rejecting unknown/omitted scopes closes it without modifying historical Freeze evidence.
2. Mutable authority ordering was a real preflight race: authorization could be read before main alignment. Reading it after ff-only synchronization and testing changed-authorization/divergence cases closes the seam.
3. Routing validation could silently disappear when only part of its triad existed. The complete router/policy/review-state set is now mandatory whenever any member is present.
4. Lock ownership and live activity were conflated. RUNNING plus ACTIVE now represents continued execution; PENDING and INTERRUPTED retain distinct, narrow meanings.
5. Jev fits as a shallow advisory seam inside existing workspace/routing owners. Adding it to deterministic preflight or canonical model truth would weaken the architecture and remains prohibited.
6. `ArchitectureGate.required` and `review_jobs_required` remain compatibility fields with no blocking behavior. They are low-risk dead-interface candidates for a later separately authorized cleanup, not a reason to broaden this task.

No automatic refactor outside the confirmed defects was performed. The completed review resets the architecture-review baseline through the terminal workflow's exact-SHA binding.

## Verification

Regression coverage includes module-only and lane-specific dependencies, shared scopes, unknown module/lane/manifest scope, empty/extra declarations, EVALUATION_ONLY exclusion, all current snapshots, stale-local legal ff-only, changed authorization, true divergence, dirty tree, input-blob mismatch, routing-triad completeness, RUNNING ACTIVE acquisition, and Continue-to-ACTIVE semantics.

Local verification passed 82 governance/regression tests. Both model-version audit modes returned `CUTOVER`; candidate reference audit and repository ownership audit returned `PASS`; backup manifest verification passed all 23 rows; and `git diff --check` reported no error.

Required machine-readable evidence:

- `governance_conflict_matrix.csv`
- `model_data_completeness_matrix.csv`
- `workspace_quarantine_inventory.csv`
- `jev_advisory_validation.csv`
- `job3_three_stage_reuse_matrix.csv`

The scoped backup and rollback map are at `HISTORY/backup/2026-09-27T12-05-00+08-00-gov-twstock-jev-implementation/`.

## Next-job plan

The next authorized task is `JOB3-LOSER-DILUTION-THREE-STAGE-CONTINUATION-20260927`. Its frozen execution plan is `docs/superpowers/plans/2026-09-27-job3-loser-dilution-three-stage-continuation.md`, and its hash-bound reuse inventory is `DATA/derived/gov_twstock_20260927/job3_three_stage_reuse_matrix.csv`.

Research order is FRONT attribution/reuse, MIDDLE attribution/reuse, BACK attribution/reuse, minimal new tests only for named gaps, then the seven-cell matched causal matrix and full Job3 robustness/PIT/source decision package. One rule applies across 2017-2025; 2019/2024/2025 are diagnostic only and 2022 remains a downside control. The next task cannot enter Job3.5, Job4, Freeze, or 2026.

This governance task publishes a matching READY pair only after the exact pushed main SHA passes governance CI, then stops before research execution.
