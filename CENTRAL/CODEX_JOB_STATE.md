status: READY
task_id: GOV-REPO-HYGIENE-WORKFLOW-REPAIR-20260910-18
input_path: CENTRAL/CODEX_INPUT.md
input_hash_or_blob: 43f210f4534410db8b297a840064f3cac81275a8
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Job State

Status: `READY_FOR_MANUAL_CODEX_EXECUTION`

Active task: Repo Hygiene + Original Workflow Repair only.

Supersedes/cancels:
`GOV-SINGLE-WRITER-DOWNLOAD-INTAKE-20260910-17`.

Required order:
1. preflight this exact READY pair;
2. Phase 0 consume/canonicalize ALL `DATA/Download` ingress first;
3. Backup Skill before governance/folder mutation;
4. repair CENTRAL/tools ownership and stale references;
5. preserve original GPT -> CODEX_INPUT + optional Download -> Codex do job workflow;
6. strengthen Rule Audit folder-ownership checks;
7. focused + full tests;
8. reconcile canonical state/recovery files;
9. final Rule Audit AFTER all changes;
10. require PASS / Total Unresolved = 0;
11. push and STOP for GPT review.

Hard boundaries:
- no model research/tuning;
- no CA-censored research decision;
- no D23;
- no TW-G implementation/tuning;
- no Rapid20 research;
- no Job 2;
- no 2026 outcomes;
- Run One read only;
- no automatic follow-on.

Completion:
- `GOV_REPO_HYGIENE_WORKFLOW_READY_FOR_GPT_REVIEW`
- `GOV_REPO_HYGIENE_WORKFLOW_BLOCKED`
