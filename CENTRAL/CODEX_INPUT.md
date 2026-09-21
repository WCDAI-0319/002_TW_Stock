status: COMPLETE
task_id: JOB3-ATTRIBUTION-THROUGH-INTEGRATED-BASELINE-20260921
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: b190069dbd48ea6de020bcd901b786b1586bd1da
dispatch_parent_commit: f5e795c93fe605fd09378fe411ffd19e54df22fe
mainline_job: JOB3
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB3INTEGRATED
use_skills: SKILLS/research/SKILL.md,SKILLS/data/SKILL.md,SKILLS/optimize/SKILL.md,SKILLS/validation/SKILL.md,SKILLS/performance/SKILL.md,SKILLS/profit_sum/SKILL.md,SKILLS/backup/SKILL.md,SKILLS/rule_audit/SKILL.md,SKILLS/workspace-hygiene/SKILL.md
additional_skills: global:diagnosing-bugs,global:tdd,global:implement,global:code-review

objective:
Execute Roadmap Job3 end-to-end under one ROADMAP_JOB transaction:
1. complete Job3A attribution/reconciliation with no model changes;
2. when evidence supports one or more generalizable cross-year repair hypotheses, continue automatically into bounded Job3B integrated repair;
3. produce INTEGRATED_BASELINE_V1 if a clear robust winner exists;
4. otherwise stop only for an irreducible material trade-off or other reserved decision.
Do NOT inspect 2026 strategy outcomes. Do NOT stop at the Job3A -> Job3B boundary merely because analysis is complete.

authority:
- CENTRAL/ROADMAP.md Job 3
- CENTRAL/ACTIVE_JOB_CONTRACT.json
- CENTRAL/CURRENT_STATUS.md
- MODEL/JOB2_LIFECYCLE_FREEZE_20260921.yaml
- MODEL/LATEST_MODEL.md
- RESULTS/JOB2_FINAL_CROSS_CANDIDATE_REVIEW_20260921.md
- DATA/PROJECT_DATA_TRUST_POLICY.md
- DATA/DATA_CATALOG.md
- DATA/SOURCE_MANIFEST.md

incremental_read:
1. README.md
2. CENTRAL/CURRENT_STATUS.md
3. CENTRAL/ACTIVE_JOB_CONTRACT.json
4. CENTRAL/ROADMAP.md Job 3 only
5. MODEL/JOB2_LIFECYCLE_FREEZE_20260921.yaml
6. MODEL/LATEST_MODEL.md
7. only exact evidence pointers required by each block
Do not full-repo rescan. RESULTS is cold evidence unless an exact pointer is required.

core_interpretation_of_2025:
- 2025 is allowed to expose a failure mode and motivate a new hypothesis/rule.
- A new rule may be designed partly because it repairs the diagnosed 2025 failure.
- The rule MUST NOT depend on calendar-year identity, a 2025 flag, 2025-only threshold, date-specific exception, or any condition that is merely a disguised year-specific carveout.
- The same rule must apply unchanged to all eligible 2017-2025 observations.
- Candidate selection must not be based solely on 2025 improvement. A valid repair needs an economic/causal mechanism plus cross-year evidence, robustness, PIT sanity, and acceptable downside/execution behavior.
- A repair that improves 2025 but materially worsens the broader 2017-2025 system, or whose benefit exists only in 2025, is not a robust winner.
- 2025 therefore may be a hypothesis generator and an evaluation component, but not the sole optimization target.

job2_baseline_boundary:
- Job2 lifecycle Freeze remains immutable historical baseline evidence.
- COMPOSITION_027, LIGHT_SWITCH_015, EQUAL_SCORE_BASELINE, UNCAPPED_EQUAL_M_BASELINE, OBSERVABLE_10D, and FIRST_TRADABLE_OPEN_FORCED_EXIT are the frozen Job2 baseline.
- Job3B may create successor Job3 Candidates/Module Versions and ultimately INTEGRATED_BASELINE_V1 when authorized by this contract; it must not rewrite Job2 freeze history.
- No hidden G taxonomy/definition/exposure-cap redefinition.
- 2026 remains sealed.

