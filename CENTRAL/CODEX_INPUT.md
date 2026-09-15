status: COMPLETE
task_id: JOB81R-JOB1-ALPHA-STRENGTH-AUDIT-AND-FREEZE-DECISION-20260916
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: d559bb4662eeecae0d18d497cca3b5882eaea183
dispatch_parent_commit: 7b34acde67e34aa2a92537deade5a613df24e494
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB81R

use_skills: SKILLS/backup/SKILL.md, SKILLS/cleanup-research-artifacts/SKILL.md, SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/profit_sum/SKILL.md, SKILLS/release/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/cleanup-research-artifacts/SKILL.md, SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/profit_sum/SKILL.md, SKILLS/release/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

skill_scope_note:
- All listed skills are inherited for Run Two safety/workflow compatibility.
- No cleanup/archive action is authorized in this job; `cleanup-research-artifacts` is safety inheritance only.
- No optimization, promotion, release, or production action is authorized; optimize/release skills must not be used to change the frozen model.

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
- RESULTS/JOB80R_JOB1_FINAL_RESEARCH_CONTRACT_AND_RETAINED_TRADE_LEDGER_20260915.md
- DATA/derived/job1_final/job80r_final_research_contract_20260915/job1_research_contract.csv
- DATA/derived/job1_final/job80r_final_research_contract_20260915/unique_signal_registry.csv.gz
- DATA/derived/job1_final/job80r_final_research_contract_20260915/retained_policy_trade_ledger.csv.gz

objective:
Pause the pending Job1 research freeze long enough to perform one diagnostic-only Alpha Strength Audit. The user questions whether current alpha is genuinely strong enough. Do not tune or change any selector, threshold, weight, tier, exit policy, label, or formula. Measure how much incremental information each frozen selector/tier actually contributes relative to a strictly comparable baseline universe, and determine whether the current contract is strong enough to freeze or whether a specific alpha-discovery lane should be reopened.

This job is evidence/audit only. A conclusion that alpha is weak may authorize a future separately-dispatched research reopening, but JOB81R itself must not perform that reopening.

frozen_job1_contract:
Monster50:
- Radar: `B_PARENT_REFERENCE`
- Core: `B_SOFT_W0.5_S3.50`
- High-Precision: `NOT_ASSIGNED`
- retained policy: `M50_TERMINAL_40BD`
- native research label: next-tradable-open then >= +50% future high within 20 code sessions

Rapid20:
- Radar: `D93_8_PARENT_UNCAPPED`
- Core: `REFINE_S_R0.450_V2.500_D36_ON`
- High-Precision: `W_V2.100_R0.750_D36_ON`
- retained policy: `D46-MAX-T40-20BD`
- native research label: next-tradable-open then >= +30% future high within 10 market sessions

freeze_pause_rule:
- JOB80R `READY_FOR_FREEZE` is not revoked as reproducibility evidence, but the user freeze decision is temporarily deferred pending this audit.
- Do not mutate the JOB80 contract or artifacts.
- JOB81R may recommend: keep freeze path, reopen M50 alpha discovery, reopen Rapid20 alpha discovery, reopen a narrowly-defined stacking research stage, or remain inconclusive.
- Any actual reopening requires a later explicit dispatch.

critical_comparability_rule:
Every alpha lift comparison MUST use a denominator with the same:
- native label definition
- date window
- CA/admissibility semantics
- data/evaluation availability
- security universe / candidate eligibility scope appropriate to that comparison
Do not compare a selector precision against a base rate from a different universe and call it lift.
If an exact denominator cannot be reconstructed from already-materialized/current-authority data without opening broad new source work, report that lift as NA and state the missing denominator precisely.

phase_0_reproducibility_and_denominator_map:
Build a denominator map before computing any lift.
For each lane and each requested comparison, record:
- denominator_id
- date range
- eligible/evaluable row count
- positive row count
- native prevalence
- CA/admissibility rule
- source artifact/provenance
- whether the selector is a subset of that denominator
- whether the comparison is EXACTLY_COMPARABLE, CONDITIONALLY_COMPARABLE, or NOT_COMPARABLE

