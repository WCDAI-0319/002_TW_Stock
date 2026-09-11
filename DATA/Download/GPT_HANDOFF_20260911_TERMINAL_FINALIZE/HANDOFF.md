# Job39 Terminal Finalize + Known Blocker Memory

Task: `GOV-TERMINAL-FINALIZE-KNOWN-BLOCKER-20260911-39`
Main base: `31e1e369f39fc42064518a42a960a32abc0ce2ca`

## Root cause

Job37 locally printed `BLOCKED`, but main remained clean and `origin/gpt-dispatch` stayed `READY`. `tools/ack_dispatch.ps1` only ACKs after durable evidence already exists; there is no deterministic finalizer that requires result creation, commits/pushes main, ACKs/pushes dispatch, verifies both remote refs, then authorizes terminal output. `check and push` cannot repair a run that created no tracked result.

## Required repair

1. Add one small terminal-finalize path/tool. For `COMPLETE` and `BLOCKED`, terminal status is not valid until all are true: durable result/evidence exists on main, relevant tracked changes are committed, `origin/main` contains the checkpoint, `gpt-dispatch` is ACKed to the same terminal status, ACK is pushed, and both remote refs are re-read/verified.
2. Any failure before the final remote verification must return/report `NOT_TERMINAL` with the exact failing stage. It must never print a user-facing `STATUS: COMPLETE` or `STATUS: BLOCKED` first and try to persist later.
3. Require durable evidence for both terminal states. BLOCKED evidence must contain task id, exact blocker, completed work, remaining work, and resume/decision requirement. COMPLETE evidence must contain task id and completion evidence.
4. Keep `ack_dispatch.ps1` single-purpose if practical; prefer one wrapper/finalizer over duplicated terminal SOP in handoffs. Update only the minimal policy/agent/tool docs needed so executors must use it.
5. Add a tiny machine-readable known-blocker registry keyed by exact `task_id`. Preflight automatically STOPs an exact task whose registry status is active. Unknown/unrecorded source reachability remains executable; do not create a large Source Reachability Matrix or mandatory source audit.
6. Record current `JOB1-TWG-40-SENSOR-RECOVERY-CLOSURE-20260911-37` as a non-terminal HOLD/SUPERSEDED known blocker under the explicit `FREE_ONLY` policy: free-source reachability must be reviewed before re-arm. Do not label the lost local observation as a durable research `BLOCKED` result.
7. A resolved registry row must be clearable/markable resolved before the same task can be re-armed.

## Tests / acceptance

Add focused regression tests proving at minimum:
- missing terminal evidence => `NOT_TERMINAL`, no ACK;
- main push failure => `NOT_TERMINAL`, no terminal ACK;
- ACK/push or remote verification failure => `NOT_TERMINAL`;
- success => main remote evidence + matching dispatch terminal ACK before terminal success output;
- exact active known blocker => preflight STOP;
- unknown task or resolved blocker => normal eligibility continues;
- existing Job38 preflight read-only guarantees remain intact.

Run focused governance tests, full repo tests, `git diff --check`, and rule/workspace audits required by current policy. Preserve Job1/2026 authorization. No model/data research.

Terminal output for this governance task must itself obey the new finalize path.
