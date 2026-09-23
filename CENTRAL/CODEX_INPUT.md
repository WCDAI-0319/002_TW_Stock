status: COMPLETE
task_id: JOB3-THIRD-REVISION-COUNTERFACTUAL-IDENTIFICATION-20260922
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 40861f3b09390da222fec3f3d22105e9d4acfba2
dispatch_parent_commit: 5f9262ce76849902d42e4fbb0a722311c689e47d
mainline_job: JOB3
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB3COUNTERFACTUAL
use_skills: SKILLS/research/SKILL.md,SKILLS/data/SKILL.md,SKILLS/optimize/SKILL.md,SKILLS/validation/SKILL.md,SKILLS/performance/SKILL.md,SKILLS/profit_sum/SKILL.md,SKILLS/backup/SKILL.md,SKILLS/rule_audit/SKILL.md,SKILLS/workspace-hygiene/SKILL.md
additional_skills: global:diagnosing-bugs,global:tdd,global:implement,global:code-review

objective:
Execute the user-authorized Job3 third revision. The second revision identified large 2019/2024/2025 benchmark deficits and a supported upstream-alpha x participation residual, but could not assign causality because Select, Entry/Profit/Exit, Allocation/Sizing, and G counterfactuals were insufficient. Build those counterfactuals first. G itself is an eligible Job3 target: global G composition, state thresholds/light-switch behavior, and exposure-cap mapping may be tuned. Only downstream specialization by G state is reserved for Job4. Only after causal identification may you tune implicated modules. 0050 Total Return outperformance is a minimum floor, not the endpoint. Do not inspect 2026.

incremental_read:
1. README.md
2. CENTRAL/CURRENT_STATUS.md
3. CENTRAL/ACTIVE_JOB_CONTRACT.json
4. CENTRAL/ROADMAP.md Job 3 only
5. MODEL/ARCHITECTURE.md exact ownership/contract sections needed
6. RESULTS/JOB3_SECOND_REVISION_FINAL_DECISION_PACKAGE_20260922.md
7. RESULTS/JOB3_SECOND_REVISION_CROSS_YEAR_ROOT_CAUSE_MATRIX_20260922.md
8. RESULTS/JOB3_SECOND_REVISION_REPAIR_TARGETS_20260922.md
9. RESULTS/JOB3_REVISION_0050_TOTAL_RETURN_RECONCILIATION_20260921.md
10. exact Job1/Job2/Job3 data/model pointers required by the experiments
No full-repo rescan.

delegation:
Use up to 3 read-only analytical agents plus 1 coordinator when efficient.
- Agent A: Select frontier / near-miss / funded-vs-unfunded counterfactual.
- Agent B: Entry + Profit/Exit executable counterfactuals and separately labeled oracle bounds.
- Agent C: Allocation/Sizing/capital-displacement plus global-G counterfactual and exposure/protection diagnostics.
- Coordinator: define common accounting, ensure one-factor comparability, be sole repo/code/model writer, synthesize causal matrix including G, select and implement repair targets.
No overlapping mutations or parallel Roadmap Jobs.

T0 BASELINE:
- Reproduce frozen integrated baseline and formal 0050 Total Return yearly-reset benchmark.
- Confirm exact annual values and accounting conventions.
- Preserve prior terminal packages as immutable evidence.

T1 SELECT COUNTERFACTUAL:
Goal: determine whether the major deficits are caused by upstream selection quality/coverage versus downstream capital deployment.
- Recover or reconstruct the decision-time admissible candidate frontier around the frozen Select rules from canonical PIT-safe inputs.
- Compare accepted identities with near-miss / adjacent-threshold / adjacent-rank candidates without using future returns to choose them.
- Keep Entry, Profit, Exit, G, liquidity, Allocation/Sizing and execution semantics fixed when replaying each admissible selection-frontier alternative.
- Measure 2019/2024/2025 and 2020-2023 controls:
  annual wealth/return, formal 0050 excess, funded rate, lane/tier mix, selected mean realized return, turnover, MDD.
- Diagnose funded-versus-unfunded selected candidates separately from rejected/near-miss candidates.
- Future winner / 0050-leader hindsight is allowed only as a diagnostic missed-opportunity upper bound and must never define a promotable rule.
- Output a causal/select-identification verdict: CONFIRMED_TARGET / FALSIFIED / UNIDENTIFIED_WITH_EXACT_MISSING_EVIDENCE.

