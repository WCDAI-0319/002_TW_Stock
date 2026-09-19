status: BLOCKED
task_id: GOV79R-JOB-SCOPED-AUTO-CHAINING-AND-JOB2-RESUME-20260919
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 807bb34afb70872ddb6dbe1a0c6854c81560d69e
dispatch_parent_commit: fa9d37d21e0817745dd12c38e96742e573358c54
mainline_job: JOB2
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOBCONTROLLER
use_skills: SKILLS/research/SKILL.md,SKILLS/data/SKILL.md,SKILLS/optimize/SKILL.md,SKILLS/validation/SKILL.md,SKILLS/profit_sum/SKILL.md,SKILLS/performance/SKILL.md,SKILLS/backup/SKILL.md,SKILLS/rule_audit/SKILL.md,SKILLS/workspace-hygiene/SKILL.md
additional_skills: global:diagnosing-bugs,global:tdd,global:implement,global:code-review

objective:
Convert execution from task-scoped stop/start behavior to Job-scoped autonomous execution, then immediately use that workflow to resume active Job2. One user invocation of do job should keep the same outer RUNNING lock and advance the active Roadmap Job through internal work units until a genuine user gate, genuine all-paths-exhausted Job blocker, Job completion, or unavoidable execution exception. Internal block/task checkpoints must not automatically become user-facing stops.

design_principle:
Do NOT create a daemon, watcher, background service, new agent tier, parallel control plane, or another active authority file unless strictly necessary. CENTRAL/ACTIVE_JOB_CONTRACT.json is the Job Controller decision envelope. The outer gpt-dispatch transaction is the Job-run lock. Internal work units are traceable checkpoints/evidence, not separate READY/RUNNING/ACK transactions unless a future explicit user decision changes this design.

user_intent:
- "do job" should mean advance the active Roadmap Job, not merely finish one micro-dispatch.
- Fine-grained internal units remain useful for traceability, rollback, results, tests, and attribution, but are not user gates.
- An internal path being BLOCKED does not mean the block/Job is BLOCKED if another authorized in-envelope path remains.
- GPT/coordinator planning/user decisions remain outside the Codex execution loop; Codex must not recreate questionnaire/HITL for in-envelope work.
- User should normally see the Job again only at Freeze/irreducible trade-off/cross-Job transition/2026 opening/true architecture-frozen-boundary decision, or when every productive in-envelope path is genuinely exhausted.

PHASE 1 ??JOB-SCOPED EXECUTION CONTRACT

A. Authority semantics
Update the smallest current authorities/tools/tests needed so all agree:
1. ACTIVE_JOB_CONTRACT is the sole Job-level Decision Envelope/controller authority.
2. A Job-scoped dispatch may declare execution_scope: ROADMAP_JOB.
3. The outer dispatch task_id is a Job-run transaction/lock. It remains RUNNING/ACTIVE across internal work units.
4. Internal work units may have IDs, result sections, checkpoint commits, test records, and status such as PASS/FAILED_PATH/BLOCKED_PATH, but these are not gpt-dispatch terminal states.
5. Internal COMPLETE is a checkpoint, not a reason to yield to the user.
6. Internal BLOCKED_PATH requires the executor to enumerate remaining authorized alternatives and continue another path when one exists.
7. Outer BLOCKED is legal only when all currently actionable in-envelope alternatives relevant to the Job prerequisite are exhausted, or all remaining paths depend on genuinely unavailable external evidence/input and no other productive in-envelope work can advance the Job.
8. A short-lived external result such as exact-SHA CI pending remains INTERRUPTED; a future publication/date that does not yet exist may support a genuine evidence BLOCKED only after all present alternatives are exhausted.
9. PENDING remains only for a reserved-user/outside-envelope decision.
10. Architecture-review DUE remains deferred and must not interrupt an ACTIVE Job run.

B. No micro-dispatch chaining requirement
Do not solve this by having Codex manufacture new gpt-dispatch READY tasks or mutate coordinator-owned dispatch prose.
Instead, make the normal pattern:
outer Job-scoped dispatch -> internal work-unit loop under same RUNNING lock -> one outer terminal ACK.
The coordinator may still issue task-scoped dispatches when explicitly appropriate, but Roadmap Job execution should prefer Job scope.