At minimum attempt these denominator classes using existing artifacts/current authority only:
A. Monster50 mother/evaluable universe under the frozen +50%/20-session label and CA semantics.
B. Monster50 Radar parent denominator for conditional Radar -> Core lift.
C. Rapid20 D93-8 parent denominator for Radar -> Core -> High-Precision conditional lift.
D. Cross-lane participating-event denominators for resonance diagnostics, keeping each lane's native label separate.

Do not broad-rescan Run One or start new source reconstruction merely to fill a denominator.

phase_1_alpha_strength_metrics:
For every EXACTLY_COMPARABLE or CONDITIONALLY_COMPARABLE selector/tier, compute at minimum:
- selected row count
- positives
- precision / event rate
- baseline prevalence on the matched denominator
- absolute lift in percentage points
- relative lift = selector precision / matched baseline prevalence
- odds ratio or odds lift where mathematically defined
- positive capture / recall within the matched denominator
- selection rate / compression ratio
- information concentration: positives retained per fraction of universe retained
- unique positive codes and year support
- episode recall using the existing lane-specific diagnostic definition where already materialized/reproducible
- incremental positives lost/retained versus parent tier

Required frozen tiers:
- M50 Radar
- M50 Core
- Rapid Radar
- Rapid Core
- Rapid High-Precision

Do not rank or promote political-style; this is non-political quantitative research. Do not change model rules.

phase_2_simple_baseline_challenge:
Test whether the current complexity is adding value beyond simple, already-reproducible references. No new parameter search is allowed.

Monster50:
- Compare frozen Radar/Core against the simplest existing reference streams already materialized in JOB74/JOB76 evidence, including uncapped M50-B parent and existing JOB74 percentile/hybrid references where their universes are exactly comparable.
- If a simpler single-component/median/percentile reference already exists in the saved artifacts, include it.
- Do NOT invent a new threshold, tune a new baseline, or rerun a search grid.

Rapid20:
- Treat `D93_8_PARENT_UNCAPPED` as the primary simple upstream technical baseline.
- Compare Core and High-Precision conditional lift against D93-8.
- Include archived D32/D36 clause replay and current outcome-safe rebuild only as existing descriptive references where exactly comparable.
- Do NOT create a new momentum rule or tune a baseline.

Directly answer: how much additional alpha does each extra layer buy, and at what compression/coverage cost?

phase_3_year_stability_and_concentration:
For each retained tier and matched baseline, produce yearly 2017-2025 or actually-supported-year tables with:
- denominator prevalence
- tier precision
- absolute lift
- relative lift
- selected count
- positives
- positive codes
- concentration by top codes and, for M50 where available, industry

Summarize stability without using a new walk-forward/OOS gate:
- number of supported years with positive lift
- median yearly lift
- worst yearly lift
- whether aggregate lift is dominated by one or two years
- whether a small number of codes/industries dominate results
2017-2025 remains the development set; this is a descriptive stability audit, not internal OOS validation.

phase_4_cross_lane_incremental_information:
Use JOB78 materialized resonance evidence and exact joins only; do not retune or create a combined rule.
Evaluate at minimum:
- M50 Core x Rapid Radar: exact / +/-1 / +/-3 sessions where materialized
- M50 Core x Rapid Core: exact / +/-1 / +/-3 where materialized
- M50 Core x Rapid High-Precision: exact / +/-1 / +/-3
- M50 Radar x Rapid High-Precision: exact / +/-1 / +/-3

For each pairing/window report separately for BOTH native outcomes:
- co-signal event count
- distinct codes
- co-signal precision
- matched standalone precision
- absolute lift
- relative lift
- yearly co-signal counts and yearly lift where sample permits
- concentration

Important:
- A strong M50 lift conditional on Rapid20 does not prove Rapid20's own native alpha improves.
- Preserve this asymmetry explicitly.
- Do not merge formulas, scores, objectives, or create allocation weights.

phase_5_trade_return_alpha_context:
Using the frozen JOB80 retained-policy ledger only, report descriptive economic-strength context by tier:
- mean/median realized return
- win rate
- profit factor
- p05/p95
- downside-tail rates
- MFE/MAE and giveback where available
- yearly mean/Profit_Sum diagnostics
- repeated-code concentration

Do not call this portfolio performance. Do not recompute exits or tune policies.
Purpose: distinguish a selector that has rare label precision but weak economic expectancy from one whose retained trades also show meaningful return quality.

