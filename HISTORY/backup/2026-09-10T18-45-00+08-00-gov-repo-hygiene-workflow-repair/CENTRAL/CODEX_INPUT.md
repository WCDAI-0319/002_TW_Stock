status: READY
watcher_execution: MANUAL
task_id: GOV-REPO-HYGIENE-WORKFLOW-REPAIR-20260910-18
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input

## Purpose
Execute one governance/repository-hygiene repair only.

Recommended model: `GPT-5.6 Sol / High`.

This task explicitly SUPERSEDES and cancels `GOV-SINGLE-WRITER-DOWNLOAD-INTAKE-20260910-17`. Do not implement the Download->CODEX_INPUT translation architecture from that superseded task.

## Preserve the original workflow
The valid workflow remains:

`GPT writes CENTRAL/CODEX_INPUT.md + matching CENTRAL/CODEX_JOB_STATE.md + optional DATA/Download payload -> user says do job -> Codex pulls/preflights -> Phase 0 consumes ALL Download ingress -> substantive task -> tests -> Rule Audit when required -> push -> STOP`

`CENTRAL/CODEX_INPUT.md` remains the sole formal human-readable dispatch inbox.

`DATA/Download/**` is temporary payload/evidence ingress only. Codex must always scan, validate, canonicalize or fail closed, repair references, remove consumed ingress, and verify Download empty BEFORE substantive work.

## Authoritative task package
Read the complete package:

`DATA/Download/GPT_HANDOFF_20260910_1800_REPO_HYGIENE_WORKFLOW_REPAIR/`

Required:
- `HANDOFF_MANIFEST.md`
- `REPO_HYGIENE_WORKFLOW_SPEC.md`
- `ACCEPTANCE_MATRIX.md`

Treat Download files as `NON_CANONICAL_INGRESS` until locally validated/canonicalized.

## Required work
1. Follow normal repo recovery order.
2. Run current `do job` preflight for this exact READY pair.
3. Phase 0: inspect ALL `DATA/Download/` content. The obsolete package for task `...-17` is superseded and must not be implemented; remove/canonicalize only as evidence needed. Consume the new task package and ensure Download empty before substantive work.
4. BEFORE governance/folder mutations, execute `SKILLS/backup/SKILL.md` and back up the complete affected surface.
5. Restore/confirm the original lightweight GPT/Codex workflow; do not add a translation layer or second repo.
6. Repair `CENTRAL/` folder ownership, including explicit review of `BOOTSTRAP_AUDIT.md`, `DECISION_LOG.md`, `EXECUTION_LOG.md`, `JOB1_G_CONDITIONING_DELTA_20260910.md`, and stale `DISCUSSION_BRIEF.md`.
7. Preserve all still-active G-conditioning semantics in proper current authority/model ownership before archiving/removing any dated parallel authority.
8. Repair `tools/` ownership: operational tooling stays; Monster50/Rapid20 research runners move under appropriate `CODE/` module locations; repair imports/tests/docs/references.
9. Strengthen `SKILLS/rule_audit/SKILL.md` so repo-architecture audits explicitly scan folder ownership and can no longer report wrong-location=0 while research runners live under `tools/` or dated Job authority lives indefinitely in CENTRAL.
10. Verify `do job` semantics remain dispatch-only or dispatch+Download, with Download-first Phase 0 and existing dirty/hash/branch/Class-C protections.
11. Run focused tests plus complete repository suite; record exact commands/results.
12. Reconcile `CODEX_INPUT`, `CODEX_JOB_STATE`, `CURRENT_STATUS`, and `HANDOFF` at completion.
13. AFTER all repairs/tests/state reconciliation, run the final repo Rule Audit.
14. Rule Audit must be `PASS` with `Total Unresolved = 0`; otherwise repair/rerun or end BLOCKED if user judgment is required.
15. Create required reports, push, and STOP.

## Required reports
- `RESULTS/GOV_REPO_HYGIENE_WORKFLOW_REPAIR_20260910.md`
- `RESULTS/GOV_REPO_HYGIENE_WORKFLOW_RULE_AUDIT_20260910.md`

## Hard boundaries
- No Monster50 research/tuning.
- No CA-censored research gate decision.
- No D23.
- No TW-G implementation/tuning.
- No Rapid20 research.
- No Job 2.
- No 2026 outcomes.
- Run One read only.
- No unrelated refactor.
- No automatic follow-on.

## Completion
End exactly one:
- `GOV_REPO_HYGIENE_WORKFLOW_READY_FOR_GPT_REVIEW`
- `GOV_REPO_HYGIENE_WORKFLOW_BLOCKED`

Push and STOP for GPT review.
