status: COMPLETE
task_id: GOV-EXECUTOR-TOKEN-EFFICIENCY-20260912
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: a2d9b1684b5b3eb0354f9894beefc144daa63fc6
dispatch_parent_commit: 419afbfda8b40a542d4b7652262af01692f64b27
mainline_job: JOB1
uses_2026_outcomes: false

use_skills: SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/backup/SKILL.md

authority:
- CENTRAL/WORKSPACE_POLICY.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/DISCUSSION_BRIEF.md
- SKILLS/data/SKILL.md
- existing do-job / dispatch tooling and its focused tests
- Job37B dispatch and checkpoint are audit evidence only; do not resume TW-G research

target:
Refactor the existing executor/dispatch governance to make executor activity observable and materially reduce repeated context/token work, without creating a second governance system or changing research/model truth.

delta:
- Preserve task lifecycle READY -> RUNNING -> COMPLETE/BLOCKED/FAILED. Add executor_status with only RUNNING and PENDING while task status is RUNNING. RUNNING means actively executing; PENDING means the executor has returned to the user and is waiting for input. PENDING is transient/zero-side-effect: no checkpoint, brief, push, or task-lifecycle transition solely because it is pending.
- Continue from PENDING resumes the same task/workspace directly, sets executor_status back to RUNNING, does not reacquire the do-job lock, and must not perform broad recovery reads when current context/workspace is intact.
- Stop means the current round is intentionally closed. Do not run brief-and-push first. Stop performs the existing check-and-push/terminal-closure responsibilities once: scoped verification, reconcile affected canonical owners, checkpoint/push, and terminal ACK. Do not misclassify a user stop as an exhausted research blocker; preserve a precise user-stopped/authorization-withdrawn reason within the existing terminal representation rather than inventing another task lifecycle state.
- Keep brief-and-push as an exceptional recovery/handoff tool for session/executor/context transfer, not a normal Pending/Continue/Stop step.
- Enforce the existing Skill-owns-HOW / dispatch-owns-WHAT and incremental-read rules. Do not duplicate rules already present in WORKSPACE_POLICY or skills. Dispatch content that already has a canonical owner must use exact path plus section/hash/filter/pointer where practical; inline only the task-specific delta, scope, boundaries, and acceptance information not already owned elsewhere.
- Add focused compliance validation/tests so a dispatch patterned like Job37B cannot silently re-inline large existing HOW/authority content. Do not impose arbitrary byte limits; validate responsibility/duplication structure instead.
- For large tables/manifests, consume the narrowest useful slice first (exact rows/section/filter/delta); escalate to full-file or broader repo reads only when the narrower authority is insufficient. Reuse the existing incremental-read architecture rather than creating a parallel read system.
- Replace open-ended mega-job execution guidance with bounded dependency/source-family execution units when work spans many shared source families. Parallel agents are optional, not default: use them only for genuinely independent scopes without substantial shared-context or write overlap. Do not hard-code an agent count.
- Verification policy: use focused tests/replay during intermediate source-family work; reserve full-system/full-ledger replay for phase/terminal gates or when a dependency change requires it. Preserve correctness gates; do not weaken PIT/source/model validation.
- Acquisition routing: user/GPT attachments continue through gpt-dispatch/DATA/Download. Codex network acquisition must not use Windows Downloads or other paths outside RUN_TWO_ROOT as a staging lane. Exploratory/unaccepted acquisition may use a controlled local temporary lane inside RUN_TWO_ROOT; accepted durable source raw may go directly to DATA/raw with provenance/hash. Do not force durable raw through an unnecessary extra copy stage.
- Managed TEMPORARY is non-blocking by default. Presence alone must not block a later job. Only unmanaged, ownership-ambiguous, conflicting, or active-owned temporary state may block task start. Reuse the existing TEMPORARY manifest model when present; do not require TEMPORARY to be empty at terminal closure. This must not weaken tracked-worktree cleanliness or evidence preservation.
- Fix do-job preflight observability: remote dispatch metadata must be fetched/read before a local dirty-worktree STOP is reported, so a hygiene blocker cannot cause stale dispatch-state reporting. This must not weaken the clean-worktree execution gate or mutate the worktree before that gate passes.
- Because this changes governance/workflow/authority behavior, first perform the required scoped Backup before mutation. After implementation run focused lifecycle/dispatch tests, workspace-hygiene checks, then the applicable Rule Audit. Repair any conflict caused by this patch within scope.

boundaries:
- Governance/tooling only. Do not resume Job37B or acquire remaining TW-G sensors.
- Do not change Monster50, Rapid20, TW-G formulas, weights, thresholds, pool semantics, PIT standards, allocation, NAV, performance, or release logic.
- Job2 remains unauthorized; 2026 remains sealed; Run One remains read-only.
- Do not delete Job37B evidence or the retained Windows Downloads files as part of this task.
- Do not create a new manifest/state machine/read architecture when the existing owner can be extended.

acceptance:
- Existing task lifecycle remains intact and executor RUNNING/PENDING semantics plus Continue/Stop behavior are deterministic and tested.
- Pending has zero governance side effects; Continue resumes without new lock/broad reread; Stop performs one terminal check-and-push closure without prior brief-and-push.
- Job37B-style HOW/authority duplication is prevented by focused dispatch compliance checks while exact task-specific deltas remain expressible.
- Narrow pointer/filter reads, bounded execution guidance, focused-vs-full verification, and acquisition staging boundaries are represented in their existing canonical owners without duplicated policy text.
- Managed non-conflicting TEMPORARY does not block a later job merely because files exist; unmanaged/conflicting temporary state still blocks safely.
- Dirty-worktree preflight still blocks execution but reports current remote dispatch state rather than stale local tracking state.
- Backup exists; focused tests pass; workspace hygiene passes or reports only explained pre-existing items; Rule Audit reports no unresolved conflict introduced by this task.
- Push the completed governance checkpoint to main and publish terminal dispatch ACK.

completion: GOV_EXECUTOR_TOKEN_EFFICIENCY_COMPLETE | GOV_EXECUTOR_TOKEN_EFFICIENCY_BLOCKED | GOV_EXECUTOR_TOKEN_EFFICIENCY_FAILED
