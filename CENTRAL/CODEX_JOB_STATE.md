status: RUNNING
executor_status: INTERRUPTED
executor_note: GOV65R lock retained. Stage 0 has read the dispatch and reproduced the local lifecycle context; investigate exact GitHub run 35112822959 via GitHub API/browser because gh CLI is unavailable. Root-cause lead: Test-ManagedTemporaryRoot uses Replace("\\", "/") while adjacent preflight normalization uses -replace '\\', '/'; prove with a Windows path fixture before editing. Then create scoped backup before governance mutation and continue remote-CI plus compatibility-promotion guards.
task_id: GOV65R-REMOTE-CI-AND-FOUNDATION-SYNC-GUARDS-20260917
input_path: CENTRAL/CODEX_INPUT.md
input_hash_or_blob: 93d93f69fc1b3fb77e7eab0148afe0da436ea5bf
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: f23e85ee811ab1b69550e1ed2024d20294304fd3
dispatch_parent_commit: 8b8ccefa974515c8a47742d4080db1cb78e152de
mainline_job: JOB2
uses_2026_outcomes: false
running_main_base: f23e85ee811ab1b69550e1ed2024d20294304fd3
running_input_blob: 93d93f69fc1b3fb77e7eab0148afe0da436ea5bf
