# Current Status

mainline_status: JOB4__TASK_COMPLETE__PRE_JOB45_GOVERNANCE_REPAIR
job_status: JOB4__ACTIVE
task_status: TASK_COMPLETE
job_complete: false
next_job_gate: GOVERNANCE_REPAIR_THEN_USER_JOB4_TO_JOB4_5_DECISION
terminal_status_sync_token: JOB4CAPROT1

## Current truth

- `JOB4-CAPITAL-ROTATION-REOPEN-20261002` is durably COMPLETE on main `deac20aa9712d5fe5fb1ea9649b818edc0970eda`.
- Matching COMPLETE ACK is `gpt-dispatch@78057f3e8ae7a71cd3ce53d6df741503dcac9b69`; consumed task transport was retired at `gpt-dispatch@8a5743d8bf2873f7b9d18b64aa5084300be26a29`.
- `CENTRAL/ACTIVE_JOB_CONTRACT.json` is terminal COMPLETE for that Task. Job4 remains the current mainline; Job COMPLETE is not asserted by this state sync.
- Current user authority (2026-10-05): execute and validate the governance-fix plan first. Do not start Job4.5 research or transition Job4 -> Job4.5 until a fresh explicit user decision after governance validation.
- Research remains PIT_PROXY/PIT_UNVERIFIED with disclosed annual 0050 deficits, cost/downside, fractional-fill, exact-final-wallet, D72 and source limits. 2026 remains sealed. Freeze, production, Job5 and Job6 remain unauthorized.

## Canonical evidence

- Task contract: `CENTRAL/ACTIVE_JOB_CONTRACT.json`
- Human terminal evidence: `RESULTS/JOB4-CAPITAL-ROTATION-REOPEN-20261002.md`
- Machine terminal manifest: `RESULTS/JOB4-CAPITAL-ROTATION-REOPEN-20261002.json`
- Current authority: `CENTRAL/MAINLINE_AUTHORIZATION.json`
- Roadmap / backlog: `CENTRAL/ROADMAP.md`, `CENTRAL/OPEN_PROBLEMS.md`
- Active control plane: `origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md` and `CENTRAL/CODEX_JOB_STATE.md`

Historical checkpoint narrative is retained in Git/RESULTS and is not duplicated here.

## Current governance work

Execute one bounded pre-Job4.5 governance simplification/repair task covering the approved G0-G10 P0 set plus natural-node logical cleanup G11-G14. Preserve scientific correctness guards. Physical Git history/pack rewriting is not part of the same repair task; only measure whether it is justified.

## Next gate

1. Complete the governance repair and all relevant regression / exact-SHA CI / matching ACK validation.
2. Return to the user with the verified result and the explicit Job4 -> Job4.5 transition decision gate.
