status: USER_AUTHORIZED_REOPEN
task_id: GOV-AUTONOMOUS-JOB-GOVERNANCE-V2-20260930
authority_mode: GOVERNANCE_REOPEN
reopen_job: JOB4_5
mainline_job: JOB4_5
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
dispatch_base_commit: c5ff3aed2138df194506a8946adcc24493f3528a
supersedes_task_id: GOV-AUTONOMOUS-JOB-EXECUTION-CONTRACT-20260930
supersedes_ingress: DATA/Download/GOV-AUTONOMOUS-JOB-EXECUTION-CONTRACT-20260930.md

# User-authorized objective

Replace the superseded unaligned autonomous-governance READY with the final user-aligned governance contract.

This is governance/control-plane work. Do not run strategy replay inside this governance task. Do not access 2026 outcomes. Do not Freeze/promote production. Preserve historical research evidence; change canonical governance ownership and semantics prospectively and reconcile current pointers without rewriting historical RESULT evidence.

The old task `GOV-AUTONOMOUS-JOB-EXECUTION-CONTRACT-20260930` is superseded and MUST NOT execute.

# Canonical ownership after this migration

CENTRAL/SPEC.md
  -> owns project mission, Primary KPI, benchmark/finalization rules, global hard constraints, 2026 seal, and user-owned KPI-change authority.

CENTRAL/ROADMAP.md
  -> owns every Job's objective, search semantics, Job-specific constraints, completion criteria, and handoff semantics.

CENTRAL/ACTIVE_JOB_CONTRACT.json
  -> becomes a thin active-Job pointer / authorization / runtime-state record. It must NOT duplicate Job objective/search/completion rules already owned by ROADMAP or project KPI rules owned by SPEC.

CENTRAL/MAINLINE_AUTHORIZATION.json
  -> owns cross-Job/user authorization history and reserved transition authority.

CENTRAL/WORKSPACE_POLICY.md
  -> owns generic executor/supervisor mechanics, stop/resume/continuation behavior, single-writer control, and authority routing.

CENTRAL/SKILL_ROUTING_POLICY.json
  -> owns runtime/skill/Jev routing and typed Jev checkpoints.

CENTRAL/CURRENT_STATUS.md
  -> concise current state and next gate only.

gpt-dispatch/CENTRAL/CODEX_INPUT.md + CODEX_JOB_STATE.md
  -> thin task delta/runtime control pair only.

Do not create a second KPI registry, OpenClaw strategy registry, or duplicate Job contract store.

# A. SPEC — final project objective and benchmark/finalization contract

Replace the current generic Primary Objective / Annual Target semantics with the following authoritative meaning while preserving compatible investment/data constraints.

## Primary objective

Maximize realizable long-term portfolio performance over the lawful tested design space, with two co-primary reported optimization measures once portfolio compounding applies:

1. `SAME_CHAIN_CAGR` over the formal evaluation chain.
2. `FINAL_RETURN / TERMINAL_WEALTH` over the same chain.

Calendar-year returns are mandatory robustness/finalization evidence, not a replacement primary objective.

## Benchmark floor

Default benchmark remains `0050 Total Return` using matched dividend, corporate-action, calendar, mark-to-market and capital conventions.

For a Final/Freeze-eligible model:
- overall same-chain CAGR must beat 0050;
- overall Final Return / Terminal Wealth must beat 0050;
- every evaluated calendar year should also not underperform 0050.

If overall CAGR/Final Return beat 0050 but one or more individual years still underperform:
- the model is Candidate-only;
- continue lawful research/repair inside the active Job;
- do not Final/Freeze merely because aggregate performance is strong.

If all serious lawful repair/search paths are exhausted and one or more annual deficits remain:
- stop at `USER_DECISION_REQUIRED`;
- report exact losing years, deficits, aggregate advantage, attempted paths, remaining trade-offs and Jev review;
- only the user may accept the unresolved annual trade-off.

This is a Finalization gate, not permission to overfit calendar-year exceptions. Year identity, hindsight, future winner labels or year-specific branches remain prohibited.

## Performance targets

- Final expected target: `CAGR >= 50%`.
- Known research ceiling reference: approximately `85% CAGR`.
- The ~85% figure is a non-binding opportunity/reference ceiling, not a fitting target or hard acceptance gate.
- Job-specific stage floors may differ and are owned by ROADMAP.

## User-owned changes

Primary KPI/objective changes require explicit user authorization. Executors/Jev/OpenClaw may diagnose or recommend but may not change them.

