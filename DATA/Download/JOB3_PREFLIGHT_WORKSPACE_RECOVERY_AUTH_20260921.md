status: USER_AUTHORIZED_PREFLIGHT_RECOVERY
task_id: JOB3-ATTRIBUTION-THROUGH-INTEGRATED-BASELINE-20260921
scope: PRE_LOCK_LOCAL_WORKSPACE_RECOVERY_ONLY
uses_2026_outcomes: false

# Job3 preflight workspace recovery authority

The user explicitly authorizes the minimum reversible local workspace recovery needed to make the existing Job3 READY transaction eligible for normal `do job` preflight.

This is NOT Job3 model execution, NOT a new Roadmap Job, and NOT permission to rewrite frozen Job2 history.

## Allowed recovery sequence

1. Inspect `git status --porcelain=v1` and identify the exact untracked paths that caused the preflight STOP.
2. This authority applies only when tracked files are otherwise clean and the blocking untracked files are completed-Job2 generated/derived artifacts or other clearly task-local leftovers.
3. Preserve those untracked files reversibly before cleaning the worktree. Preferred method: create one clearly named local git stash/quarantine containing the exact blocking untracked paths, e.g. `preflight-job3-job2-leftovers-20260921`.
4. Do NOT stage or commit leftovers to main merely to satisfy hygiene.
5. Do NOT delete any artifact that may contain unique Job2 evidence. If classification is uncertain, quarantine/stash it rather than delete it.
6. After the blocking untracked paths are safely quarantined, verify the worktree is clean.
7. Fetch remote refs and fast-forward local `main` only:
   - no rebase;
   - no merge commit;
   - no force/reset that discards local tracked work;
   - exact FF-only to `origin/main`.
8. Verify local `HEAD` equals the current Job3 dispatch base:
   `b190069dbd48ea6de020bcd901b786b1586bd1da`.
9. Re-run normal `do job` preflight for the SAME READY task:
   `JOB3-ATTRIBUTION-THROUGH-INTEGRATED-BASELINE-20260921`.
10. Once RUNNING lock is acquired, execute Job3 under `CENTRAL/ACTIVE_JOB_CONTRACT.json`, including the already-authorized conditional transition from Job3A attribution into bounded Job3B integrated repair when its contract conditions are met.
11. Do not restore quarantined Job2 leftovers into the active worktree unless an exact Job3 evidence need requires one and it can be read without changing Job2 authority.

## Fail closed

Stop and report instead of guessing if:
- any tracked modification is present;
- any blocking untracked path is not clearly a completed-Job2/task-local artifact;
- FF-only synchronization is not possible;
- local HEAD cannot be reconciled exactly to the dispatch base;
- quarantine/stash fails.

This authority does not permit reading 2026 strategy outcomes, rewriting the Job2 Freeze, creating a year-specific/2025-only rule, redefining G outside the active Job3 contract, or starting Job4.
