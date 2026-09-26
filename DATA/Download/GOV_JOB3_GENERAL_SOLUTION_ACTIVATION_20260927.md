# Governance transition — activate Job3 General Solution locally

status: TRANSITION_REQUIRED_BEFORE_READY
task_id: JOB3-GENERAL-SOLUTION-GXM-CONCENTRATION-20260927
mainline_job: JOB3
uses_2026_outcomes: false

## Purpose

Apply the already user-approved roadmap rephase and activate Job3 from the local repo.
Do not run research until activation is committed/pushed and exact-SHA governance CI passes.

## Canonical starting state

origin/main = b97fcf8425e6180d056d6d8ac5a673f6ec7ae17f
origin/gpt-dispatch = 0db382c20d96a5bc3a17a602b39d6780f72da233

Expected pre-transition:
- ROADMAP contains Job3 general solution / Job3.5 execution / Job4 final integration / Job5 fine-tune / Job6 sealed forward.
- CURRENT_STATUS = JOB3_GENERAL_SOLUTION__PLANNED__AWAITING_USER_GO.
- ACTIVE_JOB_CONTRACT = prior Job4 task COMPLETE.
- CODEX_INPUT / CODEX_JOB_STATE = prior Job4 COMPLETE.
- no READY task.
- 2026 sealed.

## Local transition

1. Fetch and ff-only align local main and gpt-dispatch to the exact SHAs above. If either origin SHA changed, STOP.
2. Verify clean worktree.
3. Create scoped backup of MAINLINE_AUTHORIZATION, ACTIVE_JOB_CONTRACT, CURRENT_STATUS.
4. Activate task JOB3-GENERAL-SOLUTION-GXM-CONCENTRATION-20260927 on main:
   - mainline_job = JOB3
   - status ACTIVE
   - execution_scope = ROADMAP_JOB
   - uses_2026_outcomes = false
   - canonical plan = docs/superpowers/plans/2026-09-27-job3-general-solution-gxm-concentration.md
   - preserve Job3.5/Job4/Job5/Job6 as not started
   - preserve 2026 sealed
5. Commit/push main using normal governance workflow.
6. Require exact pushed main SHA governance CI success.
7. After CI success, publish a matching READY pair on gpt-dispatch:
   - task_id JOB3-GENERAL-SOLUTION-GXM-CONCENTRATION-20260927
   - dispatch_base_commit = exact new main SHA
   - mainline_job JOB3
   - execution_scope ROADMAP_JOB
   - uses_2026_outcomes false
   - terminal token JOB3GENERAL
   - ingress points to this file or a compact task ingress
8. STOP after READY publication. Do not execute do job in the same transition action.

## Research intent after READY

Job3 only:
G participation attribution
-> I/M discrimination + loser dilution
-> bounded concentration
-> compact G × concentration causal matrix
-> lifecycle interaction check
-> 2017-2025 general-solution validation

Add/Reduce/action-count/turnover optimization belongs to Job3.5.
No Job4/5/6. No 2026. No automatic Freeze.