## 2026 holdout

Resolve the current SPEC/ROADMAP inconsistency:
- 2026 remains sealed through Jobs 0-5.
- Job6 is the only normal stage that opens the approved 2026 interval for OOS/forward evaluation.
- No 2026 strategy outcomes may influence fitting, validation, candidate ranking, architecture selection or tuning in Jobs 0-5.

# B. ROADMAP — canonical Job3–Job6 semantics

Rewrite the active canonical Job definitions to the user-approved semantics below. Historical RESULT artifacts remain immutable evidence and are not rewritten. Where old completed research used broader/different labels, preserve it as historical evidence and reconcile lineage/pointers rather than falsifying history.

## Job3 — Independent Opportunity Alpha / Winner Coverage

Purpose:
- maximize single-investment / independent-trade return quality;
- capture / identify as many genuine winners as practical using only decision-time lawful evidence;
- do NOT pool opportunities into one competing-capital portfolio in Job3.

Primary Job3 evaluation:
- single-investment ROI/return distribution;
- winner coverage/capture;
- loser dilution/miss attribution;
- causal Select/Entry/Exit/I/M/G-interaction evidence only insofar as it improves independent opportunity quality.

Job3 completion:
- major lawful paths materially relevant to single-investment return and winner coverage are sufficiently explored;
- major loser/winner-miss causes are understood;
- Jev completion review finds no untested high-value material path;
- output is a Job4-consumable opportunity/candidate system.
Portfolio CAGR is not the Job3 completion owner.

## Job4 — Pooling / Capital Competition / Allocation

Purpose:
Take Job3 opportunities and optimize how finite capital is pooled, ranked, replaced and allocated.

Own:
- pooling/stacking;
- capital competition;
- replacement;
- concentration;
- cash usage;
- target allocation / capital routing;
- G-conditioned total deployable capital;
- same-chain compounding portfolio behavior.

Primary evaluation from Job4 onward:
- SAME_CHAIN_CAGR;
- FINAL_RETURN / TERMINAL_WEALTH;
- matched 0050 comparison;
- calendar-year return profile as robustness/finalization evidence.

YEARLY_RESET may remain a diagnostic/attribution robustness view, but it must no longer be the primary portfolio ranking owner when same-chain portfolio accounting is available.

Job4 stage completion requires:
- major material portfolio/capital-allocation paths analyzed;
- Jev completion review finds no remaining high-value material Job4 path;
- full 2017-2025 same-chain evaluation and required robustness evidence;
- `CAGR >= 30%`.

If serious lawful Job4 paths are exhausted below 30%, do not lower the floor autonomously; return `USER_DECISION_REQUIRED`.

Job4 may complete as a stage with unresolved annual 0050 deficits; such a result remains Candidate/non-Final and later Jobs must continue repair. Job4 completion is not Final/Freeze eligibility.

## Job4.5 — Action / Turnover / Execution Efficiency

Purpose:
Reduce action count, turnover, replacement churn, execution burden and modeled transaction cost while preserving Job4 return quality as much as practical.

Rules:
- daily action count has NO fixed hard cap and NO permanent Action10 governance gate;
- historical Action10 results remain historical incumbent evidence only;
- lower action burden is preferred when return is preserved;
- do not accept material CAGR/Final-Return degradation merely to reduce actions without explicit user decision;
- same-chain CAGR / Final Return and Job4 target retention remain primary economic comparisons.

Job4.5 search space is not restricted to the old fixed-architecture list. It may test lawful model/module/interaction changes inside the active Job when evidence supports them, subject to global constraints and the G special gate below.

## Job5 — Recursive Optimization

Purpose:
Starting from the best integrated model, recursively search for a stronger solution that maximizes SAME_CHAIN_CAGR and FINAL_RETURN / TERMINAL_WEALTH.

Default method:
- local/nearby optimization first for efficiency;
- when evidence/Jev identifies a credible architecture-level improvement path, architecture changes are also allowed;
- Job5 is NOT limited to bounded parameter-only fine tuning and does NOT require the Job4.5 architecture to remain fixed.

Loop:
CURRENT_BEST -> lawful mutation/hypothesis -> evaluate -> if better/structurally superior, promote as new research center -> repeat.

Normal Job5 completion requires:
- `CAGR >= 50%`;
- required robustness/finalization checks;
- no remaining high-value material lawful path according to evidence + Jev completion review.

Reaching 50% does not force an immediate stop: if high-value lawful improvement paths remain, continue.

