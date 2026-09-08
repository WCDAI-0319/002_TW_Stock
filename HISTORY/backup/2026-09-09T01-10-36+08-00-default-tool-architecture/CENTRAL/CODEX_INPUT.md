# Codex Input

Status: ACTIVE

## Task

`JOB_0_PLANNING_REBOOT_INTAKE`

## User Approval

User approved bootstrap completion, checkpoint/push of user-gate state, transition through `JOB_0_READY`, and Job 0 start.

## Scope

Execute Job 0 only.

Job 0 must:

- understand Run One
- recover validated contracts
- audit data
- audit skills
- propose Run Two architecture
- establish Job 1-5 contracts
- expose decisions/blockers

Job 0 must not:

- tune models
- run formal strategy backtests
- use 2026 strategy outcomes
- mutate Run One
- mutate governance unless explicitly required and approved

## Evidence Roots

- `RUN_TWO_ROOT = TW_Stock`, write allowed
- `RUN_ONE_EVIDENCE_ROOT = C:\Users\User\Desktop\OPEN_AI\飆股`, read-only

## Required Work Plan

1. Contract Inheritance Sweep across Data sanity/PIT, Universe, Select, Entry, Profit, Exit, G/Market Safety, Crash State, Crash Permission, Recovery, Allocation/M, Information/I, Sizing, Execution, Benchmark, and version/module ownership.
2. Data Meaningfulness Audit using `DATA/DATA_CATALOG.md` classifications.
3. Skill Inheritance Audit for Run One skill candidates: backup, cleanup-research-artifacts, data, optimize, performance, profit_sum, release, research, rule_audit, workspace-hygiene.
4. Source/PIT gap map.
5. Run Two architecture proposal.
6. Job 1-5 contract finalization.
7. Job 0 conclusion package.

## Stop State

Stop at `JOB_0_AWAITING_USER_DECISION`.
