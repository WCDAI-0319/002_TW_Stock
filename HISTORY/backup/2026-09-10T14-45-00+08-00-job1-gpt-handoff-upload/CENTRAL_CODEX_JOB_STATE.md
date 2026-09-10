status: READY
task_id: JOB1-GPT-HANDOFF-UPLOAD-20260910-14
input_path: CENTRAL/CODEX_INPUT.md
input_hash_or_blob: 229bf06930889096c2da2fc074247014ebf74165
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Job State

Status: `READY_FOR_MANUAL_CODEX_EXECUTION`

Active task: upload/copy local-only authoritative TW-G inputs, historical sensor/state ledgers where present, source/coverage manifests, and the local rule_audit implementation/spec into `DATA/Download/GPT_HANDOFF_20260910_14/` for GPT-side continuation.

This is a handoff-only task.

Explicitly NOT authorized:
- Monster50/Rapid20 tuning;
- CA repair;
- G tuning or parameter invention;
- Job 2 / sizing / allocation / add-reduce / NAV;
- 2026 outcome access;
- Run One mutation;
- automatic follow-on.

Required completion status:
- `JOB1_GPT_HANDOFF_UPLOAD_READY_FOR_GPT_REVIEW`
- or `JOB1_GPT_HANDOFF_UPLOAD_BLOCKED`
