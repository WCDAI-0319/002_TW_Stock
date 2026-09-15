status: COMPLETE
task_id: JOB78R-JOB1-TIERED-SELECT-ENTRY-CONTRACT-AND-CROSS-LANE-DIAGNOSTIC-20260915
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: a2553a244d219428afaa8b31a2f13a6c1d9ae770
dispatch_parent_commit: e20b1b8f70bf5d2cdc656bda4b2d60d44a83288e
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB78R

use_skills: SKILLS/research/SKILL.md, SKILLS/data/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/research/SKILL.md, SKILLS/data/SKILL.md, SKILLS/performance/SKILL.md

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

objective:
Formalize and measure the Job1 Select/Entry architecture implied by current evidence: early validity filters remain hard, alpha discovery remains broad, each independent selector lineage retains explicit signal tiers, and any true narrowing is deferred until later pool/portfolio stages. Do not merge Monster50 and Rapid20 formulas and do not perform allocation/sizing.

research_principle:
Use the architecture `broad radar -> core/selective tier -> high-precision tier where evidence exists -> later stacking/narrowing`.
- Missing an alpha candidate early is irreversible, so do not over-tighten upstream discovery merely to maximize precision.
- Invalid/untradable/CA-broken/data-broken rows remain hard-filtered early.
- Alpha tiers are preserved as separate semantic outputs, not forced into one winner.
- Cross-lane resonance is diagnostic only in Job1; it must not become an implicit combined selector or capital-allocation rule.
- 2017-2025 outcomes may be used for research diagnostics. 2026 remains sealed.

frozen_two_lane_state:
MONSTER50:
- Radar/Coverage reference: uncapped M50-B parent from JOB74R.
- Core research candidate: `B_SOFT_W0.5_S3.50` from JOB76R.
- High-Precision tier: DO NOT invent one. The old capped M50-B ~10.857% result is capacity/ranking diagnostic only and cannot become a semantic High-Precision tier merely because it has high precision. If no uncapped reproducible high-precision M50 rule already exists in JOB74/JOB76 evidence, record `NOT_ASSIGNED`.

RAPID20:
- Radar/Coverage reference: `D93_8_PARENT_UNCAPPED`.
- Core/selective research candidate: `REFINE_S_R0.450_V2.500_D36_ON`.
- High-Precision research tier: explicitly retain `W_V2.100_R0.750_D36_ON` from JOB77R (29.3233% precision; 133 CA-admissible rows; lower episode coverage). Do not discard it because of lower coverage; its role is high conviction, not core replacement.

phase_1_tier_contract:
Create a machine-readable tier contract with, for every lane/tier:
- exact selector id
- lineage
- role: RADAR | CORE | HIGH_PRECISION | DIAGNOSTIC_ONLY | NOT_ASSIGNED
- native objective/label
- allowed fields / upstream owner
- candidate count and CA-admissible count
- positive count / precision
- date-code recall
- episode recall with the lane's existing diagnostic definition
- distinct positive codes / year support
- known concentration caveats
- whether tier is nested inside its parent reference
- promotion status = RESEARCH_ONLY
Do not retune formulas in this phase.

phase_2_incremental_value_within_lane:
Measure, without changing any rules:
- Radar -> Core retained candidates, discarded candidates, retained positives, discarded positives, precision gain, episode-recall loss/gain.
- Rapid20 Core -> High-Precision: overlap, incremental positives unique to High-Precision, positives unique to Core, precision difference, episode-coverage difference, code/year concentration.
- Monster50: if no valid High-Precision semantic tier exists, do not manufacture one; report only Radar -> Core and leave the high-precision slot open.
Purpose: make clear what information each tier preserves for later stacking.

phase_3_cross_lane_resonance_diagnostic:
Keep M50 and Rapid20 model identities separate. Using their already-materialized candidate streams only, measure descriptive co-signal structure for 2017-2025:
- same date + same code overlap
- same code within +/-1 market session
- same code within +/-3 market sessions
- pairings at minimum:
  M50 Core x Rapid20 Radar
  M50 Core x Rapid20 Core
  M50 Core x Rapid20 High-Precision
  M50 Radar x Rapid20 High-Precision
