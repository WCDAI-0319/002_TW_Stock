status: COMPLETE
task_id: JOB80R-JOB1-FINAL-RESEARCH-CONTRACT-AND-RETAINED-TRADE-LEDGER-20260915
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 1ae561dff41821b8ac79b0025e3a728f89105f6f
dispatch_parent_commit: 33cbc03c5cf7a5f5336d63c89b5958e4c4fc2b63
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB80R

use_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/profit_sum/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/profit_sum/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- README.md
- AGENTS.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md
- MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml
- MODEL/Monster50/MONSTER50_CURRENT_DEFINITION.md
- MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md
- RESULTS/JOB76R_M50_B_D20_INSPIRED_SAME_LINEAGE_REFINEMENT_20260915.md
- RESULTS/JOB77R_RAPID20_INDEPENDENT_SELECT_ENTRY_RESEARCH_20260915.md
- RESULTS/JOB78R_JOB1_TIERED_SELECT_ENTRY_CONTRACT_AND_CROSS_LANE_DIAGNOSTIC_20260915.md
- RESULTS/JOB79R_JOB1_TWO_LANE_PROFIT_HOLD_EXIT_AND_INDEPENDENT_TRADE_LEDGER_20260915.md
- DATA/derived/job1_select_entry/job78r_tier_contract_20260915/two_lane_tier_contract.csv
- DATA/derived/job1_profit_hold_exit/job79r_two_lane_20260915/independent_trade_ledger.csv.gz

objective:
Assemble the final Job1 research contract from already-completed Select/Entry and Profit/Hold/Exit evidence. This is a freeze/readiness assembly job, not another optimization round. Do not change selector formulas, thresholds, tier membership, native objectives, or retained policy parameters.

Preserve Monster50 and Rapid20 as separate lineages. Produce one deterministic retained-policy research ledger, one unique-signal/tier-membership registry, exact lineage/policy contracts, and a final Job1 readiness audit stating what is complete versus what remains blocked by source/PIT certification or later Job2 ownership.

frozen_select_entry_contract:
Monster50:
- Radar: `B_PARENT_REFERENCE`
- Core: `B_SOFT_W0.5_S3.50`
- High-Precision: `NOT_ASSIGNED`

Rapid20:
- Radar: `D93_8_PARENT_UNCAPPED`
- Core: `REFINE_S_R0.450_V2.500_D36_ON`
- High-Precision: `W_V2.100_R0.750_D36_ON`

frozen_retained_policy_contract:
Monster50:
- Radar -> `M50_TERMINAL_40BD`
- Core -> `M50_TERMINAL_40BD`
- meaning: transparent 40BD terminal research comparator; no active D42/D44 policy promotion from JOB79R

Rapid20:
- Radar -> `D46-MAX-T40-20BD`
- Core -> `D46-MAX-T40-20BD`
- High-Precision -> `D46-MAX-T40-20BD`

Important:
- These are retained 2017-2025 in-sample research policies, not production deployment claims.
- Do not reopen D42/D44/D46 tuning.
- Do not infer that M50 +50%/20-session or Rapid +30%/10-session research labels are live take-profit/holding rules.

phase_0_authority_and_backup_gate:
- Because this job may create/update a Job1 final research contract/authority artifact, follow `SKILLS/backup/SKILL.md` for any existing authority file that will be modified.
- Prefer creating a scoped new contract artifact rather than rewriting unrelated authority.
- Do not perform cleanup/archive actions; no cleanup skill is authorized for JOB80R.
- Incremental reads only. No broad Run One rescan.

phase_1_reconcile_frozen_inputs:
Reconcile JOB78 and JOB79 artifacts without recomputing upstream selection unless required for deterministic integrity checks.
Verify exactly:
- selector ids and tier roles match JOB78
- retained policy ids match JOB79
- every retained-policy trade maps to a frozen lane/tier selector event
- next-open entry semantics are unchanged
- all signal/entry/exit dates remain <= 2025
- no 2026 rows or prices are consumed
- no null/unknown policy id is silently converted to zero/default
- unavailable values remain NA

phase_2_unique_signal_registry:
Create a machine-readable unique signal registry keyed at minimum by `lane + signal_date + code`.
For each unique signal retain explicit membership flags/fields such as:
- is_radar
- is_core
- is_high_precision
- selector_ids / tier memberships
- CA/admissibility state where available
- native label context only as research metadata, never as decision input

Purpose:
- Nested tiers must not be mistaken for different underlying stock signals.
- Do NOT deduplicate them away from the tier-specific retained-policy ledger.
- Report both counts: unique underlying lane/date/code signals and tier-membership trade rows.
- For M50, Core must be traceable as a subset/relationship to its Radar family where current evidence supports it.
- For Rapid20, Core and High-Precision remain distinct tier memberships under the Radar parent; preserve overlap exactly rather than assuming disjointness.

phase_3_retained_policy_trade_ledger:
Materialize one final retained-policy research ledger containing ONLY the retained lane x tier x policy combinations listed above.
Required fields where available:
- lane
- tier
- selector_id
- signal_date
- code
- entry_date
- entry_price
- policy_id
- exit_date
- exit_price
- exit_reason
- holding_sessions
- realized_return
- MFE
- MAE
- peak_return
- giveback_from_peak
- source_job / provenance pointer

Rules:
- Every tier membership remains an independent research trade row.
- Overlapping tiers and same-code repeats are preserved.
- No cash competition, allocation, position sizing, capacity, netting, NAV, compounding, CAGR, or portfolio MDD.
- `Profit_Sum` remains a non-portfolio arithmetic diagnostic only.
- Do not synthesize missing exits beyond JOB79 retained-policy semantics.

