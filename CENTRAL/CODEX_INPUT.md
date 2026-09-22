status: COMPLETE
task_id: JOB3-SECOND-REVISION-ROOT-CAUSE-FIRST-TARGETED-REPAIR-20260922
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 95c98886a7caa3be69b54ff211f64c155c189cc9
dispatch_parent_commit: 1f16ae15bf178dcdb572aabd2ccdf94c087fab0e
mainline_job: JOB3
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB3ROOTCAUSE
use_skills: SKILLS/research/SKILL.md,SKILLS/data/SKILL.md,SKILLS/optimize/SKILL.md,SKILLS/validation/SKILL.md,SKILLS/performance/SKILL.md,SKILLS/profit_sum/SKILL.md,SKILLS/backup/SKILL.md,SKILLS/rule_audit/SKILL.md,SKILLS/workspace-hygiene/SKILL.md
additional_skills: global:diagnosing-bugs,global:tdd,global:implement,global:code-review

objective:
Execute the user-authorized Job3 second revision using a strict root-cause-first workflow. First determine why the strategy materially underperforms formal 0050 Total Return in 2019, 2024, and 2025. Do not tune before those causes are decomposed. Then reopen and modify only the implicated existing module(s)—Select, Entry, Profit, Exit, Crash, Recovery, Allocation/M, Sizing, liquidity eligibility, Portfolio/Execution, or combinations thereof—and run bounded year-agnostic repairs. Beating 0050 is only the minimum floor; seek meaningful robust excess return without sacrificing downside, PIT/source integrity, execution realism, or stability. 2026 remains sealed.

incremental_read:
1. README.md
2. CENTRAL/CURRENT_STATUS.md
3. CENTRAL/ACTIVE_JOB_CONTRACT.json
4. CENTRAL/ROADMAP.md Job 3 only
5. MODEL/ARCHITECTURE.md relevant ownership sections only
6. RESULTS/JOB3_REVISION_0050_TOTAL_RETURN_RECONCILIATION_20260921.md
7. RESULTS/JOB3_REVISION_YEARLY_FAILURE_MODE_MATRIX_20260921.md
8. RESULTS/JOB3_REVISION_INTERACTION_MATRIX_20260921.md
9. RESULTS/JOB3_REVISION_FINAL_DECISION_PACKAGE_20260921.md
10. exact derived pointers required by the attribution
Do not full-repo rescan.

delegation:
Use up to 3 read-only analysis agents plus 1 coordinator when efficient:
- Agent A: 2019 root-cause waterfall; use 2020 and 2022 as controls where useful.
- Agent B: 2024 root-cause waterfall; use 2021 and 2023 as controls where useful.
- Agent C: 2025 root-cause waterfall; include Run One->Run Two, liquidity and execution diagnostics.
- Coordinator: normalize attribution definitions, reconcile contradictions, identify implicated modules, form repair paths, and be the sole repo/model/code writer.
Agents must not propose year-specific live rules and must not mutate repo files.

PHASE S0 — BASELINE REPRODUCTION:
- Reproduce the retained OBS10 + forced-exit baseline and formal 0050 Total Return benchmark from durable evidence.
- Confirm yearly values and exact evaluation convention before attribution.
- 2017 remains a separate zero-trade coverage boundary; diagnose it but do not use it to force a fitted repair.

PHASE S1-S3 — LOSING-YEAR ROOT-CAUSE WATERFALLS:
For 2019, 2024, and 2025 separately, quantify as far as data allows:
1. Select:
   - selected winners/losers by lane/tier;
   - missed opportunity/coverage diagnostics using only PIT-safe ex-post attribution, never as a live feature;
   - whether Alpha quality itself was weak or simply under-deployed.
2. Entry:
   - timing delay, gap/slippage, missed early move;
   - post-signal path diagnostics and entry opportunity cost.
3. Profit / Exit:
   - realized capture ratio versus observable post-entry opportunity;
   - early-exit opportunity cost, late-exit drawdown cost, profit truncation;
   - distinguish inability to capture strong trends from poor selection.
4. G participation:
   - exposure-cap opportunity cost and protection benefit;
   - GREEN/YELLOW/ORANGE/RED participation;
   - cap-transition turnover.
   - Diagnosis only: do not change G taxonomy or exposure-cap map.
5. Liquidity:
   - OBS10 exclusions, avoided loss, excluded winners, opportunity cost;
   - do not assume liquidity is the cause merely because 2025 differs.
6. Allocation / Sizing:
   - capital displacement, signal crowding, concentration, idle cash, under-sizing of strong signals.
7. Crash / Recovery:
   - false de-risking, recovery delay, missed rebound where identifiable.
8. Portfolio / Execution:
   - gap-price adjustments, forced exits, locked exposure, turnover, execution timing.
9. Interactions:
   - attribute material Alpha x G, Alpha x liquidity, Entry x Exit, G x Allocation/Sizing, liquidity x Allocation/utilization, Exit x regime, and Allocation x Execution interactions.
Avoid double counting across categories. Mark each finding CONFIRMED / SUPPORTED_HYPOTHESIS / UNIDENTIFIED.

PHASE S4 — CROSS-YEAR CONTROL:
- Compare losing-year mechanisms with winning/control years, especially 2020, 2021, 2022 and 2023.
- A mechanism is repair-worthy only when it has an economically coherent, observable definition not dependent on calendar-year identity.
- Explicitly distinguish:
  a) recurring structural weakness;
  b) bull-market participation weakness;
  c) isolated-year composition;
  d) data/PIT limitation;
  e) execution/accounting artifact.