delegation:
Use at most 3 read-only analytical agents plus 1 coordinator inside this single ROADMAP_JOB when efficient.
- Agent A: 0050 benchmark parity + 2017-2025 yearly relative attribution.
- Agent B: Run One -> Run Two reconciliation + explicit 2025 bridge.
- Agent C: cross-module interaction, capital-utilization, liquidity, and execution attribution; later adversarial validation.
- Coordinator: sole repo writer/integrator.
During Job3B, only coordinator may implement/modify model/code; agents remain read-only validation/adversarial review.
No parallel core-model Jobs and no overlapping repo mutation.

BLOCK A1 — RUN ONE -> RUN TWO RECONCILIATION:
- Recover only exact Run One evidence/specs required for comparison; Run One is evidence, never current authority.
- Build a semantic/accounting bridge from Run One to frozen Job2 V2.
- Separate changes in Alpha identity/rules, G/Beta, liquidity eligibility, allocation/sizing, cash/overlap, execution pricing, forced exits, daily MTM/YEARLY_RESET accounting, and source/PIT treatment.
- Identify true strategy differences versus accounting/execution-realism differences.
- If exact Run One comparison cannot be reconstructed, state the exact missing evidence and continue every other Job3 block.

BLOCK A2 — FORMAL 0050 TOTAL RETURN PARITY:
- Establish Strategy vs 0050 Total Return using aligned dividend, corporate-action, calendar-year, year-end MTM, and NT$1,000,000 YEARLY_RESET conventions for 2017-2025.
- If benchmark source/convention is insufficient for formal status, label diagnostic and explain the exact gap. Do not invent data and do not stop other analysis.

BLOCK A3 — 2017-2025 MODULE ATTRIBUTION:
Attribute yearly relative performance/opportunity loss across Select, Entry, Profit, Exit, G, Crash, Recovery, Allocation/M, Sizing, liquidity eligibility, capital utilization/idle cash, Portfolio/Execution, Data/PIT, regime, and interactions.
Use before/after and ablation/contribution where practical. Do not infer causality from correlation alone.

BLOCK A4 — 2025 DEEP-DIVE:
- Explain why frozen Run Two/Job2 2025 differs from Run One and from other years.
- Diagnose NO_FILTER -> OBS5 -> OBS10 -> OBS20 degradation.
- Separate missing opportunities, liquidity-history restriction, G coverage/state, capital competition, allocation/sizing, execution, exit semantics, and data/PIT effects.
- 2025 may motivate a generalizable rule under the interpretation above; it may not create a 2025-only exception.

BLOCK A5 — CROSS-MODULE INTERACTION MATRIX:
Prioritize interaction evidence, including Alpha x G, Alpha x liquidity, G x liquidity, G x allocation/sizing, liquidity x capital utilization, allocation x execution, and regime x full stack.
Quantify annual/direct/interaction effects where practical.

BLOCK A6 — ROOT-CAUSE SYNTHESIS:
- Build integrated root-cause matrix: CONFIRMED / SUPPORTED_HYPOTHESIS / UNSUPPORTED.
- Classify structural, data/PIT, execution/accounting, regime, or cross-module causes.
- Form up to 3 genuinely distinct repair paths only when supported by the evidence.
- For each path record: causal mechanism, modules touched, expected effect, PIT risk, overfit risk, falsification test, and why it should generalize beyond 2025.

JOB3A_TO_JOB3B_TRANSITION:
- Do not stop merely because Job3A analysis is complete.
- If at least one generalizable evidence-backed repair path exists within the active contract, continue directly to Job3B.
- If no repair path survives evidence/falsification, produce the no-repair conclusion and stop at the Job3 -> Job4 user gate.
- If multiple repair paths form an irreducible material return-risk trade-off with no clear robust winner, stop for user decision.
- Do not broaden into reserved G-definition/topology/2026 decisions.

BLOCK B1 — FORM REPAIR CANDIDATES:
- Maximum 3 genuinely distinct repair paths.
- Do not count nearby parameter points (e.g. 8D/9D/10D/11D) as separate conceptual paths.
- Each Candidate must have an explicit interaction/root-cause hypothesis and complete reproducible definition.
- No year-specific rule.