phase_6_direct_alpha_verdicts:
Give separate evidence-based verdicts for these questions; do not hide behind one aggregate score:
1. Is M50 Radar providing meaningful enrichment over its matched mother/evaluable universe?
2. Does M50 Core materially improve on M50 Radar enough to justify its extra complexity/compression?
3. Is Rapid20 Core materially stronger than the D93-8 parent, or mostly a small precision gain with large coverage loss?
4. Is Rapid20 High-Precision a genuinely strong alpha pocket despite low coverage?
5. Is M50 x Rapid20 resonance stable enough across years to justify preserving a future stacking research hook?
6. Does current evidence support freezing Job1 as-is, or is there enough evidence of weak alpha to reopen a specific lane before freeze?

Do not use a synthetic single alpha score unless an exact formula already exists in authority. Prefer the metric table + explicit evidence statements.

terminal_decision_rules:
Choose exactly one recommendation:
- `JOB81R_ALPHA_AUDIT_SUPPORTS_JOB1_FREEZE`
  Use only if the frozen selectors show meaningful matched-universe enrichment and no lane clearly warrants additional alpha discovery before freeze.
- `JOB81R_REOPEN_M50_ALPHA_DISCOVERY`
  Use if M50 matched-universe lift/complexity benefit is weak or unstable enough that freezing would knowingly preserve a weak alpha lane.
- `JOB81R_REOPEN_RAPID20_ALPHA_DISCOVERY`
  Use if Rapid20 Core/High-Precision evidence is insufficient or unstable enough to warrant reopening its alpha research.
- `JOB81R_PRESERVE_LANES_AND_RESEARCH_STACKING_LATER`
  Use if individual lanes remain useful but the strongest incremental information is consistently cross-lane resonance; this does NOT authorize stacking work now.
- `JOB81R_ALPHA_STRENGTH_INCONCLUSIVE`
  Use if exact comparable denominators cannot be reconstructed sufficiently for a defensible verdict.

No recommendation automatically changes/freeze/reopens any model. It only identifies the next user decision.

agent_policy:
- Use ONE existing/reused suitable Job1 research executor/context only.
- Do not create, spawn, or dispatch any new agent/subagent/worker.
- If direct resume is unavailable, use compact baton/state handoff to an already-existing suitable context only.
- Operational reuse must not merge M50 and Rapid20 semantics.

boundaries:
- Diagnostic-only audit; no selector or exit tuning.
- No new feature engineering or threshold search.
- No mandatory Top-K/day cap.
- No formula/score/model merge.
- No allocation, sizing, capital scheduling, NAV, portfolio MDD/CAGR, G/TW-G, Crash, Recovery, or Job2+ work.
- No formal source/PIT certification changes or blocker relaxation.
- No release/production promotion.
- No cleanup/archive action beyond normal Temporary Sweep; cleanup skill is not execution-authorized.
- No broad Run One/repo rescan; use current authority and materialized JOB74/JOB76/JOB77/JOB78/JOB80 artifacts plus narrowly targeted pointers only.
- 2026 remains sealed: no 2026 strategy prices, outcomes, trades, validation, tuning, or comparison.

implementation_and_artifacts:
- Reuse existing materialized artifacts whenever possible; do not rebuild upstream selector streams if saved streams suffice.
- Persist under `DATA/derived/job1_alpha_audit/job81r_alpha_strength_audit_20260916/`:
  - `denominator_map.csv`
  - `alpha_strength_metrics.csv`
  - `yearly_alpha_stability.csv`
  - `simple_baseline_comparison.csv`
  - `cross_lane_incremental_information.csv`
  - `trade_return_context.csv`
  - supporting concentration tables as needed
- Primary result: `RESULTS/JOB81R_JOB1_ALPHA_STRENGTH_AUDIT_20260916.md`
- `CENTRAL/CURRENT_STATUS.md` concise replace-not-append terminal sync showing freeze remains pending user decision after audit.
- Focused tests for denominator identity, lift math, odds math, exact/conditional comparability, no-2026 barrier, no model mutation, and cross-lane join windows.
- Temporary Sweep before terminal completion; no cleanup campaign.

completion: JOB81R_JOB1_ALPHA_STRENGTH_AUDIT_COMPLETE | JOB81R_JOB1_ALPHA_STRENGTH_AUDIT_BLOCKED | JOB81R_JOB1_ALPHA_STRENGTH_AUDIT_FAILED
