status: READY
watcher_execution: MANUAL
task_id: GOV-SINGLE-WRITER-DOWNLOAD-INTAKE-20260910-17
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input — FINAL LEGACY BOOTSTRAP DISPATCH

## Purpose
Execute exactly one governance/workflow migration: replace the current dual-writer GPT/Codex dispatch pattern with the single-writer `DATA/Download` intake architecture.

Recommended model: GPT-5.6 Sol.

## Bootstrap exception
This is intentionally the LAST GPT-authored canonical READY transaction. Current `do job` still requires canonical READY files, so this one-time bootstrap is necessary to migrate the tooling itself.

After this task succeeds, GPT/PGT must not directly write `CENTRAL/CODEX_INPUT.md`, `CENTRAL/CODEX_JOB_STATE.md`, or any other canonical path. Future GPT writes are restricted by repo contract to `DATA/Download/**` only; Codex/local intake becomes the sole canonical writer/materializer.

## Authoritative task package
Read and execute the complete package:

`DATA/Download/GPT_HANDOFF_20260910_1757_SINGLE_WRITER_BOOTSTRAP/`

Required files:
- `HANDOFF_MANIFEST.md`
- `WORKFLOW_CHANGE_SPEC.md`
- `ACCEPTANCE_MATRIX.md`

Treat all Download content as `NON_CANONICAL_INGRESS` until validated locally.

## Required execution order

1. Follow normal repo recovery read order.
2. Read the entire bootstrap package.
3. Run preflight and confirm this exact task only.
4. BEFORE any governance/workflow mutation, run `SKILLS/backup/SKILL.md` and back up every affected canonical file.
5. TDD the Download-only intake behavior and fail-closed cases specified in `WORKFLOW_CHANGE_SPEC.md`.
6. Implement the smallest coherent `do job` intake architecture, preferably with an isolated `tools/intake_gpt_handoff.ps1` helper plus `tools/do_job_preflight.ps1` integration.
7. Update `README.md`, `CENTRAL/WORKSPACE_POLICY.md`, and only the minimum other governance/tooling docs needed so responsibility ownership is unambiguous.
8. Ensure future valid flow is exactly: `GPT writes Download package -> user says do job -> Codex pulls, validates, ingests, materializes canonical state, executes, verifies, pushes`.
9. Add the mandatory GPT knowledge-ingest receipt/audit so no substantive GPT decision disappears when Download is consumed.
10. Consume/canonicalize this bootstrap package and ensure `DATA/Download/` is empty before successful checkpoint.
11. Run new workflow tests and the full relevant repo test suite; record exact commands/results.
12. Reconcile `CENTRAL/CODEX_INPUT.md`, `CENTRAL/CODEX_JOB_STATE.md`, `CENTRAL/CURRENT_STATUS.md`, and `HANDOFF.md` locally at completion.
13. AFTER all implementation/tests/docs/state reconciliation, run the repo `SKILLS/rule_audit/SKILL.md` across the final changed surface.
14. Rule Audit must be `PASS` with `Total Unresolved = 0`. If NG, repair and rerun; if user judgment is required, STOP blocked.
15. Create the required migration report, knowledge-ingest audit, and final Rule Audit report.
16. Push the verified canonical migration and STOP for GPT review.

## Mandatory Rule Audit report
Create:

`RESULTS/GOV_SINGLE_WRITER_DOWNLOAD_INTAKE_RULE_AUDIT_20260910.md`

It must use the complete count table required by `SKILLS/rule_audit/SKILL.md`. Functional tests alone are not sufficient.

## Hard boundaries
- Governance/workflow migration only.
- No Monster50 research/tuning.
- No CA-censored research gate implementation.
- No D23.
- No TW-G/G.
- No Rapid20.
- No Job 2.
- No 2026 outcomes.
- Run One read only.
- No unrelated refactor.
- No automatic follow-on.

## Completion
End in exactly one:
- `GOV_SINGLE_WRITER_DOWNLOAD_INTAKE_READY_FOR_GPT_REVIEW`
- `GOV_SINGLE_WRITER_DOWNLOAD_INTAKE_BLOCKED`

The READY state is allowed only with fresh test evidence, Download empty, knowledge-ingest closure, and final Rule Audit `PASS / Total Unresolved = 0`.