BLOCK B2 — IMPLEMENT + ABLATE:
- Coordinator only writes code/model changes.
- Use bounded search around the evidence-backed hypothesis; no open-ended grid mining.
- Compare baseline vs repair and perform ablation/contribution where practical.
- If a candidate fails its mechanism/falsification test, eliminate it rather than retuning indefinitely.

BLOCK B3 — FULL-STACK VALIDATION:
For each serious finalist report at minimum:
- 2017-2025 YEARLY_RESET yearly end value / return
- Strategy vs 0050 Total Return yearly relative result
- profit_sum
- mean/worst MDD
- utilization and idle cash
- turnover
- execution/forced-exit/gap-adjustment behavior
- missed upside/opportunity loss where measurable
- losing-year behavior
- regime behavior
- annual effect of the repair
- PIT/source status
- parameter-neighborhood/stability where relevant
- whether benefits persist outside 2025

BLOCK B4 — ROBUSTNESS / ADVERSARIAL REVIEW:
- Explicitly test whether improvement is mostly one-year concentration.
- Reject narrow exact-point optima without stable neighborhood/support.
- Prefer the simplest repair when performance is materially similar.
- Record meaningful rejected alternatives and their failure modes.
- No 2026.

BLOCK B5 — INTEGRATED BASELINE:
- If one clear robust winner exists, create and validate INTEGRATED_BASELINE_V1 as the Job3 successor model.
- Preserve exact lineage from frozen Job2 baseline and record all changed modules/rules.
- Do not label it 2026-validated.
- Do not start Job4 automatically.
- If no clear winner exists, retain the frozen Job2 baseline as current and produce the Job3 no-repair/trade-off conclusion.

required_outputs:
- RESULTS/JOB3A_RUN1_RUN2_RECONCILIATION_20260921.md
- RESULTS/JOB3A_0050_RELATIVE_ATTRIBUTION_20260921.md
- RESULTS/JOB3A_2025_DEEP_DIVE_20260921.md
- RESULTS/JOB3A_INTERACTION_MATRIX_20260921.md
- RESULTS/JOB3A_ROOT_CAUSE_20260921.md
- RESULTS/JOB3B_REPAIR_CANDIDATE_COMPARISON_20260921.md when Job3B is entered
- RESULTS/JOB3_FINAL_DECISION_PACKAGE_20260921.md
- MODEL/INTEGRATED_BASELINE_V1 or canonical equivalent per existing module/version governance when a clear winner is promoted
- supporting durable matrices under DATA/derived/job3/ as needed
- concise CENTRAL/CURRENT_STATUS.md terminal sync

preflight_recovery_authority:
- DATA/Download/JOB3_PREFLIGHT_WORKSPACE_RECOVERY_AUTH_20260921.md

preflight_recovery_rule:
Before RUNNING lock, if normal do job preflight stops solely because of the covered stale-local-main plus completed-Job2 untracked-artifact condition, apply the reversible recovery authority exactly:
- inventory exact blocking untracked paths;
- quarantine/stash rather than delete uncertain/unique evidence;
- do not stage/commit leftovers merely to clean the tree;
- tracked modifications remain fail-closed;
- after clean worktree, fetch and fast-forward local main FF-only;
- local HEAD must equal b190069dbd48ea6de020bcd901b786b1586bd1da;
- then re-run do job for this SAME READY transaction.

terminal_behavior:
One outer RUNNING lock spans Job3A and authorized Job3B.
Intermediate agent completion, Job3A completion, candidate failure, backup, or internal checkpoint is not a user gate.
Stop only at:
1. JOB3_COMPLETE__INTEGRATED_BASELINE_V1__AWAITING_JOB4_USER_DECISION;
2. JOB3_COMPLETE__NO_ROBUST_REPAIR__AWAITING_JOB4_USER_DECISION;
3. an irreducible material trade-off explicitly reserved for user choice; or
4. a genuine all-paths-exhausted blocker with exact missing evidence and remaining-path disposition.
Do not start Job4 automatically. Do not inspect 2026.
