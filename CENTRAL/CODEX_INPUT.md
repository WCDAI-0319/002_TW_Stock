status: COMPLETE
task_id: JOB82R-RAPID20-GLOBAL-DENOMINATOR-AND-CAUSAL-STACKING-ALPHA-RESEARCH-20260916
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 3ab52a2edd4e506d5530a8b0866b64d5930967f1
dispatch_parent_commit: c6029c55cf3ad8f5053c5a0196cb642bb267f903
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB82R

use_skills: SKILLS/backup/SKILL.md, SKILLS/cleanup-research-artifacts/SKILL.md, SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/profit_sum/SKILL.md, SKILLS/release/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/cleanup-research-artifacts/SKILL.md, SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/profit_sum/SKILL.md, SKILLS/release/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

skill_scope_note:
- Full Run Two safety/workflow inheritance is retained.
- No cleanup/archive action is authorized; `cleanup-research-artifacts` is safety inheritance only.
- No release/production promotion is authorized.
- `optimize` is allowed only for the bounded stacking configuration family explicitly defined below; no open-ended feature/threshold search.

authority:
- README.md
- AGENTS.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md
- MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml
- MODEL/Monster50/MONSTER50_CURRENT_DEFINITION.md
- MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md
- RESULTS/JOB77R_RAPID20_INDEPENDENT_SELECT_ENTRY_RESEARCH_20260915.md
- RESULTS/JOB78R_JOB1_TIERED_SELECT_ENTRY_CONTRACT_AND_CROSS_LANE_DIAGNOSTIC_20260915.md
- RESULTS/JOB79R_JOB1_TWO_LANE_PROFIT_HOLD_EXIT_AND_INDEPENDENT_TRADE_LEDGER_20260915.md
- RESULTS/JOB80R_JOB1_FINAL_RESEARCH_CONTRACT_AND_RETAINED_TRADE_LEDGER_20260915.md
- RESULTS/JOB81R_JOB1_ALPHA_STRENGTH_AUDIT_20260916.md
- DATA/derived/job1_alpha_audit/job81r_alpha_strength_audit_20260916/denominator_map.csv
- DATA/derived/job1_alpha_audit/job81r_alpha_strength_audit_20260916/cross_lane_incremental_information.csv
- DATA/derived/job1_alpha_audit/job81r_alpha_strength_audit_20260916/cross_lane_yearly_alpha_stability.csv
- DATA/derived/job1_final/job80r_final_research_contract_20260915/unique_signal_registry.csv.gz
- DATA/derived/job1_final/job80r_final_research_contract_20260915/retained_policy_trade_ledger.csv.gz

objective:
Do the two unresolved alpha tasks together, sequentially in one job:
1. Materialize the missing complete Rapid20 global native-label denominator (positives + negatives) under exactly matched 2017-2025/actually-supported research-proxy semantics, then recompute Rapid20 global alpha strength with defensible matched-universe lift metrics.
2. Using only already-frozen M50 and Rapid20 tier memberships, run one bounded CAUSAL cross-lane stacking-alpha research stage. This is a new research overlay over existing signals, not a merge of raw feature formulas or model identities.

The order is mandatory: denominator closure first, stacking research second. Do not use the stacking result to excuse a missing denominator or infer Rapid global alpha.

freeze_state:
- JOB80 remains the last reproducible frozen-contract candidate.
- JOB81 paused the user freeze decision because alpha strength remained inconclusive.
- JOB82 may produce a new STACKING_RESEARCH_ONLY overlay candidate, but must not silently rewrite/freeze JOB80.
- Final freeze remains a later explicit user decision.

frozen_base_lineages:
Monster50:
- Radar: `B_PARENT_REFERENCE`
- Core: `B_SOFT_W0.5_S3.50`
- High-Precision: `NOT_ASSIGNED`
- retained policy context: `M50_TERMINAL_40BD`
- native label: next-tradable-open then >= +50% future high within 20 code sessions

Rapid20:
- Radar: `D93_8_PARENT_UNCAPPED`
- Core: `REFINE_S_R0.450_V2.500_D36_ON`
- High-Precision: `W_V2.100_R0.750_D36_ON`
- retained policy context: `D46-MAX-T40-20BD`
- native label: next-tradable-open then >= +30% future high within 10 market sessions

Do not retune these base selectors or policies.

critical_comparability_rule:
Every prevalence/lift comparison must use the same native label, date support, CA/admissibility semantics, evaluability horizon, and security universe. Different denominators may not be substituted. If an exact denominator cannot be materialized, report NA and the precise blocker.

