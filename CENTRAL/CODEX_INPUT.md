status: READY
task_id: JOB3A-0050-RELATIVE-ATTRIBUTION-RECONCILIATION-20260921
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 4b4c242184973f685699e30d34285346cb5235ad
dispatch_parent_commit: 9e605e64fa32e8929b00778478c74b5d29b773c5
mainline_job: JOB3
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB3ATTR
use_skills: SKILLS/research/SKILL.md,SKILLS/data/SKILL.md,SKILLS/validation/SKILL.md,SKILLS/performance/SKILL.md,SKILLS/profit_sum/SKILL.md,SKILLS/backup/SKILL.md,SKILLS/rule_audit/SKILL.md,SKILLS/workspace-hygiene/SKILL.md
additional_skills: global:diagnosing-bugs,global:code-review

objective:
Execute Roadmap Job3A only: freeze the Job2 model, reconcile Run One -> Run Two, compare Strategy vs formal 0050 Total Return yearly for 2017-2025, perform explicit 2025 deep-dive, and build cross-module attribution/interaction evidence. Produce root causes and a bounded Job3B repair proposal. Do NOT repair, tune, reopen Job2, or inspect 2026.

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
7. only exact evidence pointers required by each attribution block
Do not full-repo rescan. RESULTS is cold evidence unless an exact pointer is required.

frozen_boundaries:
- Job2 lifecycle Freeze is immutable in Job3A.
- COMPOSITION_027, LIGHT_SWITCH_015, EQUAL_SCORE_BASELINE, UNCAPPED_EQUAL_M_BASELINE, OBSERVABLE_10D, FIRST_TRADABLE_OPEN_FORCED_EXIT are frozen.
- Job1 Select / Entry / Profit / Exit remain frozen.
- No tuning, no repair, no Candidate promotion, no Module Version change.
- No year-specific exceptions or 2025 fitting.
- No hidden G redefinition.
- 2026 remains sealed and must not be read for strategy outcome.
- Job3B is NOT authorized.

delegation:
User explicitly authorizes up to 3 read-only analysis agents plus 1 coordinator inside this single ROADMAP_JOB.
- Agent A: 0050 benchmark parity + 2017-2025 yearly relative attribution.
- Agent B: Run One -> Run Two reconciliation + explicit 2025 bridge.
- Agent C: cross-module interaction, capital-utilization, liquidity, and execution attribution.
- Coordinator: sole repo writer/integrator; reconcile overlaps/contradictions and produce root-cause matrix.
Agents must not mutate overlapping files or create parallel core-model Jobs. If delegation is unavailable or inefficient, continue single-threaded rather than stop.

BLOCK A1 — RUN ONE -> RUN TWO RECONCILIATION:
- Recover only exact Run One evidence/specs required for comparison; Run One is evidence, never current authority.
- Build a semantic/accounting bridge from Run One to frozen Job2 V2.
- Separate changes in Alpha identity/rules, G/Beta, liquidity eligibility, allocation/sizing, cash/overlap, execution pricing, forced exits, daily MTM/YEARLY_RESET accounting, and source/PIT treatment.
- Identify which apparent performance differences are true strategy differences versus accounting/execution realism differences.
- If exact Run One comparison cannot be reconstructed, state the missing evidence precisely and continue every other Job3A block.

BLOCK A2 — FORMAL 0050 TOTAL RETURN PARITY:
- Establish Strategy vs 0050 Total Return on aligned dividend, corporate-action, calendar-year, year-end MTM, and NT$1,000,000 YEARLY_RESET conventions.
- Use 2017-2025 only.
- If benchmark source/convention is insufficient for formal status, mark diagnostic and explain exact gap; do not invent data and do not stop other analysis.

BLOCK A3 — 2017-2025 MODULE ATTRIBUTION:
Attribute yearly relative performance and opportunity loss across:
Select, Entry, Profit, Exit, G, Crash, Recovery, Allocation/M, Sizing, liquidity eligibility, capital utilization/idle cash, Portfolio/Execution, Data/PIT, regime, and module interactions.
Use before/after and ablation/contribution where practical. Do not attribute causality from correlation alone.

BLOCK A4 — 2025 DEEP-DIVE:
- Explain why frozen Run Two/Job2 2025 differs from Run One and from other years.
- Explicitly test the observed NO_FILTER -> OBS5 -> OBS10 -> OBS20 degradation pattern as diagnosis only.
- Separate missing opportunities, liquidity-history restriction, G coverage/state, capital competition, execution, exit semantics, and data/PIT effects.
- Do not tune to improve 2025 and do not create a 2025 exception.

BLOCK A5 — CROSS-MODULE INTERACTION MATRIX:
- Do not analyze modules only in isolation.
- Build interaction evidence for important pairs/triads, especially Alpha x G, Alpha x liquidity, G x liquidity, G x allocation/sizing, liquidity x capital utilization, allocation x execution, and regime x the full stack.
- Quantify annual effect where practical and distinguish direct effect from interaction effect.

BLOCK A6 — ROOT-CAUSE SYNTHESIS / JOB3B PROPOSAL:
- Produce one integrated root-cause matrix with evidence level: CONFIRMED / SUPPORTED_HYPOTHESIS / UNSUPPORTED.
- Identify whether each weakness is structural, data/PIT, execution/accounting, regime-specific, or cross-module interaction.
- Recommend up to 3 genuinely distinct Job3B repair hypotheses only if supported.
- For each proposed repair: modules touched, expected mechanism, PIT risk, overfit risk, required before/after and ablation test, and explicit no-year-specific rule.
- Do not execute any repair.

required_outputs:
- RESULTS/JOB3A_RUN1_RUN2_RECONCILIATION_20260921.md
- RESULTS/JOB3A_0050_RELATIVE_ATTRIBUTION_20260921.md
- RESULTS/JOB3A_2025_DEEP_DIVE_20260921.md
- RESULTS/JOB3A_INTERACTION_MATRIX_20260921.md
- RESULTS/JOB3A_ROOT_CAUSE_AND_JOB3B_DECISION_PACKAGE_20260921.md
- supporting durable derived matrices under DATA/derived/job3a/ as needed
- update CENTRAL/CURRENT_STATUS.md only at durable conclusion/genuine blocker

terminal_behavior:
Continue through all Job3A blocks. Intermediate agent completion, partial attribution, missing one optional ablation, or an internal COMPLETE is not a user gate. Stop only at:
1. JOB3A_COMPLETE__AWAITING_JOB3B_USER_DECISION, or
2. a genuine all-paths-exhausted blocker with exact missing evidence and remaining-path disposition.
Do not start Job3B automatically.

preflight_recovery_authority:
- DATA/Download/JOB3A_PREFLIGHT_WORKSPACE_RECOVERY_AUTH_20260921.md

preflight_recovery_rule:
If normal do job preflight stops before RUNNING solely because of the local Job2 leftover/untracked-artifact and stale-local-main condition covered by the authority above, apply that reversible recovery exactly, then re-run do job for this same READY task. Do not convert recovery into Job3A execution before the RUNNING lock.
