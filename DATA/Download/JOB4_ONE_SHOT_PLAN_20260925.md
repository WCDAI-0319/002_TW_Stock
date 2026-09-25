# Job4 G-Conditioned Optimization — One-Shot Execution Plan

> For agentic workers: use the repository-local research/data/optimize/validation procedures and an inline coordinator. Use executing-plans for implementation discipline; do not spawn an implementer/reviewer per small task.

status: PLANNED__CANONICAL_ACTIVATION_REQUIRED__NOT_READY
planned_task_id: JOB4-G-CONDITIONED-RECURSIVE-OPTIMIZATION-20260925
mainline_job: JOB4
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
reviewed_main: f63a90a60fede7b7644df5eb449d3c46af970788
reviewed_previous_task: JOB3-T86-INFORMATION-VALUE-TEST-20260925

**Goal:** Evaluate whether decision-time conditioning on the frozen G state creates robust incremental portfolio value, then deliver one final Job4 decision package without manual continuation at each candidate or round.

**Architecture:** Keep the global G engine, sensor construction, state thresholds, exposure-cap mapping and source rules fixed. Develop research-only successors to downstream modules, isolate their effects, and integrate only supported components. The canonical frozen model stays unchanged until an explicit user Freeze decision.

**Tech stack:** Existing Python/pandas/NumPy research engines and tests; existing PowerShell preflight/finalizer and Git control plane. Do not introduce a second orchestrator, daemon, persistent agent tier, or a new execution framework.

**Spec:** CENTRAL/SPEC.md; CENTRAL/ROADMAP.md Job4; MODEL/ARCHITECTURE.md; current explicit user instruction: “Go job4, show me plan. 一次跑完”. After activation CENTRAL/ACTIVE_JOB_CONTRACT.json is the sole operative envelope. Canonical destination of this planning document: docs/superpowers/plans/2026-09-25-job4-execution-plan.md.

## 1. Intent and authority delta

The user explicitly authorizes entry into Job4. This does not mean Job3 produced a rescue witness or proved that G-conditioned deployment will work. Preserve Job3/T86 terminal reports unchanged; record the new transition as a new decision, not a retroactive success.

The proposed execution budget is two optimization rounds followed by one validation-only round. This implements the user's one-shot request without an unbounded search. Ordinary per-round reports become internal checkpoints for this run. Candidate acceptance/pinning is not a formal model Freeze. Final model Freeze and opening Job5 remain reserved for the user.

Never claim finite-budget completion is an exhaustive proof that no better strategy exists. Do not force 2019/2024/2025 above 0050 with year flags, fragile optima, hidden capital, or evaluation leakage.

## 2. Launch transaction — before research

The current main still authorizes JOB3 and its active contract is complete. Merely publishing a JOB4 READY pair would fail at tools/do_job_preflight.ps1. This file is a launch plan, not a READY dispatch and not authority to bypass preflight.

The canonical-writing Codex/local executor must perform the explicitly authorized Job4 launch synchronization as a distinct, narrowly scoped governance action before the normal research preflight. It must not call a failed preflight and then silently self-repair. If its applicable launch authority does not permit the synchronization, report that exact authorization boundary; do not invent a lock or disable a validator.

Launch sequence:

- [ ] Refresh main and gpt-dispatch. Confirm the prior task is terminal and no other task is RUNNING; reject concurrent ownership. Reconcile only changes since reviewed_main and required pointers.
- [ ] Verify tracked workspace changes and the local source manifests. Do not move/delete unique or ambiguous artifacts, touch quarantine, run git clean, or commit large raw/replay payloads. Existing ignored, hash-manifested datasets are durable inputs, not disposable cache.
- [ ] Make one scoped pre-change backup with hashes and rollback mapping for affected authority files. Preserve previous terminal authority in the backup and previous reports in place.
- [ ] Synchronize CENTRAL/MAINLINE_AUTHORIZATION.json to JOB4, job4_authorized=true, uses_2026_outcomes=false, and an explicit reference to this user decision. Preserve previous Job authorization history and explicitly keep Job5 unauthorized.
- [ ] Replace CENTRAL/ACTIVE_JOB_CONTRACT.json with the Job4 contract described below; synchronize CENTRAL/CURRENT_STATUS.md. Update only the Job4 section of CENTRAL/ROADMAP.md with this run's internal-round checkpoints and final user Freeze gate. Synchronize the narrowly affected ownership/interaction sections of MODEL/ARCHITECTURE.md only where the new approved interfaces require it. Never rewrite Job1/Job2 freeze records or prior terminal evidence.
- [ ] Materialize this plan at its canonical destination. Resolve all future task evidence through canonical paths; Download is transport only.
- [ ] Validate JSON, exact task/job/scope, required skills, pointer existence, and affected ownership/governance tests. Commit/push the cohesive activation using the existing authorized local publication workflow; require successful governance CI for the exact new main SHA. Do not pretend this is the research result.
- [ ] Only then publish a matching READY input/state pair with dispatch_base_commit equal to that final main SHA and input_hash_or_blob equal to the exact input blob. Derive dispatch_parent_commit from the current control-plane parent rather than copying an old value. Recheck for concurrent changes.
- [ ] Run normal do job once to acquire the single ROADMAP_JOB lock. Continue the same task through all phases below. No second outer task/lock per round. Preserve valid STOP behavior; do not use TestMode, SkipPull, or a weakened preflight to manufacture EXECUTE.