PHASE 1 ??RAPID20 GLOBAL DENOMINATOR MATERIALIZATION

rapid_global_denominator_goal:
Materialize a full positive-and-negative native Rapid20 evaluable universe suitable for measuring the D93-8 Radar selector against a genuine global baseline.

Primary comparison support:
- Use the exact years for which D93-8 frozen prior-year thresholds and selector operation are supported: 2018-2025, unless current authority proves a wider exact support range.
- The denominator must NOT include unsupported 2017 merely to match the old positive-only diagnostic universe.
- Also preserve a separate 2017-2025 positive-only reconciliation view if useful, but do not use it as the primary prevalence denominator for D93-8 lift.

Denominator row semantics:
A row is one `date + code` observation that, on that date:
- belongs to the same research-proxy security/universe ownership used by the reproducible Rapid20 D93-8 research lane;
- has enough strictly historical observations to compute the D93-8 feature family required for comparability (`ret60`, `ret10`, `vol20`, `vol5_20`, `rs20` and any required prior transforms) without requiring that it PASS the D93 thresholds;
- is CA-quarantine-clean under the same existing 60-session semantics;
- has a valid next tradable open for hypothetical entry;
- has the full 10-session future evaluation path needed to determine the native +30% label entirely within <=2025;
- is not filled or extended with 2026 observations;
- follows existing fail-closed data/lifecycle semantics of the research proxy.

Important distinction:
- GLOBAL_NATIVE_EVALUABLE = feature/evaluation-ready research universe before D93 threshold selection.
- D93_8_PARENT_UNCAPPED = subset that passes the frozen D93 prior-year thresholds.
Do not define the global denominator as the D93 parent itself.

Required reconciliation:
- total global rows
- positive/negative rows
- global prevalence
- year counts/prevalence
- distinct codes
- CA/data exclusions
- mapping of all 1,634 JOB77 D93 Radar rows into the denominator or explicit explanation of any deterministic mismatch
- reconcile the prior 65,105 positive-only 2017-2025 diagnostic population without treating it as the denominator if year/universe semantics differ

Required Rapid alpha metrics after denominator closure:
- Radar vs global: precision, absolute lift, relative lift, odds ratio, selection rate/compression, positive recall, information concentration
- Core vs Radar and Core vs global
- High-Precision vs Core, vs Radar, and vs global where exact
- yearly lift and worst/median year
- code concentration and positive-code breadth
- existing Rapid episode diagnostics where reproducible
- exact denominator provenance and machine-readable manifest

This phase is denominator/data materialization + audit only. Do not change Rapid selector rules.

PHASE 2 ??CAUSAL STACKING RESEARCH CONTRACT

research_question:
Does a simple, causal conjunction/confirmation layer over the already-frozen M50 and Rapid20 tier memberships produce a materially stronger and reasonably stable alpha pocket than either lane alone, while preserving the two base lineages unchanged?

No raw-feature merge:
- The stacking layer may use ONLY frozen membership/event identity: lane, tier, code, signal date, and deterministic session distance/order.
- Do not use raw M50/Rapid feature values to invent a combined score.
- Do not add G/TW-G, fundamentals, Profit/Exit state, portfolio state, or 2026 information.

Why causal reconstruction is required:
- JOB78/JOB81 symmetric `+/-1` and `+/-3` resonance tables are diagnostic and may pair an anchor signal with another signal that occurs in the future.
- Those symmetric windows CANNOT be promoted as a live stacking rule.
- JOB82 must reconstruct causal stack signals from the original frozen tier memberships.

bounded_tier_pair_grid:
Evaluate only the frozen tier pairs below; do not open-ended search other selectors:
- M50 Radar x Rapid Radar
- M50 Radar x Rapid Core
- M50 Radar x Rapid High-Precision
- M50 Core x Rapid Radar
- M50 Core x Rapid Core
- M50 Core x Rapid High-Precision

causal_stack_families:
A. SAME_DAY_CONFIRMATION
- same code, same signal date
- stack_signal_date = shared date
- stack_entry_date = next tradable open after stack_signal_date

B. M50_ANCHORED_RAPID_RECENT
- M50 signal is the anchor/decision date
- require same-code Rapid tier signal on the same date or within the previous 1 market session (`RAPID_RECENT_1`) or previous 3 market sessions (`RAPID_RECENT_3`)
- future Rapid signals after the M50 anchor are forbidden
- if multiple qualifying Rapid signals exist, choose the most recent qualifying Rapid signal deterministically
- stack_signal_date = M50 signal date
- stack_entry_date = next tradable open after M50 signal date

