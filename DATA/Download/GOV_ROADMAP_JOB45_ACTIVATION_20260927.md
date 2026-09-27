# Governance activation for Job4/Job4.5 roadmap rephase

status: TRANSITION_REQUIRED_BEFORE_READY
task_id: GOV-ROADMAP-JOB45-BENCHMARK-CAPTURE-REPHASE-20260927
task_class: architecture_review
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
mainline_job: JOB3
uses_2026_outcomes: false
execution_scope: TASK

## Purpose

Activate the already user-authorized governance task on main before publishing its READY pair.

This is activation only. It does not execute the roadmap rephase itself and does not authorize Job4 or Job4.5 execution.

## Exact starting state

Expected origin/main:
b14955b51254336d09dacebf4dccc9b0b5d230c8

Expected origin/gpt-dispatch parent before this activation ingress:
b297c9cb542d195575aae2562060c5f8fd26a887

The previously published READY for this task is invalid because main currently has a terminal COMPLETE Job3 contract. That READY has been withdrawn back to the prior COMPLETE control pair before activation.

## Required activation

After fetch and clean-worktree verification:

1. create scoped backup of:
   - CENTRAL/ACTIVE_JOB_CONTRACT.json
   - CENTRAL/MAINLINE_AUTHORIZATION.json
   - CENTRAL/CURRENT_STATUS.md
   - affected backup index

2. replace the terminal Job3 contract with an ACTIVE governance-task envelope for:
   GOV-ROADMAP-JOB45-BENCHMARK-CAPTURE-REPHASE-20260927

Required contract semantics:
- status: ACTIVE
- mainline_job: JOB3
- task scope: TASK
- objective: perform only the authorized Job4/Job4.5 roadmap rephase and benchmark-capture governance synchronization
- preserve completed Job3 evidence and JOB3FBM
- no Job4 execution
- no Job4.5 execution
- no Freeze/promotion
- no 2026
- no quarantine/archive deletion

3. synchronize MAINLINE_AUTHORIZATION:
- active_task_id = GOV-ROADMAP-JOB45-BENCHMARK-CAPTURE-REPHASE-20260927
- active_task_status = ACTIVE
- active_task_execution_scope = TASK
- mainline_job remains JOB3
- job4_authorized = false
- job4_5_authorized = false or absent until the roadmap governance task completes
- uses_2026_outcomes = false

4. synchronize CURRENT_STATUS to a concise governance-activation state:
- Job3 research remains COMPLETE
- JOB3FBM remains the substantive user gate
- this governance task is ACTIVE only to repair roadmap ownership before READY
- no later Job is authorized

5. commit/push the activation through the same approved activation pattern previously used by commit 8eb30b39cbaabe7eae2c4c682741877984d77445.
Do not weaken do_job_preflight and do not reopen completed Job3 research.

6. require exact pushed-main-SHA governance CI success.

7. STOP and report the exact new main SHA.

Do not publish READY from Codex. GPT coordinator will republish the matching READY pair bound to the exact activated main SHA after CI PASS.
