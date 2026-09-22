# Executor State Sync Hotfix — 2026-09-23

status: ACTIVE_CONTROL_PLANE_HOTFIX
applies_to: JOB3-THIRD-REVISION-COUNTERFACTUAL-IDENTIFICATION-20260922
execution_scope: ROADMAP_JOB

## Problem

The repo can remain at:
- status: RUNNING
- executor_status: ACTIVE

after the Codex execution turn has already returned control to the user.

This is a protocol violation and causes false evidence of background execution.

The project already defines:
- ACTIVE = executor is continuing in its present control flow;
- INTERRUPTED = unavoidable session ending / resumable execution boundary;
- no background daemon/watcher/service exists.

Therefore RUNNING/ACTIVE must never be used as a proxy for background work.

## Immediate invariant

Before ANY user-facing response while the Job is non-terminal:

1. If execution will genuinely continue in the same control flow without
   returning control, executor_status may remain ACTIVE.

2. If control is about to return to the user for any reason while the Job is
   unfinished, the executor MUST FIRST persist:
   - executor_status: INTERRUPTED
   - executor_note with exact reason
   - the latest remotely-confirmed main SHA in the note or checkpoint evidence.

3. The executor MUST NOT say:
   - "正在執行"
   - "currently running"
   - "will automatically continue"
   - "next step is underway"
   after returning control unless a real background service exists. None exists
   in this repo.

4. A user-facing progress message while repo state is still ACTIVE is a
   lifecycle protocol violation.

## Resume behavior

On Continue of the same RUNNING Job:
- use the existing RUNNING lock;
- do not run a second preflight;
- transition INTERRUPTED -> ACTIVE;
- read the latest remote main SHA and the latest runtime sidecars;
- resume from durable evidence/checkpoint only;
- do not infer unpushed local work as complete.

## Durable checkpoint rule

Any claim that a research step is COMPLETE must have at least one of:
- a pushed main commit containing the result/evidence;
- a pushed durable artifact referenced by the active task.

If work exists only in local memory/worktree:
- describe it as LOCAL_UNPUSHED;
- do not let control-plane state imply remote completion.

## Current synchronized truth

At time of this hotfix:
- gpt-dispatch task remains RUNNING;
- executor_status is synchronized to INTERRUPTED;
- last remotely confirmed main SHA:
  1cd35bdcb629a692116effc8785ae9c2a7c4380a
- any claimed NO_ADD replay progress after that SHA is not yet durable remote
  evidence and must be recovered/revalidated on resume.

## Required permanent repair during the next executor turn

Before resuming strategy research, implement and test a permanent lifecycle
repair on main:

1. Add a helper that records a resumable turn boundary before any intentional
   user-facing return on a non-terminal RUNNING job.
2. Persist the latest remote/main checkpoint SHA in executor state.
3. Extend lifecycle tests to prove:
   - ACTIVE cannot be left behind after an intentional turn boundary;
   - INTERRUPTED preserves the same RUNNING lock;
   - Continue restores ACTIVE;
   - terminal ACK still clears activity metadata.
4. Update WORKSPACE_POLICY / README only as needed to make this mechanically
   enforceable, not merely advisory.
5. Do not introduce a daemon, watcher, or false background service.
6. After the governance repair passes tests, resume H03 from the latest durable
   checkpoint and continue Job3.

This hotfix is control-plane authority for the currently RUNNING Job and does
not authorize 2026 access or a new Job.


## Hotfix v2 — root cause after first repair

The first permanent repair on main at
`2d35ab1411245054e011ec1a38eabd53012687c5` is insufficient.

It added `record_executor_boundary.ps1` and checkpoint persistence, but there is
no platform-level response hook that forces that helper to execute before every
Codex user-facing return. Therefore Codex can still:
1. resume and persist ACTIVE;
2. perform local work;
3. return a progress message;
4. leave durable gpt-dispatch state falsely ACTIVE.

This exact failure happened again after 2d35ab.

### Safe semantic rule until a real response hook exists

For this repository, a completed non-terminal Codex response MUST be interpreted
as a session boundary. It is not evidence of background execution.

The executor MUST NOT claim work is "currently running" after returning control.

The durable source of research truth is:
- pushed main evidence/checkpoint;
- not prose about local in-progress work.

### Required second repair

Before further H03 research, repair lifecycle semantics so the control plane
fails conservative rather than falsely live.

Minimum acceptable design:
- outer `status: RUNNING` remains the Job lock;
- user-visible liveness must not be inferred from durable `executor_status: ACTIVE`;
- any non-terminal returned response must be treated as detached/interrupted
  unless a real externally observable execution/heartbeat mechanism exists;
- do not introduce or simulate a fake heartbeat/background service;
- update README/WORKSPACE_POLICY/tests to make the distinction explicit;
- add regression evidence reproducing the post-2d35ab stale-ACTIVE case and
  proving the chosen conservative behavior.

If the platform cannot provide a response hook, document that limitation
explicitly and remove any workflow claim that the repo can reliably know
real-time executor liveness after a chat turn ends.

Current truth after the reproduced failure:
- Job: RUNNING
- executor: INTERRUPTED / detached
- latest durable main: 2d35ab1411245054e011ec1a38eabd53012687c5
- H03 opening-exposure fix/replay progress reported after 2d35ab is local
  unpushed work and must be recovered/revalidated on resume.