phase_4_final_metrics_and_reconciliation:
For each retained lane x tier contract reproduce/freeze the JOB79 retained-policy metrics and verify exact reconciliation against the final retained-policy ledger:
- trade count
- mean / median realized return
- win rate
- profit factor
- Profit_Sum (explicitly NON_PORTFOLIO)
- downside-tail counts
- holding-duration summary
- MFE / MAE summary
- giveback summary
- yearly support/stability
- code concentration/repeat-code diagnostics

Any discrepancy versus JOB79 must be explained as a deterministic ledger-scope difference, not tuned away.

phase_5_job1_final_research_contract:
Create a concise machine-readable and human-readable Job1 research contract that explicitly freezes the current research state:

A. Monster50 lane
- native research objective/label semantics
- Radar and Core selector ids
- no High-Precision tier assigned
- retained policy `M50_TERMINAL_40BD`
- cross-lane resonance remains diagnostic-only future stacking evidence
- formal source/release blockers remain open

B. Rapid20 lane
- native research objective/label semantics
- Radar/Core/High-Precision selector ids
- retained policy `D46-MAX-T40-20BD` for all retained tiers
- High-Precision tier remains a conviction tier, not a replacement for Core/Radar
- formal source/PIT certification remains blocked

C. Shared Job1 accounting
- independent-trade semantics
- unique-signal registry semantics
- nested tier semantics
- no portfolio accounting
- no cross-lane model merge
- 2026 sealed

Do NOT collapse M50 and Rapid20 into one selector or score.

phase_6_readiness_and_gap_audit:
Answer directly:
1. Are Universe/Select/Entry/Profit/Hold/Exit/Independent-Trade-Ledger research components sufficiently specified and reproducible for Job1 research freeze?
2. Which exact elements remain research-only because of formal source/PIT certification blockers?
3. Are any model-formula or parameter decisions still unresolved inside Job1, excluding formal source certification and later Job2 portfolio ownership?
4. Is any additional 2017-2025 alpha/exit tuning genuinely required before Job1 freeze, or would it now be churn?
5. What exact next gate follows if Job1 research contract is complete: source/PIT closure, user freeze decision, or later Job2 authorization? Do not start that next gate in JOB80R.

job1_freeze_decision_rules:
- If all research semantics, selector tiers, retained policies, and ledgers reconcile and no unresolved Job1 model parameter remains, recommend `JOB1_RESEARCH_CONTRACT_READY_FOR_FREEZE` even if formal source/release remains blocked.
- Do NOT claim production-ready, PIT-certified, or deployable.
- Source/PIT blockers are allowed to remain explicit blockers without reopening model research.
- If a genuine unresolved model-semantic/parameter gap remains, report it precisely and recommend not freezing.

agent_policy:
- Reuse ONE existing/reused suitable Job1 executor/context only.
- Do not create, spawn, or dispatch any new agent/subagent/worker.
- If direct resume is unavailable, use compact baton/state handoff to an already-existing suitable context only.
- Operational reuse must not merge M50 and Rapid20 semantics.

boundaries:
- 2017-2025 only for reconciliation; no new fine-tuning is authorized.
- 2026 remains sealed: no 2026 strategy outcomes, prices, trade returns, tuning, or validation.
- No Select/Entry tuning.
- No Profit/Hold/Exit tuning.
- No new High-Precision M50 rule.
- No cross-lane resonance rule or combined score.
- No G/TW-G, Crash, Recovery, allocation, sizing, capital scheduling, NAV, portfolio MDD/CAGR, or Job2+ work.
- No formal source/PIT certification changes or blocker relaxation.
- No release/production promotion.
- No cleanup/archive campaign.
- No broad repo/Run One rescan.

implementation_and_artifacts:
- Reuse JOB78/JOB79 artifacts directly.
- Persist scoped outputs under `DATA/derived/job1_final/job80r_final_research_contract_20260915/`.
- Produce at minimum:
  - `unique_signal_registry.csv.gz` or equivalent
  - `retained_policy_trade_ledger.csv.gz` or equivalent
  - `retained_policy_metrics.csv`
  - `job1_research_contract.csv` or yaml/json equivalent
  - reconciliation/audit table
- Human-readable terminal result:
  `RESULTS/JOB80R_JOB1_FINAL_RESEARCH_CONTRACT_AND_RETAINED_TRADE_LEDGER_20260915.md`
- If a canonical Job1 research contract file is added under `MODEL/`, label it explicitly `RESEARCH_ONLY__NOT_PIT_CERTIFIED__2026_SEALED` and preserve prior authority via backup requirements.
- `CENTRAL/CURRENT_STATUS.md` concise replace-not-append terminal sync.
- Temporary Sweep before terminal completion; do not invoke cleanup/archive actions.
- Focused tests for exact tier/policy binding, unique-signal membership, ledger reconciliation, no-2026 barrier, and non-portfolio accounting semantics.

terminal_recommendation_exactly_one_of:
- JOB1_RESEARCH_CONTRACT_READY_FOR_FREEZE
- JOB80R_JOB1_RESEARCH_CONTRACT_INCOMPLETE
- JOB80R_JOB1_RESEARCH_CONTRACT_BLOCKED

completion: JOB80R_JOB1_FINAL_RESEARCH_CONTRACT_AND_RETAINED_TRADE_LEDGER_COMPLETE | JOB80R_JOB1_FINAL_RESEARCH_CONTRACT_AND_RETAINED_TRADE_LEDGER_BLOCKED | JOB80R_JOB1_FINAL_RESEARCH_CONTRACT_AND_RETAINED_TRADE_LEDGER_FAILED