T2 ENTRY / PROFIT / EXIT COUNTERFACTUAL:
Goal: determine whether good signals are entered too late or profits are truncated/given back.
- Hold Select identities, G, liquidity, Allocation/Sizing and portfolio accounting fixed.
- Entry:
  test a bounded set of executable post-signal timing alternatives supported by the project convention/data; next observable open remains the earliest default executable point unless architecture permits otherwise.
  Any signal-close or impossible fill is oracle-diagnostic only.
- Profit/Exit:
  use existing architecture/candidate families first; where necessary add a small number of economically defined PIT-safe executable alternatives.
  Test one exit mechanism at a time before combinations.
  Quantify capture ratio, early-exit opportunity cost, late-exit/drawdown cost, turnover and MDD.
- Keep oracle hold/MFE/perfect-exit series explicitly non-promotable; use only to bound how much upside is theoretically attributable to exit timing.
- Produce causal verdicts separately for Entry and Profit/Exit.

T3 ALLOCATION / SIZING / CAPITAL COUNTERFACTUAL:
Goal: determine whether alpha exists but capital is systematically displaced or underfunded.
- Hold Select, Entry, Profit/Exit, G, liquidity and execution fixed.
- Reproduce exact equal-score + uncapped equal-M baseline.
- Compare a bounded deterministic set of admissible allocation/sizing alternatives using only decision-time features already available to the portfolio engine.
- Required diagnostic:
  identify eligible high-quality signals that were unfunded/underfunded because capital was tied in concurrent lower-quality holdings or equal allocation mechanics.
- Preserve published G caps exactly.
- Do not implement G-conditioned Alpha rules.
- Report 2019/2024/2025 and control-year changes in wealth, 0050 excess, MDD, utilization, idle cash, concentration and turnover.
- Produce causal verdict: CONFIRMED_TARGET / FALSIFIED / UNIDENTIFIED_WITH_EXACT_MISSING_EVIDENCE.

T4 GLOBAL G COUNTERFACTUAL:
Goal: determine whether the globally defined G itself is materially too conservative, too aggressive, mistimed, or poorly mapped to exposure.
- Hold Select, Entry, Profit/Exit, liquidity, Allocation/Sizing and execution semantics fixed.
- Treat G as its own one-factor family.
- Test bounded, hypothesis-driven alternatives for:
  a) G composition / sensor aggregation where current PIT-safe source coverage permits;
  b) global state thresholds / light-switch semantics;
  c) exposure-cap mapping for the G states.
- Every G candidate must use the same logic unchanged across 2017-2025.
- Report annual state occupancy, transition dates/counts, published cap path, utilization versus cap, false de-risking opportunity cost, protection benefit, cap-transition turnover, MDD, formal 0050 excess and wealth.
- Use 2020/2021/2022 as controls so improving 2019/2024/2025 does not simply destroy downside protection.
- Test nearby parameter/state-map neighborhoods; reject exact-point optima.
- A better global G may be promoted in Job3.
- Do NOT create different Select/Entry/Profit/Exit/Allocation/Sizing rules for different G states; that specialization belongs to Job4.
- Produce G verdict: CONFIRMED_TARGET / FALSIFIED / UNIDENTIFIED_WITH_EXACT_MISSING_EVIDENCE.

T5 CAUSAL MATRIX:
- Normalize all T1-T4 effects to the same yearly-reset accounting.
- Build direct and interaction identification for:
  Select x Allocation,
  Entry x Exit,
  Alpha x capital deployment,
  liquidity x capital deployment,
  G x capital deployment.
- Avoid double counting.
- Rank mechanisms by directly recoverable benchmark-relative opportunity, confidence, robustness and implementation complexity.
- Explicitly separate: (1) a globally better G, which is Job3-owned and tunable here; from (2) downstream rules specialized by G state, which belong to Job4.

NO-TUNING GATE:
Do not form repair candidates until T1-T5 produce durable causal verdicts. This is an internal gate, not a user stop.

T6 REPAIR TARGET SELECTION:
- Reopen only modules with a material CONFIRMED_TARGET or strongly identified year-agnostic mechanism.
- If Select is implicated, tune only PIT-safe Select rules/parameters from the decision-time candidate frontier.
- If Entry or Profit/Exit is implicated, tune only executable observable rules.
- If Allocation/Sizing is implicated, tune only decision-time portfolio rules while preserving G caps.
- Do not reopen unrelated modules.
- If G itself is implicated, global G composition/state thresholds/light-switch/exposure-cap mapping may be tuned here. If the mechanism instead requires different downstream Alpha/portfolio rules by G state, record that specialization as Job4-owned and do not implement that branch here.