If serious lawful paths are exhausted below 50%, do not lower the target autonomously; return `USER_DECISION_REQUIRED`.

Final/Freeze eligibility still requires the SPEC benchmark/finalization rules, including annual 0050 handling.

## Job6 — 2026 sealed OOS check

Open the approved 2026 interval once for OOS/forward evaluation of the pre-2026 finalized model.

Evaluate return/CAGR where meaningful for the interval, 0050 relative performance, MDD, capital utilization, concentration, execution behavior, G/crash/recovery behavior and failure attribution.

Do not refit Jobs 1-5 after seeing 2026. If OOS is poor, document future hypotheses and require a new user-authorized research cycle with a newly protected holdout; do not retroactively repair the tested model using 2026.

# C. Project/Job search authority

Within an authorized active Job, research/model search space is unrestricted by default:
- any module, parameter, interaction, lifecycle, allocation, sizing, selector, entry/exit, execution or architecture may be modified/tested if relevant to the Job objective;
- Candidates may be created, modified, combined, retained, rejected and research-baseline ownership may change autonomously when the choice is evidence-dominant and remains research-only.

Unrestricted search does NOT relax:
- PIT/no-hindsight;
- source/provenance requirements;
- deterministic validation;
- single-writer control;
- reproducibility/model lifecycle;
- no leverage/other SPEC hard constraints;
- 2026 seal;
- Final/Freeze/production authority;
- cross-Job authority.

Do not keep obsolete ROADMAP clauses that freeze Job4.5 architecture or prohibit Job5 architecture redesign.

# D. G special modification gate

G itself may be modified; it is no longer absolutely frozen.

Any proposed G-definition change must undergo matched 2017-2025 validation against the incumbent G, including:
- major crash/drawdown protection;
- de-risk speed;
- peak-to-exit give-up;
- orange/red activation delay;
- false positives / whipsaw;
- recovery participation/restart delay;
- normal-market opportunity cost;
- full-period return impact.

Classify:
- `G_DEFENSE_EQUIVALENT_OR_BETTER` -> may continue autonomously;
- `G_DEFENSE_TRADEOFF_REQUIRES_USER` -> user gate;
- `G_DEFENSE_INFERIOR_REJECT` -> reject.

A return improvement may not hide material structural collapse in crash protection. 2026 may not be used for this gate.

# E. Holdings / concentration constraint

From Job4 onward:
- simultaneous active holdings hard ceiling: `<= 15`;
- no minimum holding count is imposed;
- daily action count has no hard cap.

Finalization/conclusion robustness must detect non-durable jackpot concentration rather than impose a fixed minimum breadth.

Required concentration-dependence diagnostics include at least:
- Top1 / Top3 contribution to P&L;
- effect of removing the largest contributor(s);
- strongest-year dependence;
- effective number of holdings;
- persistent capital dependence on very few identities;
- cross-year identity/jackpot dependence.

A high-return result primarily sustained by an extreme few-stock jackpot or one exceptional year is Candidate-only. If repair/search cannot remove that dependence without a material trade-off, return USER_DECISION_REQUIRED.

# F. ACTIVE_JOB_CONTRACT — slim ownership migration

The current huge `CENTRAL/ACTIVE_JOB_CONTRACT.json` duplicates ROADMAP/SPEC truth. Migrate it to a thin schema.

It should retain only fields necessary to identify and execute the current Job instance, such as:
- schema/version;
- active_job / mainline_job;
- status;
- authorization/pointer to MAINLINE_AUTHORIZATION;
- roadmap_section/pointer;
- current_task/runtime state;
- base commit / control identifiers where needed;
- uses_2026_outcomes;
- explicit user-authorized instance overrides by pointer only when truly necessary.

It must NOT be the sole owner of:
- Primary KPI;
- Job objective;
- Job search-space definition;
- Job completion rules;
- global reserved gates;
- duplicated historical research narrative.

Change WORKSPACE_POLICY wording that currently calls ACTIVE_JOB_CONTRACT the sole Job Decision Envelope. The effective Decision Envelope becomes the composed canonical authority:
`SPEC + ROADMAP(active Job) + MAINLINE_AUTHORIZATION + thin ACTIVE_JOB_CONTRACT + task delta`.

Preserve enough compatibility adapters/tests so existing tooling fails closed rather than silently misreading the slim contract.

# G. Same-Job autonomous continuation

Mode A is user-authorized.

Task completion is NOT Job completion.

