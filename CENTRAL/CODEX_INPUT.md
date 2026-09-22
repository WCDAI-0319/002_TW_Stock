status: COMPLETE
task_id: JOB3-REVISION-BENCHMARK-FIRST-INTEGRATED-REPAIR-20260921
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 58c4856616d8913bdf7c0919c7f2983b377a87ff
dispatch_parent_commit: 1b356e239d2f613f7c17c062fa04424141967931
mainline_job: JOB3
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB3REVISION
use_skills: SKILLS/research/SKILL.md,SKILLS/data/SKILL.md,SKILLS/optimize/SKILL.md,SKILLS/validation/SKILL.md,SKILLS/performance/SKILL.md,SKILLS/profit_sum/SKILL.md,SKILLS/backup/SKILL.md,SKILLS/rule_audit/SKILL.md,SKILLS/workspace-hygiene/SKILL.md
additional_skills: global:diagnosing-bugs,global:tdd,global:implement,global:code-review

objective:
Reopen Roadmap Job3 under the user-approved benchmark-first revision contract. The prior no-change conclusion is comparison evidence, not final authority. Establish formal 0050 Total Return parity, complete the missing failure-mode attribution, test multiple genuinely distinct repair paths, and materially improve benchmark-relative performance if a robust year-agnostic solution exists. Beating 0050 is the minimum floor, not the finish line. Do not inspect 2026.

incremental_read:
1. README.md
2. CENTRAL/CURRENT_STATUS.md
3. CENTRAL/ACTIVE_JOB_CONTRACT.json
4. CENTRAL/ROADMAP.md Job 3 only
5. RESULTS/JOB3_ATTRIBUTION_THROUGH_INTEGRATED_BASELINE_20260921.md
6. MODEL/JOB2_LIFECYCLE_FREEZE_20260921.yaml
7. exact Job2/Job3 derived pointers required by each block
Do not full-repo rescan.

delegation:
Use at most 3 read-only analytical agents plus 1 coordinator when efficient.
- Agent A: formal 0050 Total Return source reconstruction and yearly benchmark gap map.
- Agent B: 2017/2019/2024/2025 failure-mode attribution plus Run One -> Run Two refresh.
- Agent C: cross-module interaction, utilization, execution, liquidity opportunity-cost analysis and adversarial review.
- Coordinator: sole repo writer; synthesize root causes, form repair paths, implement, validate, select.
No overlapping repo mutation and no parallel Roadmap Jobs.

R0 — FORMAL 0050 TOTAL RETURN:
- Exhaust official/source-backed routes for 2017-2025 0050 dividends/distributions, splits, capital reductions, corporate actions, and aligned price history.
- Build a reproducible YEARLY_RESET total-return benchmark using the same NT$1,000,000 start, calendar-year boundary, and year-end MTM convention.
- Update canonical DATA provenance/trust artifacts only when evidence supports it.
- Do not silently substitute price return.
- If an exact source gap remains after exhausting authorized routes, document it precisely and continue every other analysis that can still proceed.

R1 — YEARLY BENCHMARK GAP MAP:
For every year 2017-2025 report:
- strategy return / year-end value
- 0050 total return / year-end value
- excess return / excess ending wealth
- strategy MDD vs benchmark MDD where available
- participation/utilization gap
- primary failure-mode classification
Treat 0050 outperformance as a minimum floor. Small positive excess alone does not establish a good strategy.

R2 — FAILURE-MODE ATTRIBUTION:
Required focal years:
- 2017: zero-trade coverage boundary; identify whether data coverage, model scope, or intentional rule causes it.
- 2019: strong-bull participation deficit.
- 2024: strong-bull participation deficit.
- 2025: Alpha/liquidity/interaction weakness; benchmark only after formal Total Return parity.
- 2022: downside-protection positive control.
Also analyze every other year sufficiently to avoid fitting only the focal years.

Decompose:
Select, Entry, Profit, Exit, G, Crash, Recovery, liquidity eligibility, Allocation/M, Sizing, capital utilization/idle cash, execution/gaps/forced exits, Data/PIT, regime, and interactions.
Quantify direct effect and interaction effect where practical.

R3 — INTERACTION MATRIX:
At minimum test:
- Alpha x G
- Alpha x liquidity
- G x liquidity
- G x Allocation/Sizing
- G x Execution
- liquidity x Allocation/utilization
- Profit/Exit x regime
- Select/Entry x regime
Do not jump from correlation to causality.