- candidate counts, distinct codes, year distribution, concentration
- descriptive native-outcome precision for co-signals under BOTH native labels separately: M50 +50%/20-session and Rapid20 +30%/10-session
- compare co-signal native outcome rates to each contributing tier's standalone rate
These are diagnostics of potential future stacking value only. Do not use them to create or tune a combined rule in JOB78R.

phase_4_job1_select_entry_contract_decision:
Answer directly:
1. Does current evidence support `broad-first, tiered-select, later-tighten` as the Job1 Select/Entry architecture?
2. Which tiers are formally retained in each lane?
3. Does Rapid20 High-Precision add a distinct useful signal role despite low coverage?
4. Is any Monster50 High-Precision semantic tier currently justified without relying on a Top-K cap?
5. Do M50/Rapid20 co-signals show enough descriptive lift to preserve a future stacking hook, without merging models now?
6. Is Select/Entry research sufficiently organized to proceed to the next Job1 component (Profit/Hold/Exit research) while preserving all current tiers?

important_boundaries:
- No new Select/Entry formula tuning in this job.
- No mandatory Top-K/day cap.
- No allocation, sizing, execution, portfolio, NAV, G/TW-G, Crash, Recovery, Job2+ work.
- No Profit/Hold/Exit optimization yet; this job only prepares the Select/Entry contract and diagnostics.
- No source/PIT certification relaxation.
- No 2026 prices/outcomes.
- No broad Run One rescan.
- No merging M50 and Rapid20 into one formula/model identity.

agent_policy:
- Reuse/resume ONE existing suitable research/coordinator executor only.
- Do not create, spawn, or dispatch any new agent/subagent/worker.
- Executor unification is operational only; Monster50 and Rapid20 semantic lineages remain separate.
- If resume is unavailable, use compact baton/state handoff into an already-existing suitable executor context only.

implementation_and_artifacts:
- Reuse JOB76R and JOB77R materialized candidate/evaluation artifacts; do not recompute upstream models unless needed for deterministic join keys.
- Persist tier contract, within-lane incremental tables, cross-lane resonance tables, and concise decision evidence under `DATA/derived/job1_select_entry/job78r_tier_contract_20260915/` or equivalent clear scoped path.
- Preserve exact selector ids and native label definitions.
- Temporary Sweep before terminal completion.
- Focused tests for tier-role assignment, no accidental Top-K promotion, exact join/window semantics, no-2026 barrier, and comparison math.

outputs:
- machine-readable two-lane tier contract
- within-lane incremental-value table
- cross-lane resonance table for exact/+1/+3 session windows
- concise Job1 Select/Entry architecture decision
- `RESULTS/JOB78R_JOB1_TIERED_SELECT_ENTRY_CONTRACT_AND_CROSS_LANE_DIAGNOSTIC_20260915.md`
- `CENTRAL/CURRENT_STATUS.md` concise replace-not-append terminal sync

terminal_recommendation_exactly_one_of:
- JOB78R_TIERED_SELECT_ENTRY_CONTRACT_RECOMMENDED
- JOB78R_TIERED_SELECT_ENTRY_CONTRACT_INCONCLUSIVE
- JOB78R_TIERED_SELECT_ENTRY_CONTRACT_BLOCKED

completion: JOB78R_JOB1_TIERED_SELECT_ENTRY_CONTRACT_AND_CROSS_LANE_DIAGNOSTIC_COMPLETE | JOB78R_JOB1_TIERED_SELECT_ENTRY_CONTRACT_AND_CROSS_LANE_DIAGNOSTIC_BLOCKED | JOB78R_JOB1_TIERED_SELECT_ENTRY_CONTRACT_AND_CROSS_LANE_DIAGNOSTIC_FAILED