C. RAPID_ANCHORED_M50_RECENT
- symmetric causal diagnostic in the other direction
- Rapid signal is the anchor/decision date
- require same-code M50 tier signal on same date or in previous 1 / 3 market sessions
- future M50 signals after Rapid anchor are forbidden
- choose most recent qualifying M50 signal deterministically
- stack_signal_date = Rapid signal date
- stack_entry_date = next tradable open after Rapid signal date

D. PAIR_COMPLETION
- allow either signal to occur first provided same-code events occur within 1 or 3 market sessions
- the stack does NOT exist until both signals have occurred
- stack_signal_date = later of the two signal dates
- stack_entry_date = next tradable open after the later signal
- deduplicate deterministic duplicates by `code + tier_pair + stack_signal_date + window`; retain the pair with minimum session gap, then deterministic tier/source ordering if tied
- this family is causal because no action occurs before the second signal arrives

All stack families must preserve the exact contributing M50 and Rapid signal IDs/dates and session gap.

stacking_label_semantics:
Because the stack signal date may differ from either base signal date, re-evaluate outcomes from the new `stack_entry_date`; do NOT inherit old positive labels blindly.
For every stack candidate where the future path is fully evaluable <=2025, compute separately:
- `stack_m50_positive`: future high >= +50% from stack entry within next 20 code sessions
- `stack_rapid_positive`: future high >= +30% from stack entry within next 10 market sessions
These remain separate outcomes; do not create a synthetic merged label.

stack_admissibility:
- both contributing base signals must come from their frozen CA-admissible tier streams
- stack entry must be valid next-open execution
- required future evaluation path must be fully available inside <=2025 for each reported native outcome
- if one native outcome is not fully evaluable, preserve NA for that outcome rather than using 2026

matched_standalone_baselines:
Every stack lift must be compared against a baseline with the same anchor/date/evaluability semantics.
At minimum:
- SAME_DAY: compare to each contributing tier's events on those same supported years/evaluability rules, plus report absolute stack precision
- M50_ANCHORED: primary M50 +50/20 lift baseline = the full anchor M50 tier under the same stack evaluability window; Rapid +30/10 context also reported from the same anchor entry date where evaluable
- RAPID_ANCHORED: primary Rapid +30/10 lift baseline = the full anchor Rapid tier under the same evaluability window; M50 +50/20 context also reported from the same anchor entry date where evaluable
- PAIR_COMPLETION: split/report by which lane was the later/anchor-completion signal and compare with that later owner's matched tier baseline; do not hide orientation mixing

Required stack metrics for every fixed configuration:
- candidate count
- positive counts under both native outcomes
- precision under both native outcomes
- absolute/relative lift vs matched anchor baseline
- odds lift where defined
- M50 positive recall / Rapid positive recall relative to matched parent baselines
- unique codes
- supported years
- yearly precision/lift and positive-year count
- concentration by code/year and M50 industry where existing dated mapping is already available
- session-gap distribution
- average confirmation delay / later-signal delay
- overlap with other stack configurations

bounded_selection_rules:
- Preserve the COMPLETE predeclared configuration table before reading outcomes for model selection.
- 2017-2025 historical outcomes may be used to select among this bounded stack grid.
- No feature mining, no threshold tuning beyond the fixed 0/1/3 session windows and frozen tier identities.
- No mandatory Top-K/day cap.
- Avoid tiny-sample fake winners: any recommended stack candidate must disclose sample size, years, codes, and concentration.
- Prefer a stable family/plateau (e.g. same tier pair across exact/1/3 or causal orientations) over one isolated tiny cell.

PHASE 3 ??STACKING ECONOMIC CONTEXT

Without retuning exits, provide descriptive independent-trade context from stack entry dates:
- For M50-oriented stack candidates, apply the frozen `M50_TERMINAL_40BD` research comparator from stack entry where enough <=2025 observations exist.
- For Rapid-oriented stack candidates, apply the frozen `D46-MAX-T40-20BD` research comparator from stack entry using its existing semantics where reproducible.
- For pair-completion, report both M50-policy and Rapid-policy research views separately if both are reproducible; do not choose an allocation or blend returns.

Metrics:
- trade count
- mean/median return
- win rate
- profit factor
- Profit_Sum as NON_PORTFOLIO independent-trade diagnostic
- p05/p95
- downside-tail rates
- holding duration
- MFE/MAE/giveback where available
- yearly stability

Do not call this portfolio performance and do not change exit parameters.

