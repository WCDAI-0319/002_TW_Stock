# Dispatch Branch Migration

Task: `GOV-DISPATCH-BRANCH-MIGRATION-20260911-33`

Feasibility was completed before READY: `TEMPORARY/DISPATCH_BRANCH_MIGRATION_FEASIBILITY_20260911.md` has `status: FEASIBLE`.

## Bootstrap entry
This is the one migration that cannot use the old `do job`, because old tooling still reads dispatch from `main`. On a clean local `main`: fetch `origin/main` and `origin/gpt-dispatch`, fast-forward `main`, then read this exact file with `git show origin/gpt-dispatch:DATA/Download/GPT_HANDOFF_20260911_DISPATCH_BRANCH_MIGRATION/HANDOFF.md` and execute it. Do not merge or checkout `gpt-dispatch` into `main`.

## Goal
Make `gpt-dispatch` the control plane and `main` the execution plane. Future ChatGPT dispatch writes must not create dispatch commits on `main`.

## Required work
1. Use `SKILLS/backup/SKILL.md` before governance/workflow mutation.
2. Update `CENTRAL/WORKSPACE_POLICY.md` as single owner:
   - Pre-dispatch Feasibility Gate is coordinator/PGT work and MUST finish before any READY dispatch.
   - READY requires `feasibility_status: FEASIBLE` plus `feasibility_ref` to a dispatch-branch artifact whose machine header is `status: FEASIBLE`.
   - BLOCKED/unknown feasibility forbids READY. Feasibility may not be delegated as Phase 0 of a READY executor task.
   - `gpt-dispatch` owns control-plane transaction files; `main` owns canonical implementation/research/governance.
3. Refactor `tools/do_job_preflight.ps1` so local execution stays on `main`, fetches `origin/gpt-dispatch`, and reads remote `CENTRAL/CODEX_INPUT.md`, `CENTRAL/CODEX_JOB_STATE.md`, feasibility proof, and ingress via git object access/runtime copies without merging the dispatch branch. Require dispatch `dispatch_base_commit` to match current fast-forwarded `main` HEAD. Enforce dispatch-branch write allowlist: control pair, `DATA/Download/**`, `TEMPORARY/**` only.
4. Materialize declared ingress under `.codex-watcher/dispatch/<task_id>/` for execution; never make transient dispatch ingress canonical by merge.
5. Refactor `tools/watch_codex_input.ps1` to watch `origin/gpt-dispatch` while the working branch remains `main`; update `start_watcher_sync.bat` only if needed.
6. Add `tools/ack_dispatch.ps1` (or equivalent minimal mechanism): after main result/checkpoint, atomically mark the same task COMPLETE/BLOCKED on `gpt-dispatch`, refuse task/blob mismatch, remove consumed task ingress, and push only the dispatch branch. This closes replay/stale-READY risk.
7. Retire the stale main-branch Job32 control pair and remove/archive its stale main `DATA/Download` ingress. Main must no longer carry an executable READY inbox after migration.
8. Tests first/with implementation: prove remote-branch dispatch execution, missing/non-FEASIBLE proof rejection, stale base rejection, forbidden dispatch-path rejection, ingress extraction, watcher-on-main/dispatch-remote behavior, and safe ACK mismatch handling.
9. Keep README/AGENTS as concise pointers only. Run focused tests, full tests, `git diff --check`, ownership audit, then `SKILLS/rule_audit/SKILL.md`; `Total Unresolved = 0` required.

## Boundaries
No TW-G research/data materialization, no Job1 model truth changes, no 2026, no Job2. This is governance/control-plane migration only.

## Completion
`DISPATCH_BRANCH_MIGRATION_COMPLETE` only if dual-branch flow is tested end-to-end, old main READY is retired, feasibility-before-READY is mechanically enforced, ACK closes the transaction, and Rule Audit passes with zero unresolved; otherwise `DISPATCH_BRANCH_MIGRATION_BLOCKED`.