T7 REPAIR PATHS:
- Form 2-3 genuinely distinct paths only when supported by causal evidence.
- Nearby thresholds/parameters are sensitivity points, not distinct paths.
- Every path must state root cause, exact observable logic, modules changed, PIT risk, overfit risk, expected annual effects and falsification test.
- No year/date-specific rule.

T8 BOUNDED IMPLEMENTATION/TUNING:
- Coordinator is sole writer.
- Bounded hypothesis-driven search only.
- Apply unchanged across 2017-2025.
- Create successor Candidate/Module Version lineage; never rewrite Job2/previous Job3 freezes.
- No 2026.
- Global G composition/state thresholds/light-switch/exposure-cap mapping MAY change when supported by T4/T5 causal evidence and cross-year validation.
- No downstream GREEN/YELLOW/ORANGE/RED-specific Select/Entry/Profit/Exit/Allocation/Sizing branches; those remain Job4.

T9 FULL-STACK VALIDATION:
For each finalist:
- 2017-2025 YEARLY_RESET strategy return/year-end value
- formal 0050 Total Return and annual excess
- mean year-end / profit_sum
- mean/worst MDD
- utilization / idle cash
- turnover / concentration
- gap/forced-exit/locked exposure
- lane/tier contribution
- PIT/source status
- ablation/contribution
- parameter-neighborhood stability
- leave-one-year-out and results excluding 2019, 2024, and 2025 separately
- complexity-adjusted incremental benefit
- exact years still under 0050 and diagnosed reason

SELECTION_STANDARD:
- Beating 0050 is necessary but not sufficient.
- Seek material, repeatable excess return/wealth with acceptable downside and realistic execution.
- High-priority annual floor: positive return and no 0050 underperformance in each evaluable year where achievable without overfit.
- Preserve useful downside-protection behavior such as 2022 unless a materially superior trade-off justifies otherwise.
- Simpler wins when materially equivalent.

T10 ADVERSARIAL REVIEW:
- Test focal-year concentration, regime concentration, exact-point fragility, leakage, hidden future information, and mechanism mismatch.
- Reject oracle-derived live rules.
- Preserve meaningful rejected candidates and reasons.
- Stop for user only on irreducible material trade-off.

T11 FINAL:
- If one robust candidate materially improves prior integrated baseline, promote a revised integrated successor with exact lineage.
- If none survives, retain prior baseline and identify the remaining unresolved mechanism / Job4-owned hypothesis.
- Do not start Job4.
- Do not inspect 2026.

required_outputs:
- RESULTS/JOB3_THIRD_REVISION_SELECT_COUNTERFACTUAL_20260922.md
- RESULTS/JOB3_THIRD_REVISION_ENTRY_EXIT_COUNTERFACTUAL_20260922.md
- RESULTS/JOB3_THIRD_REVISION_ALLOCATION_SIZING_COUNTERFACTUAL_20260922.md
- RESULTS/JOB3_THIRD_REVISION_G_COUNTERFACTUAL_20260922.md
- RESULTS/JOB3_THIRD_REVISION_CAUSAL_IDENTIFICATION_MATRIX_20260922.md
- RESULTS/JOB3_THIRD_REVISION_REPAIR_TARGETS_20260922.md
- RESULTS/JOB3_THIRD_REVISION_CANDIDATE_COMPARISON_20260922.md
- RESULTS/JOB3_THIRD_REVISION_FINAL_DECISION_PACKAGE_20260922.md
- durable supporting tables under DATA/derived/job3_third_revision/
- canonical model/version updates only if a new integrated baseline wins
- concise CENTRAL/CURRENT_STATUS.md terminal sync

terminal_behavior:
One outer RUNNING lock spans counterfactual identification and any authorized repair.
Do not stop at T1/T2/T3/T4/T5 completion, agent completion, a rejected path, or internal checkpoint.
Stop only at:
1. JOB3_THIRD_REVISION_COMPLETE__REVISED_INTEGRATED_BASELINE__AWAITING_JOB4_USER_DECISION;
2. JOB3_THIRD_REVISION_COMPLETE__PRIOR_BASELINE_RETAINED__AWAITING_JOB4_USER_DECISION;
3. an irreducible material user-owned trade-off; or
4. a genuine all-paths-exhausted blocker with exact missing evidence and disposition of every remaining path.