C. Blocking/exhaustion contract
Define a concise evidence requirement for an outer BLOCKED:
- blocked prerequisite/objective;
- attempted in-envelope paths;
- outcome of each path;
- unattempted paths and why each is not actionable / outside envelope / requires unavailable future evidence;
- exact evidence needed to unblock;
- proof that no other current in-envelope productive path can advance the Job.
A single failed URL, unavailable provider, pending forward capture, one source family, or one failed Candidate is never sufficient by itself when alternatives remain.

D. do-job semantics
Update documentation/tooling/tests as minimally necessary so "do job" for execution_scope ROADMAP_JOB means continue the current active Job under its Contract rather than intentionally stop at each internal task boundary.
Do not break existing TASK-scoped dispatch compatibility.

E. Tests
Add focused regression coverage proving at least:
- ROADMAP_JOB dispatch can remain one RUNNING transaction through multiple internal checkpoints.
- internal COMPLETE does not require terminal ACK.
- BLOCKED_PATH with a declared remaining authorized path cannot outer-terminalize BLOCKED.
- outer BLOCKED requires alternatives-exhausted evidence.
- PENDING still requires outside-envelope/reserved user decision.
- TASK-scoped legacy behavior remains compatible.
- coordinator-owned planning is not recreated on Codex side.
- no daemon/watcher/new control-plane authority is introduced.

PHASE 2 ??USE THE NEW CONTROLLER IMMEDIATELY FOR JOB2

After Phase 1 local tests/audits pass, DO NOT terminalize merely because the controller implementation is complete. Continue the SAME RUNNING outer transaction into active Job2 using CENTRAL/ACTIVE_JOB_CONTRACT.json.

Job2 north-star objective:
With Job1 frozen alpha rules unchanged, 2026 sealed, PIT-safe/real-world executable inputs only, optimize the Job2 stacking/safety/capital/portfolio system so that for each calendar year 2017-2025 an independent NT$1,000,000 starting capital produces the strongest defensible year-end wealth/result, while controlling unacceptable MDD, fragility/overfit, capital inefficiency, and execution infeasibility. Secondary diagnostics explain this primary objective; they do not replace it.

CURRENT PREREQUISITE ??BLOCK A / FORMAL G:
The current state is NOT yet a genuine all-paths-exhausted Job blocker merely because P5.1 awaits a second forward capture.
Resume P5/P7 closure and exhaust currently actionable authorized alternatives.

Known current evidence:
- Candidate B requires P5 >= 4.8/12 and P7 >= 3.2/8 valid weight over the required share of a complete year.
- P5.1 historical MOPS replay exists; first forward capture exists but is not yet continuous-forward-chain certified.
- P5.1 alone = 2.5/12.
- JOB2A5 identified other unresolved original paths including P5.3, P5.5, P5.8 and P7.1/P7.2/P7.3/P7.4/P7.5/P7.7/P7.8/P7.9, plus frozen semantic-break slots that must remain NA unless exact semantics can be restored.
- Existing semantic-equivalent proxy authority remains available under ACTIVE_JOB_CONTRACT when exact mapping/timing/units/continuity/revision/forward reproducibility are proven.

Required Block-A continuation behavior:
1. Build a current path ledger for every P5/P7 sensor that could contribute to the required weights. Mark ACTIONABLE_NOW / FUTURE_EVIDENCE_ONLY / SEMANTIC_BREAK / EXHAUSTED / OUTSIDE_ENVELOPE with evidence.
2. Do not wait on P5.1 while other ACTIONABLE_NOW paths exist.
3. Pursue actionable exact/official or authorized semantic-equivalent source chains in priority order based on expected coverage contribution, source authority, historical availability, and closure cost.
4. Primary/official deterministic sources preferred. Alternate/proxy paths require explicit sensor mapping, timing, scale, continuity, revision, universe/taxonomy, historical interval, and forward reproducibility evidence.
5. Apply the approved continuous-forward-chain historical doctrine; never favorable-fill unknowns.
6. After each meaningful closure batch, update DATA trust only where justified and recompute Candidate-B pool/year/row readiness.
7. Continue until either:
   a) Candidate B formal G release passes -> materialize formal G ledger and immediately proceed to B-G; or
   b) every present in-envelope P5/P7 path that can materially contribute is exhausted/unavailable -> outer Job2 may become evidence-backed BLOCKED under the new alternatives-exhausted contract.
8. A provider WAF failure alone is a path failure, not a Job blocker; try alternate official endpoints, archived official bulk, semantic-equivalent authorized sources, or other sensors when allowed.
9. Do not weaken Candidate B breadth or G semantics merely to pass.