Do not end the launch flow merely because the files are synchronized if execution can legally proceed. Do not claim research is running until the real preflight has acquired the lock.

## 3. Active contract contents

Use schema_version=2, owner=CENTRAL/ACTIVE_JOB_CONTRACT.json, status=ACTIVE, contract_id/task_id=JOB4-G-CONDITIONED-RECURSIVE-OPTIMIZATION-20260925, mainline_job=JOB4, approved_by_user_on=2026-09-25. Set execution_scope.outer_transaction=ROADMAP_JOB and ordered_blocks to FOUNDATION, ROUND1_MODULES, ROUND2_INTERACTIONS, ROUND3_VALIDATION, FINAL_PACKAGE.

The contract must directly own the limits, boundaries, acceptance rules, permitted successor work, reserved decisions and terminal conditions in sections 4–9. Reference the canonical plan for implementation detail; never leave an operative pointer to DATA/Download. Include the exact selected starting composition and the prior Job3/T86 evidence as provenance, not as current authorization. No hidden requirement for a Job3 rescue witness may block the newly authorized Job4 exploration.

The research dispatch is concise: task_class=research_data; execution_scope=ROADMAP_JOB; mainline_job=JOB4; job_contract=CENTRAL/ACTIVE_JOB_CONTRACT.json; uses_2026_outcomes=false; terminal_status_sync_required=true; terminal_status_sync_token=JOB4FINAL. Reference only actually needed verified project skills (research, data, optimize, validation, performance, profit_sum, backup, rule_audit, workspace-hygiene), not duplicated HOW text. Resolve any supporting global skills against the installed router rather than guessing names.

## 4. Foundation: baseline, causality and executable accounting

Starting reference is the current retained Job2 frozen composition from MODEL/LATEST_MODEL.md and MODEL/JOB2_LIFECYCLE_FREEZE_20260921.yaml:
COMPOSITION_027 + LIGHT_SWITCH_015 + EQUAL_SCORE_BASELINE + UNCAPPED_EQUAL_M_BASELINE + OBSERVABLE_10D + FIRST_TRADABLE_OPEN_FORCED_EXIT.

Ret20 is a research challenger/control, not the selected model. Tested T86 rankings were not adopted and are excluded from the initial Job4 search. Existing rejected mechanisms may re-enter only with a new, explicit G-conditioned hypothesis and a paired unconditioned comparator; do not rerun every old candidate.

- [ ] Reconcile baseline identities, inputs, G ledger, code/version hashes, annual NAV and benchmark. Read exact manifests; recover large local inputs by hash from their recorded location/quarantine without changing originals. Do not glob superseded outputs or rescan the repo.
- [ ] Separate ranking priority, allocation weight and initial sizing semantics. If changing a score changes allocation weights in the actual engine, label the experiment accordingly; a weighted-allocation replay is not falsely called a ranking-only change.
- [ ] Verify opening/intraday/closing event order, shared cash, no duplicate full capital for overlapping identities, no use of later-day exit proceeds to finance earlier opens, and correct first-tradable-open locked-position treatment.
- [ ] Verify YEARLY_RESET eligibility and year-end mark-to-market; distinguish intentional frozen exclusions from executable-accounting defects. Each year starts at NT$1,000,000. Show 2017 zero-entry coverage separately, never count it as a successful invested year.
- [ ] Audit benchmark parity explicitly. Formal 0050 uses total return; inherited strategy evidence was reported as price-based/zero-cost. Verify strategy dividends, corporate actions and calendar boundaries before claiming formal outperformance. Where a concrete accounting defect is found, implement a separately versioned research-accounting correction, replay both the frozen comparator and all challengers under the same corrected basis, and preserve old reports. Never silently mix old and corrected NAVs. If required source evidence is missing, mark that comparison diagnostic and carry the exact blocker; do not fabricate parity.
- [ ] Preserve the true initial-size convention: UNCAPPED_EQUAL_M is not a universal 10% initial per-code ceiling. The add/replacement ceiling is separately enforced. Any new concentration rule is a named Sizing candidate with ablation, not a silent baseline rewrite.
- [ ] Perform the due scoped architecture review here, once. Record findings and necessary interface fixes; do not turn this into general prompt/skill cleanup or repeated governance refactoring.