PHASE 4 ??DECISION OUTPUT

Answer directly:
1. After full denominator materialization, how strong is Rapid Radar globally versus the matched native evaluable universe?
2. Does Rapid Core add material global alpha after accounting for compression, or mostly improve precision modestly?
3. Does Rapid High-Precision remain a genuine high-alpha pocket after global lift is measurable?
4. Which causal stack tier pair/window/orientation, if any, materially improves M50 alpha beyond M50 Core's ~1.5x parent lift with non-trivial coverage and multi-year support?
5. Does stacking also improve Rapid native alpha, or is the incremental information still asymmetric mainly in the M50 direction?
6. Is the strongest stack effect stable enough to justify creating a formal `STACKING_RESEARCH_ONLY` Job1 layer in a later explicit freeze/research-contract update?
7. After JOB82 evidence, should user direction be: freeze base Job1 unchanged, preserve base lanes + add stacking layer candidate, reopen M50 single-lane discovery, reopen Rapid single-lane discovery, or remain inconclusive?

terminal_recommendation_exactly_one_of:
- JOB82R_BASE_JOB1_FREEZE_SUPPORTED
- JOB82R_STACKING_ALPHA_LAYER_RECOMMENDED
- JOB82R_REOPEN_M50_ALPHA_DISCOVERY
- JOB82R_REOPEN_RAPID20_ALPHA_DISCOVERY
- JOB82R_ALPHA_RESEARCH_INCONCLUSIVE

Important: a terminal recommendation is evidence only. Do not automatically freeze/rewrite JOB80 or promote/release any model.

agent_policy:
- Use ONE existing/reused suitable Job1 research executor/context sequentially for denominator materialization then stacking research.
- Do not create, spawn, or dispatch any new agent/subagent/worker.
- If direct resume is unavailable, use compact baton/state handoff to an already-existing suitable context only.
- Operational reuse does not merge M50/Rapid base lineage identities.

boundaries:
- 2017-2025 development/research only; use actually-supported years where thresholds/data require.
- 2026 remains sealed: no prices, outcomes, trade returns, validation, tuning, or denominator fill from 2026.
- Base M50/Rapid selectors and exits are frozen inputs; no single-lane retuning.
- No new raw-feature cross-lane score.
- No G/TW-G, Crash, Recovery, allocation, sizing, capital competition, NAV, portfolio MDD/CAGR, or Job2+ work.
- No formal PIT/source certification changes or blocker relaxation; the denominator is research-proxy materialization only.
- No production/release promotion.
- No broad Run One/repo rescan; use current authority, JOB77-81 artifacts, and narrowly targeted exact pointers.
- No cleanup/archive action beyond normal Temporary Sweep.

implementation_and_artifacts:
Persist under `DATA/derived/job1_alpha_research/job82r_rapid_denominator_stacking_20260916/` at minimum:
- `rapid_global_denominator_manifest.csv`
- `rapid_global_native_evaluable_universe.csv.gz` or equivalent full positive+negative artifact
- `rapid_global_alpha_metrics.csv`
- `rapid_global_yearly_stability.csv`
- `stacking_configuration_grid_pre_outcome.csv`
- `stacking_candidate_ledger.csv.gz`
- `stacking_alpha_metrics.csv`
- `stacking_yearly_stability.csv`
- `stacking_overlap_concentration.csv`
- `stacking_trade_context.csv`
- reconciliation/source manifest

Primary result:
- `RESULTS/JOB82R_RAPID20_GLOBAL_DENOMINATOR_AND_CAUSAL_STACKING_ALPHA_RESEARCH_20260916.md`
- `CENTRAL/CURRENT_STATUS.md` concise replace-not-append terminal sync; freeze decision remains pending explicit user direction.

verification:
- focused tests for Rapid denominator identity, positive/negative materialization, D93 subset mapping, native label math, CA/evaluability match, causal no-future-confirmation semantics, pair-completion date, next-open stack entry, no-2026 barrier, stack dedupe, lift/odds math, and non-portfolio trade accounting
- Temporary Sweep before terminal completion

completion: JOB82R_RAPID20_GLOBAL_DENOMINATOR_AND_CAUSAL_STACKING_ALPHA_RESEARCH_COMPLETE | JOB82R_RAPID20_GLOBAL_DENOMINATOR_AND_CAUSAL_STACKING_ALPHA_RESEARCH_BLOCKED | JOB82R_RAPID20_GLOBAL_DENOMINATOR_AND_CAUSAL_STACKING_ALPHA_RESEARCH_FAILED