Codex:
- while alive/ACTIVE, owns continuous execution and should diagnose, repair, test, compare, reject/create candidates and continue lawful work without yielding for ordinary in-envelope issues.

OpenClaw:
- persistence/recovery/supervision only;
- not a second research authority or writer;
- may trigger READY -> do job;
- may monitor RUNNING but never steal the lock;
- may resume recoverable INTERRUPTED work;
- may wait/recheck CI/external dependencies;
- may publish/trigger the next same-Job thin READY when the continuation resolver says it is lawful;
- may recover from runtime/session loss;
- may not mutate main directly or invent authority.

Manual Codex entry and OpenClaw entry must resolve identical permissions from identical repo state.

# H. Stop conditions

Do NOT stop because:
- a task completed;
- a Candidate failed;
- a bug/test failed;
- several iterations did not improve;
- context/session is inconvenient;
- CI is still pending.

A Job may stop only for:
1. `JOB_OBJECTIVE_SATISFIED`;
2. `EXHAUSTED_IN_ENVELOPE` with evidence that serious lawful paths are exhausted;
3. `RESERVED_USER_DECISION`;
4. `EXTERNAL_WAIT_OR_DEPENDENCY` (recoverable INTERRUPTED, not Job COMPLETE);
5. `UNREPAIRABLE_GOVERNANCE_OR_SOURCE_CONFLICT` with exact evidence.

Job-specific completion floors remain authoritative:
- Job4 >=30% CAGR after its material paths are complete;
- Job5 >=50% CAGR for normal completion;
- Final/Freeze benchmark/yearly rules remain separate and stricter.

# I. Notification / reserved user gates

Normal bugs, retries, CI waits, Candidate failures, reruns and same-Job next tasks do not notify the user.

Notify / stop for user only when material action requires user authority, including:
- Primary KPI/objective change;
- cross-Job transition;
- 2026 access outside Job6 or opening Job6;
- Final/Freeze/production promotion;
- G material defense trade-off (`G_DEFENSE_TRADEOFF_REQUIRES_USER`);
- inability to satisfy Job4 30% floor after exhaustion;
- inability to satisfy Job5 50% target after exhaustion;
- aggregate model wins 0050 but annual deficits remain after serious lawful repair paths are exhausted;
- new paid source/credential;
- unique evidence deletion / irreversible action;
- unresolved material architecture/strategy trade-off with no evidence-dominant choice;
- ASTRA_XHIGH / ASTRA_MAX / PRO activation.

Do NOT reserve ordinary research-baseline adoption or evidence-dominant same-Job Candidate choice. Those are in-envelope research actions.

# J. Next-task generation with mandatory Jev advisory

At every task terminal where the Job is not already clearly complete or externally blocked:

1. Collect lawful candidate next actions from terminal result, CURRENT_STATUS, ROADMAP, RESEARCH_KNOWLEDGE_REGISTRY, attribution/blockers and unresolved interactions.
2. Deterministic authority filter first. Exclude out-of-Job, reserved, closed-by-evidence, duplicate fingerprint, missing-prerequisite and hard-constraint-violating paths.
3. Invoke Jev on the lawful set to judge:
   - should this action be done;
   - priority/order;
   - expected value;
   - bottleneck relevance;
   - information gain;
   - effort/cost;
   - dependencies;
   - uncertainty;
   - recommended runtime.
4. Codex technical-feasibility check:
   - source/code/data readiness;
   - runtime;
   - acceptance evidence;
   - rollback/recovery.
5. OpenClaw/control plane may publish the highest-priority lawful thin READY.

Typed Jev dispositions:
- `DO_NOW`
- `DEFER`
- `NO_ACTIONABLE_VALUE`
- `CLOSED_BY_EVIDENCE`

`CLOSED_BY_EVIDENCE` requires deterministic corroborating evidence; Jev alone may never permanently close a material research path.

Jev permission boundary:
- deterministic guards always outrank Jev;
- Jev ranks/advises only within the lawful set;
- it cannot alter KPI, scope, 2026 seal, Final/Freeze, source/PIT truth or user gates.

If Jev capability is temporarily unavailable, record the failed/unavailable invocation and use deterministic fallback for continuity, but do NOT convert Jev unavailability into evidence that a path is exhausted/closed.

Update SKILL_ROUTING_POLICY/checkpoint evidence so this next-task Jev review is explicit, typed and auditable rather than only an optional multi-path convenience.

# K. Thin next-task dispatch

