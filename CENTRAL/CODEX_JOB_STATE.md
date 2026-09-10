status: READY
task_id: GOV-SINGLE-WRITER-DOWNLOAD-INTAKE-20260910-17
input_path: CENTRAL/CODEX_INPUT.md
input_hash_or_blob: 26664b42d9244c00ec0f35cef54eccb631408327
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Job State

Status: `READY_FOR_MANUAL_CODEX_EXECUTION`

Active task: Single-Writer Download Intake workflow bootstrap only.

This is the final legacy GPT-authored canonical READY transaction. Execute the complete package at:

`DATA/Download/GPT_HANDOFF_20260910_1757_SINGLE_WRITER_BOOTSTRAP/`

Required order:
1. preflight;
2. Backup Skill before governance mutation;
3. TDD new Download-only intake behavior;
4. implement single-writer workflow and `do job` intake;
5. knowledge-ingest audit/canonicalization;
6. consume Download package and verify empty;
7. run workflow + full relevant repo tests;
8. reconcile canonical state/recovery files;
9. run final `SKILLS/rule_audit/SKILL.md` AFTER all changes;
10. require Rule Audit PASS / Total Unresolved = 0;
11. push and STOP for GPT review.

Hard boundaries:
- no model research/tuning;
- no CA-censored gate implementation;
- no D23;
- no TW-G/G;
- no Rapid20;
- no Job 2;
- no 2026 outcomes;
- Run One read only;
- no automatic follow-on.

Completion:
- `GOV_SINGLE_WRITER_DOWNLOAD_INTAKE_READY_FOR_GPT_REVIEW`
- `GOV_SINGLE_WRITER_DOWNLOAD_INTAKE_BLOCKED`
