status: COMPLETE
task_id: JOB79R-JOB1-TWO-LANE-PROFIT-HOLD-EXIT-AND-INDEPENDENT-TRADE-LEDGER-20260915
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 0c05dce41106fff497222e2db7d9e87d453e8b43
dispatch_parent_commit: db20649c40fc9d97f0f3f61b6c03b6998d16179c
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB79R

use_skills: SKILLS/backup/SKILL.md, SKILLS/cleanup-research-artifacts/SKILL.md, SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/profit_sum/SKILL.md, SKILLS/release/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/cleanup-research-artifacts/SKILL.md, SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/profit_sum/SKILL.md, SKILLS/release/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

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
- DATA/derived/job1_select_entry/job78r_tier_contract_20260915/two_lane_tier_contract.csv

research_intent:
Complete the next Job1 component after the frozen tiered Select/Entry contract: lane-specific Profit / Hold / Exit research and an independent trade ledger. Preserve Monster50 and Rapid20 as separate model lineages. Do not merge formulas, objectives, candidate streams, scores, or exit policies across lanes.

The governing architecture is broad-first Select/Entry followed by later narrowing. JOB78R tiers are frozen inputs for this job, not tuning variables. Profit/Hold/Exit may be evaluated separately by tier and may legitimately differ by tier if evidence supports it.

2017-2025 is the full development/fine-tuning period. Historical outcomes MAY be used to compare, tune, and select bounded Profit/Hold/Exit rules. Do not impose internal walk-forward/OOS. 2026 is the single sealed forward-validation period and must not be read.

frozen_select_entry_inputs:
Monster50:
- Radar: `B_PARENT_REFERENCE`
- Core: `B_SOFT_W0.5_S3.50`
- High-Precision: `NOT_ASSIGNED`

Rapid20:
- Radar: `D93_8_PARENT_UNCAPPED`
- Core: `REFINE_S_R0.450_V2.500_D36_ON`
- High-Precision: `W_V2.100_R0.750_D36_ON`

Do not retune, delete, cap, or replace these tiers. Do not use cross-lane resonance as an exit input in this job.

independent_trade_ledger_contract:
- One admitted date-code Select/Entry event is one independent hypothetical trade.
- Entry execution is next tradable open using the existing lane execution semantics.
- Each trade is evaluated independently; overlapping trades, same-code repeats, and simultaneous trades do not compete for capital.
- No portfolio cash balance, allocation, position sizing, daily capacity, netting, NAV, CAGR, portfolio MDD, or capital constraint.
- Preserve signal_date, entry_date, entry_price, lane, tier, selector_id, exit_date, exit_price, exit_reason, holding_sessions, realized_return, MFE, MAE, peak_return, giveback_from_peak, and policy_id where data supports them.
- If same-code repeated-loss/company-memory overlays are evaluated, report them as explicit downstream overlays; do not mutate the frozen Select/Entry tier membership.

common_trade_metrics:
For every reproducible lane x tier x policy combination report at minimum:
- trade count
- mean / median realized return
- win rate
- profit factor
- sum of independent trade returns (`Profit_Sum`) as a non-portfolio diagnostic
- p05 / p10 / p90 / p95 return where available
- worst trade and loss-tail counts at <= -10%, <= -20%, <= -30%
- mean / median holding sessions
- MFE and MAE distributions
- realized-return / MFE capture efficiency where defined
- peak-to-exit giveback distribution
- exit-reason distribution
- yearly trade count and return stability
- code concentration and repeated-same-code diagnostics
- comparison against a simple terminal-horizon baseline appropriate to the lane
Do not call independent-trade Profit_Sum a portfolio return.

phase_0_semantic_compatibility_audit:
Before performance comparison, map every existing Profit/Hold/Exit rule to its evidenced scope. Do not silently generalize a rule beyond its recovered owner.

Monster50 known priors from current authority:
- D42/D43 Hold/Profit: `D42-HOLD30-EXITWARN`; first +30% node, continuation toward +50%, terminal horizon 40bd, with recovered HOLD/EXIT warning signals.
- D44 early failure: `D44-FE-D10-MFE15-DD15`; D10 proof check, min MFE +15%, max drawdown -15%.
- D69 repeat-loss permission overlay and D72 weak-only company-memory exit overlay are historical downstream overlays with narrower scope.