A same-Job continuation READY should describe only the bounded delta:
- task_id;
- mainline_job;
- roadmap/spec authority pointers;
- one bounded goal;
- affected scope;
- acceptance evidence;
- required skill/runtime;
- base commit/hash;
- rollback/recovery note when relevant.

Do not re-inline the entire Job contract/KPI/history into each CODEX_INPUT.

Before publishing, validate:
- same Job;
- no reserved gate crossed;
- unique task/evidence fingerprint;
- measurable acceptance evidence;
- lawful dependency ordering.

# L. Deterministic continuation resolver

Implement/extend one deterministic resolver that consumes canonical state and returns a typed supervisor action without mutating main:

- `START_READY`
- `MONITOR_RUNNING`
- `RESUME_INTERRUPTED`
- `WAIT_EXTERNAL_OR_CI`
- `PUBLISH_NEXT_SAME_JOB_READY`
- `USER_GATE`
- `JOB_COMPLETE`
- `BLOCKED_EXHAUSTED`
- `REJECT_CONFLICT`

Return machine-readable reason, evidence pointers/fingerprint and notification requirement.

Permission is deterministic. Jev is used after the lawful candidate set exists, not to override permission.

# M. Preserve compatible existing governance

Retain unless directly contradicted above:
- main canonical truth / gpt-dispatch control plane;
- single writer;
- READY -> RUNNING lock;
- exact base/hash validation;
- PENDING only for true user decisions;
- INTERRUPTED only for recoverable external/runtime waits;
- PIT/no-hindsight/source/data-trust rules;
- backup before governance mutation;
- workspace hygiene/rule audit;
- Research Knowledge Registry inheritance;
- model lifecycle/provenance completeness;
- agent reuse-first;
- no leverage;
- no second OpenClaw controller;
- automatic runtime profiles LUNA_LOW/LUNA_MEDIUM/SOL_HIGH/SOL_XHIGH/ASTRA_HIGH;
- ASTRA_XHIGH/MAX/PRO user-only.

# N. Current-state reconciliation

Current canonical main before this governance task:
`c5ff3aed2138df194506a8946adcc24493f3528a`.

Current main authorization has no active task, Job4.5 authorized, Job5/6 false, 2026 false.

The previous Job4.5 terminal user gate was partly caused by old reserved research-baseline/fixed-architecture semantics. During migration:
- do not fabricate a strategy result;
- do not replay strategy inside this governance task;
- re-evaluate the current next gate under the NEW canonical authority after migration;
- if the only blocker is an old rule that this migration explicitly removes (for example evidence-dominant research-baseline adoption being user-reserved), do not preserve that stale gate;
- if a genuine remaining reserved user decision exists under the new rules, keep USER_GATE;
- otherwise the resolver may publish the next same-Job Job4.5 thin READY after this governance task reaches a valid terminal COMPLETE.

This permission to publish a next READY is not permission to execute strategy research inside the governance task itself.

# O. Repo-difference reconciliation checklist

Explicitly repair at least these known conflicts:

1. SPEC generic objective vs new SAME_CHAIN_CAGR + FINAL_RETURN/TERMINAL_WEALTH co-primary objective.
2. SPEC "Before Job5 2026..." wording vs ROADMAP Job6-only unseal.
3. SPEC old Annual Target "not a hard fitting gate" vs new Candidate-only annual-underperformance + Finalization gate.
4. ROADMAP Job3 portfolio/exposure semantics vs new independent opportunity/winner-coverage purpose.
5. ROADMAP Job4 YEARLY_RESET primary framing vs same-chain portfolio primary objective and >=30% stage floor.
6. ROADMAP Job4.5 fixed-architecture / Action10 assumptions vs unrestricted lawful search, no daily-action hard cap, <=15 holdings.
7. ROADMAP Job5 frozen bounded fine-tuning vs recursive optimization with evidence-supported architecture changes and >=50% normal completion.
8. Absolute frozen-G clauses vs G matched-defense-equivalence gate.
9. SPEC allowed concentration vs new <=15 holdings hard ceiling plus jackpot-dependence robustness.
10. ACTIVE_JOB_CONTRACT as huge sole Decision Envelope vs slim pointer/runtime state and composed authority.
11. Jev optional multi-path ranking vs required terminal next-task should-do/priority advisory on lawful set.
12. Supervisor watch/resume only vs complete same-Job READY/resume/recovery/continuation control flow.
13. Task COMPLETE ambiguity vs explicit Task COMPLETE != Job COMPLETE.
14. Old research-baseline adoption as user-reserved vs evidence-dominant same-Job research choice autonomous.
15. Current Action10 historical evidence must remain preserved but cease to be a permanent governance hard rule.

