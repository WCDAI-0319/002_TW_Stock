status: USER_AUTHORIZED_PREFLIGHT_RECOVERY
task_id: JOB3A-0050-RELATIVE-ATTRIBUTION-RECONCILIATION-20260921
scope: PRE_LOCK_LOCAL_WORKSPACE_RECOVERY_ONLY
uses_2026_outcomes: false

# Job3A preflight workspace recovery authority

The user explicitly authorizes the minimum reversible local workspace recovery needed to make the existing Job3A READY transaction eligible for normal `do job` preflight.

This is NOT Job3A execution, NOT a new Roadmap Job, and NOT permission to mutate frozen Job2 conclusions.

## Allowed recovery sequence

1. Inspect `git status --porcelain=v1` and identify the exact untracked paths that caused the preflight STOP.
2. This authority applies only when:
   - tracked files are otherwise clean; and
   - the blocking untracked files are completed-Job2 generated/derived artifacts or other clearly task-local leftovers.
3. Preserve those untracked files reversibly before cleaning the worktree. Preferred method:
   - create one clearly named local git stash/quarantine containing the exact blocking untracked paths, e.g. `preflight-job3a-job2-leftovers-20260921`;
   - do not silently discard unique evidence.
4. Do NOT stage or commit the leftovers to main merely to satisfy hygiene.
5. Do NOT delete any artifact that may contain unique Job2 evidence. If an artifact cannot be safely classified as reproducible/duplicate versus unique evidence, quarantine/stash it rather than delete it.
6. After the blocking untracked paths are safely quarantined, verify the working tree is clean.
7. Fetch remote refs and fast-forward the local `main` only:
   - no rebase;
   - no merge commit;
   - no force/reset that discards local tracked work;
   - use only an exact fast-forward to `origin/main`.
8. Verify local `HEAD` equals the Job3A dispatch base:
   `4b4c242184973f685699e30d34285346cb5235ad`.
9. Re-run the normal `do job` preflight for the SAME READY task.
10. Once RUNNING lock is acquired, execute Job3A under its existing contract. Do not restore the quarantined Job2 leftovers into the active worktree unless an exact Job3A evidence need requires one and it can be read without changing Job2 authority.

## Fail closed

Stop and report instead of guessing if:
- any tracked modification is present;
- any blocking untracked path is not clearly a completed-Job2/task-local artifact;
- fast-forward would not be clean/FF-only;
- local HEAD cannot be reconciled exactly to the dispatch base;
- quarantine/stash fails.

This authority does not permit reading 2026 strategy outcomes, changing Job2 Freeze, starting Job3B, or deleting unique evidence.