IF BLOCK A RELEASES ??CONTINUE B-G WITHOUT USER STOP:
Use the integrated workflow from GOV78R:
research/data -> optimize -> Candidate -> validation -> profit_sum/performance as applicable -> recursive optimize when evidence warrants -> finalist Candidate(s).

B-G authority:
- Job1 Monster50/Rapid20 Select/Entry/Profit/Exit frozen rules are immutable here.
- Job2 may recursively cross-compare/backtrack/retune/recombine B-G within Job2 ownership.
- G remains outer market-safety/exposure permission under current architecture; do not cross back into frozen Job1 alpha/G-conditioned alpha behavior reserved to Job4.
- Candidate creation/validation/comparison is autonomous; Freeze remains user-owned.
- Real-world facts/fees/taxes/available-at/executable prices/settlement/slippage are evidence constraints, not performance knobs.
- Within feasible reality, allocation/sizing/execution policy may be optimized for integrated outcomes.

B:
Optimize causal stacking/cross-lane confirmation with frozen Job1 outputs.

C:
Optimize Crash candidates using forward-generated/PIT-safe state/permission architecture; assess protection, false positives, missed upside, MDD.

D:
Optimize Recovery jointly with Crash/G evidence; assess recovery delay, false recovery, missed upside.

E:
Optimize Allocation/M and branch priority inside G/Crash limits; G does not exceed/replace current architecture role.

F:
Optimize sizing/add/reduce, never beyond G cap; no leverage/short directional/derivatives directional exposure.

G:
Build executable daily NAV and apply SKILLS/profit_sum/SKILL.md YEARLY_RESET:
2017..2025 each start NT$1,000,000 independently; primary output for every year = year-end value + yearly return.
Secondary: MDD, utilization, idle cash, opportunity loss, turnover, exposure, crash false positives, recovery delay, missed upside, robustness/execution.

Recursive loop:
Use full-stack profit_sum/performance evidence to revisit B-G candidates where justified. One local winner need not remain globally optimal. Preserve attribution with small reproducible deltas while allowing cross-block iterative search. Stop the optimization loop when the Pareto frontier/robust region is materially stable and further search adds little information/value; do not chase trivial CAGR noise indefinitely.

FINAL JOB2 USER GATE:
Only after Job2 conclusion package exists:
- integrity/PIT status;
- primary 2017-2025 NT$1M -> year-end table;
- up to 3 meaningful finalists only if genuine trade-offs remain;
- MDD/utilization/robustness/execution/risk comparison;
- concise B-G attribution;
- recommendation;
- exact Freeze/cross-Job decision required from user.
Do not Freeze or enter Job3 without user decision.

skills_integration:
Use project-local TW_Stock skills as domain procedures. Use global diagnosing-bugs/TDD/implement/code-review as supporting HOW where applicable. Do not create new domain skills.

outputs:
- minimal Job-scoped controller/lifecycle authority and tooling/tests
- RESULTS/GOV79R_JOB_SCOPED_AUTO_CHAINING_AND_JOB2_RESUME_20260919.md
- internal Job2 work-unit evidence/checkpoints as needed without new gpt-dispatch terminal transactions
- updated CURRENT_STATUS only at durable checkpoints/outer terminal
- if Job2 reaches conclusion: full Job2 conclusion package
- if truly blocked: alternatives-exhausted blocker matrix

verification:
- focused controller lifecycle tests
- dispatch/terminal regression tests
- rule audit
- repository ownership audit
- model/reference/dependency audits where touched
- git diff --check
- workspace hygiene
- no 2026 strategy outcome leakage
- exact final main SHA governance.yml SUCCESS before ONE outer terminal ACK

completion:
GOV79R_JOB_CONTROLLER_AND_JOB2_COMPLETE
GOV79R_JOB_CONTROLLER_AND_JOB2_BLOCKED
GOV79R_JOB_CONTROLLER_AND_JOB2_PENDING_USER
GOV79R_JOB_CONTROLLER_AND_JOB2_FAILED

interruption_rule:
Do not yield merely because Phase 1 controller work completed, an internal work unit completed, one source path failed, one Candidate failed, one block checkpoint finished, or a new internal next step is obvious. Remain ACTIVE and continue.
PENDING only for exact reserved-user/outside-envelope decision.
INTERRUPTED only for genuine short-lived external result/CI or unavoidable execution interruption.
BLOCKED only after alternatives-exhausted evidence proves no current in-envelope productive path can advance the active Job prerequisite.
