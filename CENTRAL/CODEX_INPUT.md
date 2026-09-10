status: IDLE
watcher_execution: MANUAL
task_id: IDLE
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input

No executable dispatch is active.

Purpose of this state:
- allow local `git pull --ff-only origin main` to synchronize governance and `DATA/Download/` ingress safely;
- prevent stale Job 1 instructions from being treated as an active dispatch during synchronization;
- watcher must validate this inbox as non-executable and skip it.

Do not start Job 1 from this file.
A fresh READY dispatch will be published only after local synchronization is confirmed.