Conditioning contract: an action sees only the most recent G state available at its decision cutoff. Entry uses the prior observable decision and no earlier than the next observable tradable open. Held-position lifecycle may respond to later observable G states but never retroactively rewrite earlier entry decisions. Missing/unknown G is explicit and conservative. Keep COMPOSITION_027, LIGHT_SWITCH_015, all G definitions/caps, and Recovery Wave2's approved boundary fixed. Do not bypass Crash D5/D7 PIT gates.

Before inspecting new candidate results, record sample support by G state, unique decision dates and unique codes, not merely overlapping lot count. Predeclare the support threshold and shared-rule fallback using these outcome-free counts. Unsupported state-specific estimates cannot win by sparse samples.

Required foundation tests: no-op conditioning exactly reproduces the comparator; shifting future G cannot change an earlier action; intraday proceeds cannot fund an earlier open; missing G/source fails conservatively; annual carry-in/MTM is explicit; initial/add/replacement caps are distinguished; outcome/label columns are not accepted by decision-feature builders.

## 5. Round 1: module-level conditional effects

For each implicated module test one economical center rule and at most two adjacent variants. Predeclare definitions and budgets before results. Screening precedes stateful validation; no giant state × parameter × year grid. At most two meaningful candidates per family survive screening. Reuse verified controls rather than rerunning identical cells.

Work families and hypotheses:

| Family | Permitted research question | Isolation |
|---|---|---|
| Select / ranking | Does the fixed G context change which observable strength signals deserve eligibility or priority? | Separate Select eligibility from ranking/Allocation effects; do not expand universe by hindsight |
| Entry | Does confirmation/delay improve entry in weaker G conditions without losing strong-regime opportunity? | Keep identities/exits and capital semantics fixed where the comparison permits; quantify missed moves |
| Profit / Exit | Do observable winner extension and weak-failure release have different value across G states? | Test Profit and Exit overlays separately before coupling; no future MFE/post-exit return in rules |
| Allocation / Sizing / Add-Reduce | Does G-conditioned concentration or repeat confirmation improve actual leader capital share? | Isolate Allocation, initial size, and add/reduce toggles; same cash, no leverage, declared caps |
| Crash / Recovery | Can downstream permission/restart handling reduce whipsaw and delay under fixed source-qualified G/Crash evidence? | Keep sensor definitions and Wave2 boundary unchanged; PIT-blocked variants get exact BLOCKED_PATH, not synthetic proxies |
| Portfolio / Execution | Do feasible order prioritization/batching and capital routing preserve value under action/liquidity constraints? | Distinguish alpha improvement from timing, action-count, costs or cap changes |

Run the same rule across 2017–2025. G is an input, calendar-year identity is never a feature. Risk permission cannot expand as G deteriorates; threshold choices such as allowing RED entry when its cap is zero are invalid, not research candidates.

For each center rule retain a paired GLOBAL (unconditioned) version and G_CONDITIONED version. No-op conditioning is also a control. A globally weak family is not automatically forbidden, but it needs real incremental conditional evidence to survive.

A failed candidate does not stop the round. A whole family with no support is recorded as REJECTED or BLOCKED_PATH with quantified reason, then the next family proceeds. Round-1 pins are internal research snapshots only.

## 6. Round 2: supported interactions and one refinement pass

Integrate only Round-1 survivors in dependency order. Each tested pair has all four cells: frozen/frozen, A-only, B-only, A+B. Report marginal A, marginal B, total effect and interaction residual (A+B − A-only − B-only + frozen) by year; MDD differences are diagnostics, not additive economic contributions.

Priority interactions:
1. Select/ranking × Allocation/Sizing: better ranks versus actual funded exposure.
2. Winner lifecycle × Add/Reduce: persistent winners versus dilution or capital lockup.
3. Entry × Exit: confirmation delay versus avoided failure.
4. Crash/Recovery × capital re-entry: protection versus missed recovery.
5. Execution/liquidity × deployment: modeled return versus actually executable orders.

Do not run every pair mechanically. A pair without standalone/structural evidence must have a falsifiable interaction-only hypothesis predeclared before the combined result; otherwise skip with reason. At most three integrated finalists. Permit one bounded neighbor/refinement pass, not recursive searches until target years turn positive.

For each serious finalist also compare conditional versus unconditioned use of the SAME modules and parameter complexity. Conditioning premium = conditional return − its matched global-rule return. Report this separately from the underlying rule's global gain. G-conditioned results do not prove the G state caused the improvement merely because a target year improved.

## 7. Round 3: validation only; no new fitting