For each M50 rule classify applicability to JOB78R Radar/Core as one of:
- DIRECTLY_COMPATIBLE
- COMPATIBLE_WITH_EXPLICIT_MAPPING
- HISTORICAL_REFERENCE_ONLY
- NOT_APPLICABLE
If archived Strong/Weak ownership cannot be semantically mapped to the current B-family tier, do not apply it universally. Preserve NA instead of inventing a mapping.

Rapid20 known priors from current authority:
- D46 Fast: `D46-FAST-T30-10BD`
- D46 Max: `D46-MAX-T40-20BD`
- D46 Balanced: `D46-BAL-HIT30-TRAIL12-15BD`
- D58/D62/D63/D64 are repair/historical evidence with the authority status already recorded; they must not silently replace D46 ownership.
Confirm exact implementation semantics from current code/authority before replay.

phase_1_existing_policy_replay:
A. MONSTER50
- Replay every semantically compatible existing D42/D43/D44 combination on M50 Radar and Core separately.
- Include a transparent no-active-exit terminal baseline using the existing family horizon only as comparison, not as a new promoted policy.
- Measure whether early-failure logic reduces left-tail losses and whether D42 continuation captures large winners without excessive giveback.
- Do not use the +50%/20-session Select label as a forced take-profit or forced holding cap.
- Preserve D42's recovered +30% continuation node / warning semantics exactly when replayed.

B. RAPID20
- Replay D46 Fast / Max / Balanced separately on Rapid Radar, Core, and High-Precision tiers.
- Do not assume one policy must win for all tiers.
- Quantify the known Max trade-off: higher reward versus deeper loss tails.
- Keep the native +30%/10-session Select label as evaluation context only; it is not automatically the live exit rule.

phase_2_bounded_refinement_only_if_needed:
Only if existing policies leave a clear, measurable gap, run one small interpretable refinement around the existing policy owner. No open-ended feature mining.

Monster50 allowed bounded dimensions:
- D44 proof-check timing only near the recovered D10 anchor if semantic scope is compatible
- min-MFE / max-drawdown thresholds near recovered D44 values
- D42 warning/hold thresholds only by small local perturbation of existing recovered terms
- terminal horizon only near the existing D42 40bd owner where justified
Do not create a new unrelated exit family.

Rapid20 allowed bounded dimensions:
- target / activation return around D46 Fast/Max/Balanced anchors
- max-hold near 10 / 15 / 20bd anchors
- Balanced trailing giveback near 12%
- Balanced failure check near D5, min-MFE near 10%, max-DD near -10%, check-close threshold near 0
Do not introduce M50 fields, G/TW-G, cross-lane resonance, fundamentals, or new unrelated features.

optimization_rules:
- 2017-2025 historical trade outcomes may be used for bounded tuning and selection.
- Preserve the complete tested configuration grid before reporting a preferred region.
- Optimize multi-objectively: realized return / Profit_Sum, profit factor, win rate, downside tail, MFE capture, giveback, holding duration, and stability.
- Do not optimize solely for mean return or Profit_Sum.
- Prefer stable local plateaus over isolated winners.
- No mandatory Top-K/day or capital-cap filter.
- Tier-specific Profit/Hold/Exit policies are allowed if materially supported; do not force a universal policy across Radar/Core/High-Precision.

phase_3_overlay_diagnostics:
Evaluate D69/D72 for Monster50 only if exact applicability to current B-family tiers can be established without changing Select/Entry membership. If evaluated:
- output base-policy result and overlay result separately
- show trades whose exit/permission behavior changed
- do not delete the underlying Radar/Core signal from the frozen tier ledger
If exact mapping is unavailable, mark the overlay historical/reference-only and move on.

For Rapid20, D58/D62/D63/D64 remain comparison/repair evidence unless exact current authority supports a bounded replay. Do not re-open historical result-dependent composite paths.

