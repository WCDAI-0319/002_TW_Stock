payload_exception_reason: consolidated Job36 institutional-hardening package explicitly requested by user
# Job36 Governance Semantic Cleanup + Institutional Hardening

Task: `GOV-GOVERNANCE-SEMANTIC-CLEANUP-20260911-36`
Re-arm base: `6fdcd156e448b64f2e51e7b5198339a6ec4fda1d`

The prior Job36 READY transaction was rejected by preflight as stale before substantive work. Treat this package as the only active Job36 scope. Do not create Job37 or split follow-up micro-jobs.

## Goal
Finish the governance simplification in one job and close all currently identified institutional failure modes. Prefer deletion, consolidation, explicit ownership, and machine checks over new prose-only guard layers.

## Required work
1. **Skill ownership cleanup.** Backup owns only scoped snapshot/manifest/rollback/index. Rule Audit alone owns governance/workflow/authority/ownership conflicts. Workspace Hygiene owns git/worktree/untracked/ignored/oversized/checkpoint cleanliness only. Remove overlapping scans. Fix cleanup-research-artifacts so it reads the dispatch-branch TEMPORARY manifest/runtime copy, never main `TEMPORARY/MANIFEST.csv`.
2. **Rule Audit machine basis.** Replace the oversized overlapping taxonomy with a compact owner matrix plus deterministic checks. PASS requires machine evidence, not self-declaration. At minimum zero counts for: backup↔rule overlap, hygiene↔rule overlap, main control files, main TEMPORARY lane, main Download lane, watcher refs, ancestry requirements, stale control-plane refs.
3. **Fresh-HEAD dispatch barrier.** Governance must require re-reading current main HEAD immediately before READY publication; feasibility and dispatch must bind the same SHA. Stale READY must be superseded/re-armed before user execution.
4. **Atomic dispatch transaction.** Define one READY dispatch as one atomic `gpt-dispatch` commit containing control pair + declared ingress + feasibility/manifest changes. Add `dispatch_parent_commit`; preflight/scope validation must prove the active transaction is exactly one commit from that parent. Do not depend on main↔dispatch ancestry.
5. **Scope guard correctness.** Validate the complete atomic dispatch commit, not merely an arbitrary latest-file state. A forbidden path anywhere in the transaction fails.
6. **Single active READY.** Before arming a different task, inspect current dispatch state. Do not overwrite another READY transaction without explicit supersede/re-arm semantics.
7. **Evidence-backed terminal states.** BLOCKED already needs committed blocker evidence; make COMPLETE symmetric by requiring committed completion evidence naming task and COMPLETE. Bare status-string ACK is forbidden.
8. **Terminal user output.** Every executor terminal response must begin with a clearly visible header containing at least `JOB: <task_id>` and `STATUS: COMPLETE|BLOCKED`, followed by completion token and concise result/blocker summary. Never return a naked token that leaves the user guessing which job ended.
9. **Job/2026 firewall.** Add a main-owned machine-readable authorization state for current mainline job and 2026 seal. Preflight must verify dispatch `mainline_job` and `uses_2026_outcomes` against it. Cross-job authorization can change only from explicit user-approved main governance state; Job2 and 2026 remain closed here.
10. **Status namespace.** `CENTRAL/CURRENT_STATUS.md` must separate `mainline_status` from `governance_status`; a completed governance task must not replace the actual Job1 blocked mainline status.
11. **Temporary lifecycle.** Terminal ACK must not leave task-owned TEMPORARY rows unresolved. Feasibility proofs become `SUPERSEDED` at terminal state unless explicitly promoted; other task artifacts require explicit disposition. Preserve lineage.
12. **Model authority clarity.** Remove ambiguous `authority:` / `read_this_first` semantics that can revive Run One as active Run Two authority. Preserve all model parameters/content unchanged; make Run One packages evidence/strong-prior inputs and identify current Run Two owners (`MODEL/MODULE_CONTRACTS.md` and other explicit current Run Two contracts).
13. **CI / verification.** Add a normal repo CI workflow for deterministic governance/dispatch tests and ownership/semantic checks that do not require network data. Do not claim branch protection if unavailable on the current plan; record the limitation explicitly.
14. **Legacy executable cleanup.** Retire the one-off `.github/workflows/materialize_industry_snapshots.yml` from active workflows, preserving provenance under HISTORY only if still uniquely useful.
15. **Raw-cache durability.** Job34 raw cache is gitignored and currently a single local copy. Create a second local, gitignored durable backup/archive of `DATA/raw/tw_g/acquisition_breaker_20260911/`, verify against the existing resume hashes, and record location/hash/procedure in durable tracked metadata without committing the ~484 MB payload. If disk/IO makes the physical second copy impossible, this specific item must be reported as a genuine blocker; do not fake durability with another manifest-only pointer.
16. **Tests.** Update/add focused tests for stale dispatch, atomic one-commit dispatch, single-active-READY, complete transaction scope, COMPLETE/BLOCKED evidence, Job/2026 firewall, terminal output contract, temporary lifecycle, owner matrix, cleanup skill path semantics, and model-authority labels. Run focused tests, full repo tests, ownership/semantic audits, CI-local equivalent where possible, and `git diff --check`.

## Hard boundaries
- Preserve Job34 TW-G checkpoint exactly: 29 materialized / 40 pending and its raw source truth.
- Preserve Monster50/Rapid20/TW-G formulas, thresholds, parameters, source contracts, and results.
- Performance remains trade-level/non-stacked; Profit Sum remains stacked-trade aggregate.
- No 2026 outcomes, Job2, allocation, sizing, NAV, alpha optimization, or release work.
- No main↔gpt-dispatch merge/rebase/ancestry requirement.
- Do not add parallel control files or a watcher replacement.

## Acceptance
Return `GOV_GOVERNANCE_SEMANTIC_CLEANUP_COMPLETE` only when the entire package above is implemented and verified with unresolved governance/semantic conflicts = 0 and task temporary state resolved. Otherwise return `GOV_GOVERNANCE_SEMANTIC_CLEANUP_BLOCKED` with one consolidated evidence-backed blocker package.