Once finalists are pinned, run:
- Full 2017–2025 stateful YEARLY_RESET NAV, annually and consolidated.
- Expanding-window chronology checks using 2018–2020 training/2021 validation, then extending training through the preceding year for validation years 2022–2025. Candidate selection and transforms use training only; purge overlapping outcome intervals across boundaries. Previously inspected historical years make this a reuse-aware robustness check, not independent untouched OOS.
- Leave-one-year-out and separately exclude 2019/2024/2025 from candidate choice. Re-evaluate rather than merely deleting a row from the final score.
- Adjacent-parameter and G-transition sensitivity under fixed state definitions; do not retune G thresholds or caps.
- Unique-date/code concentration, state occupancy/support, lane contribution, turnover, capital utilization, leader funded-notional/exposure share, drawdown and locked exposure.
- Execution-cost/action-feasibility stress separately from the inherited zero-cost baseline. Use verified existing cost conventions or explicitly labeled sensitivity assumptions, not invented actual fees. Report routine order counts against the existing preferred 5/max10 rule, distinguishing mandatory risk exits. If a material feasibility repair is required, version it and compare both baselines consistently; do not claim the old fractional-lot engine proves retail executability.
- Independent adversarial review of accounting, PIT/time joins, candidate selection, fold leakage, module boundaries, false hard-cap claims and formal benchmark comparability.

Correct implementation defects with focused RED→GREEN regression tests and re-run affected comparisons. Do not spend the validation round inventing more alpha families. Keep baseline full-suite failures separate from new regressions; never declare globally green based only on focused tests or CI. Any failure affecting this run's correctness must be fixed or invalidate the affected result.

## 8. Acceptance, stop and output contract

Maximize robust realizable return, not lowest MDD at any cost. Annual positivity and 0050 outperformance remain targets, not fitting constraints. Preserve material return/risk trade-offs for user review rather than silently choosing one.

Before new outcomes, pin the quantitative materiality/sparsity rules from existing canonical criteria. Where no numerical rule exists, use a transparent predeclared criterion based on training-only comparisons and show the full trade-off; do not invent a post-result pass threshold. A candidate cannot be called robust merely for winning 2019/2024/2025 or a single exact point. Prefer lower complexity when results are equivalent.

Deliver one primary report RESULTS/JOB4_FINAL_DECISION_PACKAGE_20260925.md and one machine package DATA/derived/job4_20260925/ containing: input/baseline manifests, preregistration, candidate registry, yearly KPIs, conditional/global comparisons, interaction matrix, robustness results, execution/PIT audit, rejection/blocker ledger and final verification. Maintain a compact progress manifest there as evidence, never a second controller authority. Preserve large durable artifacts with manifests and recoverable local storage; no gratuitous copies or deletions.

The final report covers annual strategy and formal/qualified 0050 returns, excess, wealth, target-year gap closure, MDD, utilization, idle cash, turnover, concentration, leader capital capture, execution limits, PIT status, costs, controls helped/harmed, complexity and reproducible candidate lineage.

Terminal disposition is one of:
- JOB4_COMPLETE__RECOMMENDED_CANDIDATE__AWAITING_USER_FREEZE
- JOB4_COMPLETE__TRADEOFF_CANDIDATES__AWAITING_USER_DECISION
- JOB4_COMPLETE__NO_ROBUST_IMPROVEMENT__BASELINE_RETAINED
- JOB4_BLOCKED__ALL_REMAINING_IN_SCOPE_PATHS_REQUIRE_EXTERNAL_EVIDENCE

A completed search-budget verdict states exactly what was tested and what remains untested; it is not EXHAUSTIVE_PROOF. An external-blocker verdict requires evidence that no productive authorized path remains. A family rejection, a report, backup, or elapsed duration is not a terminal reason. No intermediate round asks for Continue. Genuine environment/CI interruption retains the same lock and a durable checkpoint; no promise of unattended/background execution is made.

Use tools/finalize_dispatch.ps1 for final publication, successful exact-main-SHA governance CI, then matching control-plane ACK. Final Freeze, Job5/2026 evaluation, trust-policy relaxation and unapproved paid sources remain excluded.

## 9. Agent and cost discipline

Coordinator is the sole shared repo/model/engine writer. Cache common data/controls and give reviewers exact small packages, not a whole-repo rescan.

Use at most two reusable read-only reviewers when execution reaches independently reviewable results: A reviews G-conditioned causal/robustness evidence; B reviews PIT/accounting/execution invariants. Their scopes do not modify common files or duplicate full NAV sweeps. Initial read/discussion/checkpoint work remains single-line. If the runtime cannot delegate, record self-review honestly and do not claim independent review.

Changing the LLM runtime or slimming prompts/skills is not a Job4 prerequisite and is out of this research plan. Record the actual executor model for reproducibility; do not claim a model switch not verified by the local runtime.