R4 — REPAIR PATH FORMATION:
- Form at least 2 and at most 3 genuinely distinct repair paths when evidence supports them.
- Do not stop after one narrow execution-delay hypothesis unless every other evidence-backed path is explicitly falsified.
- Candidate paths may span multiple modules if the interaction hypothesis requires it.
- Nearby parameter values are sensitivity points, not distinct conceptual candidates.
- Each path must state causal mechanism, modules touched, expected benchmark-relative effect, PIT risk, overfit risk, and falsification test.

YEAR-SPECIFIC RULE PROHIBITION:
A 2019/2024/2025 failure may motivate a new general rule. The rule may intentionally address that observed failure mode, but:
- no calendar-year identity or year flag;
- no date-specific carveout;
- no year-specific threshold;
- identical logic across 2017-2025;
- promotion cannot be based solely on improving the motivating year;
- gains must persist outside the motivating year and retain robustness.

R5 — BOUNDED REPAIR / TUNING:
- Coordinator only writes model/code changes.
- Use bounded hypothesis-driven search, not open-ended grid mining.
- Preserve Job2 freeze history; create Job3 successor Candidates/Versions only.
- Do not redefine G taxonomy or exposure-cap mapping without user decision.
- No 2026.
- Reject candidates that merely lower turnover but reduce benchmark-relative wealth or worsen downside without compensating benefit.

R6 — FULL-STACK VALIDATION:
For each serious finalist report:
- 2017-2025 YEARLY_RESET yearly end values and returns
- formal Strategy vs 0050 Total Return excess by year
- full-period profit_sum / mean year-end
- MDD mean/worst
- utilization / idle cash
- turnover
- gap/forced-exit/execution behavior
- missed upside / opportunity loss
- losing-year behavior
- regime behavior
- PIT/source status
- parameter-neighborhood/stability where relevant
- ablation/contribution
- whether gains persist outside focal years
- whether any year still underperforms 0050 and why

SELECTION_STANDARD:
- 0050 outperformance is the minimum floor, not the endpoint.
- Prefer materially higher excess wealth/return with acceptable MDD and robust execution.
- The project annual target remains high-priority: positive strategy return and no formal 0050 underperformance in each evaluated year where a robust year-agnostic solution exists.
- Never force that floor with year-specific overfit.
- A candidate that only barely beats 0050 while adding complexity is not automatically acceptable; compare complexity-adjusted benefit and robustness.
- Prefer a simpler candidate when materially equivalent.

R7 — ADVERSARIAL REVIEW:
- Test one-year concentration and regime concentration.
- Test whether improvements are actually caused by the proposed mechanism.
- Reject narrow exact-point optima.
- Preserve meaningful rejected alternatives and failure modes.
- If multiple finalists form an irreducible material return-risk trade-off, stop for user decision.

R8 — FINALIZE:
- If one clear robust winner materially improves the prior baseline, create revised integrated baseline authority and lineage.
- If no candidate survives, retain prior baseline and explain exactly why each meaningful path failed.
- Do not start Job4.
- Do not inspect 2026.

required_outputs:
- RESULTS/JOB3_REVISION_0050_TOTAL_RETURN_RECONCILIATION_20260921.md
- RESULTS/JOB3_REVISION_YEARLY_FAILURE_MODE_MATRIX_20260921.md
- RESULTS/JOB3_REVISION_INTERACTION_MATRIX_20260921.md
- RESULTS/JOB3_REVISION_REPAIR_CANDIDATE_COMPARISON_20260921.md
- RESULTS/JOB3_REVISION_FINAL_DECISION_PACKAGE_20260921.md
- supporting durable matrices under DATA/derived/job3_revision/
- canonical model/version updates only if a revised integrated baseline wins
- concise CENTRAL/CURRENT_STATUS.md terminal sync

terminal_behavior:
One outer RUNNING lock spans the Job3 revision.
Intermediate source acquisition, agent completion, one rejected candidate, or internal checkpoint is not a user gate.
Stop only at:
1. JOB3_REVISION_COMPLETE__REVISED_INTEGRATED_BASELINE__AWAITING_JOB4_USER_DECISION;
2. JOB3_REVISION_COMPLETE__PRIOR_BASELINE_RETAINED__AWAITING_JOB4_USER_DECISION;
3. an irreducible material trade-off reserved for user choice; or
4. a genuine all-paths-exhausted blocker with exact missing evidence and remaining-path disposition.
