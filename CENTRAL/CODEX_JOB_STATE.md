status: RUNNING
task_id: GOV64R-FOUNDATION-CANONICALIZATION-AND-GUARDS-20260916
input_path: CENTRAL/CODEX_INPUT.md
input_hash_or_blob: afc35ac8fcad842293fcfd0a4f6d5a6d51c434c8
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: f7a863bcfc54763f63d0765acae1803a5d8c7cbc
dispatch_parent_commit: 4853944522e602ffa7b1f50c9e59c99536df20ca
mainline_job: JOB2
uses_2026_outcomes: false
executor_status: INTERRUPTED
executor_note: Resume same GOV64R lock as Codex/local executor. Mandatory Stage 0 first: read TEMPORARY/GOV64R_RECOVERY_HANDOFF_20260916.md, create a traceable reconciliation/revert commit removing unauthorized post-f7a863b GOV64R direct-main mutations, and prove active-scope equivalence to the original running base. Do not proceed to fresh GOV64R Stage 1 until Stage 0 PASS. No force-reset/history rewrite.
running_main_base: f7a863bcfc54763f63d0765acae1803a5d8c7cbc
running_input_blob: afc35ac8fcad842293fcfd0a4f6d5a6d51c434c8