phase_4_lane_and_tier_decision:
Answer directly:
1. What Profit/Hold/Exit policy is best supported for M50 Radar and M50 Core? Are they the same or tier-specific?
2. Is D44 semantically compatible with the current B-family streams, and does it improve downside without materially destroying major winners?
3. What policy is best supported for Rapid20 Radar, Core, and High-Precision? Does High-Precision benefit from a different hold/exit regime?
4. Does D46 Max remain the Rapid20 leading policy after replay on the new JOB77/JOB78 tiers, or do Fast/Balanced/tier-specific policies dominate on a more complete risk-return view?
5. Which policy regions should remain alive for the final Job1 independent trade ledger?
6. Are Profit/Hold/Exit components sufficiently defined to proceed toward Job1 final trade-ledger assembly, without touching portfolio/Job2?

agent_policy:
- Use ONE existing/reused Job1 research executor sequentially across the two lanes, or resume the already-existing lane contexts without creating any new executor.
- Do not create, spawn, or dispatch any new agent/subagent/worker.
- Operational reuse must not merge Monster50 and Rapid20 semantics.
- If a direct resume is unavailable, use compact baton/state handoff into an already-existing suitable executor context only.

boundaries:
- 2017-2025 development/fine-tuning allowed.
- 2026 remains sealed: no 2026 strategy outcomes, trade returns, prices, tuning, or comparison.
- Freeze JOB78R Select/Entry tiers; no Select/Entry retuning.
- No cross-lane formula merge or resonance-based exit rule.
- No G/TW-G, Crash, Recovery, allocation, sizing, capital scheduling, execution competition, NAV, portfolio MDD, CAGR, or Job2+ work.
- No formal PIT/source certification changes or blocker relaxation.
- No broad Run One rescan; follow exact current authority and narrowly targeted pointers only.
- Research-only; no production promotion.

implementation_and_artifacts:
- Reuse existing JOB76/JOB77/JOB78 materialized candidate streams and existing Python runtime.
- Do not rebuild Select/Entry streams if exact saved streams already exist.
- Persist compatibility mapping, policy configuration grid, independent trade ledgers, metrics, tail tables, exit-reason tables, and yearly stability under `DATA/derived/job1_profit_exit/job79r_two_lane_profit_hold_exit_20260915/`.
- Keep Monster50 and Rapid20 artifacts separable by lane and tier.
- Preserve unavailable/unverified values as NA, never zero.
- Focused tests for next-open entry, exit execution ordering, horizon counting, no-lookahead within policy state, frozen Select/Entry membership, no-2026 barrier, and metric math.
- Temporary Sweep before terminal completion.

outputs:
- semantic compatibility matrix for existing Profit/Hold/Exit rules
- full policy/configuration result grid
- independent trade ledger per lane x tier x retained policy
- downside-tail / MFE-MAE / giveback / holding-duration tables
- Profit_Sum and performance comparison table clearly labeled non-portfolio
- concise retained-policy contract for M50 and Rapid20 by tier
- `RESULTS/JOB79R_JOB1_TWO_LANE_PROFIT_HOLD_EXIT_AND_INDEPENDENT_TRADE_LEDGER_20260915.md`
- `CENTRAL/CURRENT_STATUS.md` concise replace-not-append terminal sync

terminal_recommendation_exactly_one_of:
- JOB79R_PROFIT_HOLD_EXIT_RECOMMENDED
- JOB79R_KEEP_EXISTING_POLICY_REFERENCES
- JOB79R_PROFIT_HOLD_EXIT_INCONCLUSIVE
- JOB79R_PROFIT_HOLD_EXIT_BLOCKED

completion: JOB79R_JOB1_TWO_LANE_PROFIT_HOLD_EXIT_AND_INDEPENDENT_TRADE_LEDGER_COMPLETE | JOB79R_JOB1_TWO_LANE_PROFIT_HOLD_EXIT_AND_INDEPENDENT_TRADE_LEDGER_BLOCKED | JOB79R_JOB1_TWO_LANE_PROFIT_HOLD_EXIT_AND_INDEPENDENT_TRADE_LEDGER_FAILED