- Produce a ranked root-cause matrix by estimated benchmark-relative opportunity cost and confidence.

NO-TUNING GATE:
No Candidate repair/tuning may begin until S1-S4 are durably summarized and the coordinator can name the target module(s), mechanism, and falsification test. The coordinator may continue automatically once this evidence exists; this is not a user gate.

PHASE S5 — SELECT REPAIR TARGETS:
- Let evidence select the target. Entry, Select, Profit, Exit, Allocation, Sizing, liquidity, Crash/Recovery, Execution, or a cross-module combination are all eligible within the active contract.
- Do not reopen unimplicated modules merely because they are tunable.
- If the dominant root cause would require systematic G-conditioned Alpha rules, record it as Job4-owned and continue any other valid Job3 repair paths; do not implement it here.

PHASE S6 — FORM REPAIR PATHS:
- Form 2-3 genuinely distinct repair paths when supported.
- Each path must state:
  root cause addressed;
  modules touched;
  exact observable logic;
  why it should generalize beyond 2019/2024/2025;
  PIT/source constraints;
  overfit risk;
  falsification test;
  expected effect on 0050 excess, MDD, utilization, turnover, and execution.
- Nearby parameter points are sensitivity checks, not distinct paths.
- No calendar-year/date flag, no year-specific threshold, no 2025-only rule.

PHASE S7 — BOUNDED REPAIR / TUNING:
- Coordinator only writes.
- Use hypothesis-driven bounded search rather than open-ended grid mining.
- Apply each rule unchanged across 2017-2025.
- Preserve prior Job2/Job3 history; create successor Job3 Candidates/Versions only.
- Do not redefine G taxonomy/exposure-cap mapping.
- Do not implement systematic GREEN/YELLOW/ORANGE/RED-conditioned Alpha rules; Job4 owns those.
- Reject candidates whose improvement is concentrated only in the motivating year or whose complexity is not justified.

PHASE S8 — FULL-STACK VALIDATION:
For each serious finalist report:
- yearly 2017-2025 strategy return / year-end value;
- formal 0050 Total Return and annual excess;
- full-period mean year-end / profit_sum;
- mean/worst MDD;
- utilization / idle cash;
- turnover;
- gap/forced-exit/locked-exposure diagnostics;
- missed upside / opportunity loss where measurable;
- lane/tier contribution;
- PIT/source status;
- parameter-neighborhood/stability where relevant;
- ablation/contribution;
- results excluding each motivating year to test generalization;
- complexity-adjusted benefit.

SELECTION_STANDARD:
- Small 0050 outperformance is not enough.
- Prefer materially higher, repeatable excess wealth/return with acceptable downside and execution behavior.
- High-priority annual floor: positive return and no 0050 underperformance in each evaluable year where achievable without overfit.
- Preserve useful 2022-like downside protection unless a materially superior risk-return trade-off justifies otherwise.
- Simpler candidate wins when materially equivalent.

PHASE S9 — ADVERSARIAL REVIEW:
- Test one-year/regime concentration, mechanism validity, exact-point fragility, data leakage, and hidden year dependence.
- Preserve meaningful rejected alternatives and why they failed.
- If multiple finalists have an irreducible material trade-off, stop for user decision.

PHASE S10 — FINAL:
- If one clear robust winner exists, create revised integrated baseline successor with exact lineage and updated Module Version(s) per governance.
- If none survives, retain prior baseline and document the still-unresolved root causes and which Job4-owned interaction is the likely next target.
- Do not start Job4 automatically.
- Do not inspect 2026.

required_outputs:
- RESULTS/JOB3_SECOND_REVISION_2019_ROOT_CAUSE_20260922.md
- RESULTS/JOB3_SECOND_REVISION_2024_ROOT_CAUSE_20260922.md
- RESULTS/JOB3_SECOND_REVISION_2025_ROOT_CAUSE_20260922.md
- RESULTS/JOB3_SECOND_REVISION_CROSS_YEAR_ROOT_CAUSE_MATRIX_20260922.md
- RESULTS/JOB3_SECOND_REVISION_REPAIR_TARGETS_20260922.md
- RESULTS/JOB3_SECOND_REVISION_CANDIDATE_COMPARISON_20260922.md
- RESULTS/JOB3_SECOND_REVISION_FINAL_DECISION_PACKAGE_20260922.md
- supporting durable matrices under DATA/derived/job3_second_revision/
- canonical model/version updates only if a revised integrated baseline wins
- concise CENTRAL/CURRENT_STATUS.md terminal sync

terminal_behavior:
One outer RUNNING lock spans diagnosis through repair.
Do not stop for internal attribution completion, candidate failure, agent completion, or checkpoint.
Stop only at:
1. JOB3_SECOND_REVISION_COMPLETE__REVISED_INTEGRATED_BASELINE__AWAITING_JOB4_USER_DECISION;
2. JOB3_SECOND_REVISION_COMPLETE__PRIOR_BASELINE_RETAINED__AWAITING_JOB4_USER_DECISION;
3. an irreducible material trade-off reserved for user choice; or
4. a genuine all-paths-exhausted blocker with exact missing evidence and remaining-path disposition.