# P. Architecture review / backup / validation

Architecture review is currently due. Handle it in this governance boundary.

Before mutation:
- run workspace hygiene / rule audit precheck;
- create scoped backup of every governance/tooling file changed;
- preserve current hashes and ownership mapping.

After mutation:
- validate ownership uniqueness / no duplicated KPI/Job truth;
- validate ACTIVE_JOB_CONTRACT slim compatibility;
- run deterministic continuation-resolver tests;
- run Jev checkpoint schema/routing tests;
- run rule audit with Total Unresolved=0;
- run model lifecycle/reference regression checks necessary to prove no model semantics changed;
- exact pushed-SHA CI;
- terminal COMPLETE ACK.

# Q. Required deterministic regression scenarios

At minimum test:

1. READY + valid active Job -> START_READY.
2. RUNNING -> MONITOR only; second writer rejected.
3. recoverable INTERRUPTED -> RESUME same task.
4. CI/external pending -> WAIT/RECHECK, not user PENDING.
5. in-envelope implementation failure -> repair/retry allowed.
6. task COMPLETE + active Job + lawful next action -> PUBLISH_NEXT_SAME_JOB_READY.
7. duplicate task/evidence fingerprint -> no duplicate READY.
8. serious lawful paths exhausted -> BLOCKED_EXHAUSTED or user gate if Job-specific floor/finalization rule requires user.
9. Primary KPI change -> USER_GATE.
10. Freeze/production -> USER_GATE.
11. cross-Job -> USER_GATE.
12. 2026 request outside Job6 -> USER_GATE.
13. G inferior defense -> reject; material G trade-off -> USER_GATE; equivalent/better -> lawful.
14. Job4 exhausted below 30% -> USER_GATE.
15. Job5 exhausted below 50% -> USER_GATE.
16. aggregate beats 0050 but annual deficit remains with lawful repair path -> Candidate + CONTINUE.
17. aggregate beats 0050 but annual deficit remains after exhaustion -> USER_GATE.
18. holdings >15 -> reject.
19. extreme jackpot dependence -> Candidate/non-Final; unresolved material trade-off -> USER_GATE.
20. daily actions >10 or >20 alone -> NOT a hard rejection.
21. research-baseline adoption inside same Job with evidence-dominant choice -> lawful, not automatic USER_GATE.
22. Jev next-task review records DO_NOW/DEFER/NO_ACTIONABLE_VALUE/CLOSED_BY_EVIDENCE; CLOSED requires deterministic support.
23. Jev unavailable -> deterministic fallback may continue but cannot prove exhaustion/closure.
24. terminal Job cannot silently reactivate across Job boundary.
25. manual and OpenClaw entry produce permission-equivalent result for identical state.
26. stale base/hash or occupied lock -> fail closed.
27. Job6 opens 2026 only with explicit transition/user authority and never enables backward refit.

# R. Output / completion

Produce:
- one concise human governance migration result;
- one machine manifest with changed owners, before/after hashes, tests, architecture-review result and resolver behavior.

This governance task is COMPLETE only when:
- SPEC / ROADMAP / MAINLINE_AUTHORIZATION / slim ACTIVE_JOB_CONTRACT / WORKSPACE_POLICY / SKILL_ROUTING_POLICY are mutually consistent;
- no duplicate KPI or Job-rule owner remains;
- all known conflicts above are either repaired or explicitly fail-closed with exact reason;
- old superseded GOVAUTO1 semantics cannot execute;
- Job4.5 current gate is re-evaluated under the new rules without running strategy research inside this task;
- rule audit Total Unresolved=0;
- exact pushed-SHA CI succeeds;
- matching COMPLETE ACK is published.

# Reserved actions during THIS governance task

Still require user authority:
- actual strategy research/replay inside this governance task;
- Job5/Job6 transition;
- opening 2026 outcomes;
- Final/Freeze/production promotion;
- Primary KPI change beyond the exact authorized definition above;
- accepting unresolved annual 0050 deficit as Final;
- accepting Job4 <30% or Job5 <50% as complete after exhaustion;
- accepting a material G defense trade-off;
- new paid credential/source;
- unique evidence deletion / irreversible action;
- ASTRA_XHIGH / ASTRA_MAX / PRO activation.

Everything necessary to implement and validate the governance migration itself is PREAUTHORIZED_WITH_GUARDS.
