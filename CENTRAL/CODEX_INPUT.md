status: COMPLETE
task_id: JOB76R-M50-B-D20-INSPIRED-SAME-LINEAGE-REFINEMENT-20260915
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 79d21869cede557f22b95da355b515d62f197173
dispatch_parent_commit: 4449cab1f0892a7ae5243caf794cc61ad3950ded
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB76R

use_skills: SKILLS/research/SKILL.md, SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/research/SKILL.md, SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md

authority:
- README.md
- AGENTS.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md
- MODEL/Monster50/MONSTER50_RESEARCH_LABEL_CONTRACT.md
- MODEL/Monster50/MONSTER50_CURRENT_DEFINITION.md
- RESULTS/JOB73R_R1_MONSTER50_CHALLENGER_RUNTIME_RECOVERY_AND_RESUME_20260915.md
- RESULTS/JOB74R_M50_SAME_LINEAGE_SYNTHESIS_AND_SELECTOR_BENCHMARK_20260915.md
- RESULTS/JOB75R_M50_LEGACY_LEDGER_RECOVERY_AND_ARCHIVED_REPLAY_20260915.md
- DATA/derived/monster50_job1/job74r_m50_synthesis_20260915/selector_comparison.csv
- DATA/derived/monster50_job1/job74r_m50_synthesis_20260915/hybrid_multiobjective_frontier.csv
- DATA/derived/monster50_job1/job74r_m50_synthesis_20260915/episode_selector_metrics.csv

research_intent:
Use the full 2017-2025 development period to refine the reproducible M50-B same-lineage research family. Historical outcomes MAY be used for research, threshold/weight tuning, family comparison, and fine-tuning inside 2017-2025. The project's single sealed forward validation remains 2026; do not read 2026 strategy outcomes/prices for model selection or validation.

This job is NOT another legacy-recovery attempt. JOB75R exhausted the exact ledger recovery chain. The D20 historical ledger remains unrecovered. The only recoverable D20 clue is a REFERENCE_ONLY concept: industry ranks 1-10 map approximately/exactly as described in the historical request to multipliers 1.10, 1.09, ..., 1.01 and remaining ranks to 1.00. Treat this ONLY as a D20-inspired research prior, never as recovered original model truth.

primary_question:
Can a bounded D20-inspired industry-rank multiplier applied to M50-B-style stock/confirmation strength produce a materially better precision-versus-Monster-episode-coverage frontier than JOB74R's current capped/uncapped B and percentile hybrids, without relying on a mandatory Top-K/day cap?

frozen_measurement_contract:
Monster50 outcome label remains unchanged:
- signal date d
- hypothetical entry = next tradable open
- positive = future high within next 20 trading sessions reaches >= +50% from entry
- existing CA fail-closed censor semantics remain unchanged
- 2017-2025 only

Required metrics for every tested configuration:
- eligible candidate count and candidate-day distribution
- CA-admissible count
- positive count
- hit rate / precision
- date-code recall
- unique positive codes
- Monster episode recall using the JOB74R deterministic episode definitions/sensitivities
- median/quantile lead time to first +50% hit
- yearly density/stability
- concentration by code/year/industry
- overlap/incremental positives versus M50-B capped, M50-B uncapped, and JOB74R frontier references

base_b_logic:
Preserve the current M50-B semantic ingredients as the starting family:
- industry_rs20
- stock_vs_ind20
- confirmations among ret60, ret20, vol5_20 relative to the existing B reference semantics
- no Profit/Exit/G/TW-G/Rapid20 inputs
Do not silently re-label a different family as M50-B. New variants must be explicitly named D20-inspired M50-B refinements.

D20_inspired_multiplier_definition:
Construct a decision-time daily industry rank from the available point-in-time industry strength feature, using industry_rs20 with deterministic descending rank and deterministic tie handling. One industry receives one rank per date. Define the reference multiplier candidate exactly as:
- rank 1 -> 1.10
- rank 2 -> 1.09
- ...
- rank 10 -> 1.01
- rank >10 -> 1.00
This mapping is a REFERENCE_ONLY D20-inspired research candidate, not the recovered historical D20 ledger.
Persist the exact rank/multiplier calculation and tie-break semantics before outcome-guided tuning.

bounded_family_scope:
Evaluate a small, interpretable family only. Do not launch open-ended feature mining or brute-force combinatorics.

Family A ??B_PARENT_REFERENCE:
- exact uncapped M50-B eligibility from JOB74R
- no new rank cap
- acts as parent benchmark

Family B ??B_PLUS_D20_SOFT_MULTIPLIER:
- start from B_PARENT_REFERENCE eligible rows
- construct a transparent B strength score only from B's own confirmation/stock-strength ingredients already available in JOB74R
- multiply that score by the D20-inspired industry multiplier
- tune only a bounded set of score thresholds / component weight choices
- preserve every tested configuration

Family C ??B_RELAXED_INDUSTRY_GATE_WITH_D20_MULTIPLIER:
- preserve stock_vs_ind and B confirmation semantics
- relax/remove the existing industry>=median hard gate as a candidate hypothesis
- industry contribution is instead represented by the D20-inspired multiplier/score
- this family exists specifically to test whether soft industry weighting can recover episode coverage without collapsing precision
- do not add unrelated features

Family D ??D20_TOP_INDUSTRY_CONFIRMATION_REFERENCE:
- diagnostic reference only: top-ranked industries under the D20-inspired rank map plus B confirmation/stock-strength evidence
- no claim that this is historical D20
- keep bounded and interpretable

optimization_rules:
- 2017-2025 outcome labels may be used to tune thresholds/weights within the bounded families above.
- Preserve the full tested grid/configuration table; do not report only the winner.
- Do not optimize solely for hit rate. Maintain a multi-objective frontier over at least precision, Monster episode recall, candidate volume, and concentration.
- Avoid tiny-sample fake winners: any promoted research candidate must have non-trivial sample size, multi-year support, distinct codes, and episode coverage. Report these explicitly.
- Prefer stable plateau regions over isolated single-number optima; include local sensitivity around any recommended region.
- No mandatory Top-K/day cap. Optional capacity views may be reported after the uncapped research result, but cannot define the selector.

comparison_targets:
At minimum include:
1. M50-B capped reference: ~10.857% hit rate / low episode recall from JOB74R.
2. M50-B uncapped: ~2.966% hit rate / ~34-38% episode recall from JOB74R.
3. JOB74R P50/P60/P70/P80/P90 percentile hybrids.
4. Every JOB76R D20-inspired bounded-family configuration.
5. Rapid20 remains an independent existing reference only if needed for context; do not modify or merge it.
6. Archived fine-tuned M50 remains unreplayable unless a previously unknown exact artifact appears incidentally from an already-read authority path; do not start another recovery campaign.

research_decision_output:
Answer these questions directly:
1. Does the D20-inspired rank multiplier add measurable value beyond JOB74R's simple industry percentile multiplier?
2. Can soft industry weighting improve precision at a given episode-recall level, or improve episode recall at a comparable precision level?
3. Is the original B industry>=median hard gate helping or unnecessarily discarding useful Monster episodes?
4. Which bounded family/configuration region dominates or meaningfully extends the current JOB74R frontier?
5. Should M50-B remain unchanged, adopt a D20-inspired refinement as the leading research candidate, or keep multiple same-lineage candidates alive?

agent_policy:
- SINGLE existing/reused Monster50 research executor only.
- Do not create, spawn, or dispatch any new agent/subagent/worker.
- If resume is unavailable, use compact baton/state handoff into an already-existing executor context only; new-agent creation is not authorized.

boundaries:
- 2017-2025 research/fine-tuning allowed.
- 2026 remains sealed.
- No new legacy-ledger recovery campaign.
- No Rapid20 modification or formula merge.
- No archived fine-tuned M50 reverse engineering from downstream outcomes.
- No Profit/Exit/Hold/G/TW-G/Crash/Recovery/allocation/sizing/NAV/Job2+ work.
- No formal PIT/source certification changes.
- Research-only output; no production promotion.
- No broad repo/Run One rescan.

implementation_and_artifacts:
- Reuse existing JOB73R/JOB74R runtime and research modules where possible.
- Persist configuration grid, candidate metrics, frontier, episode metrics, and recommended-region sensitivity under `DATA/derived/monster50_job1/job76r_d20_inspired_refinement_20260915/`.
- Every configuration must be reproducible from saved parameters.
- Temporary Sweep before terminal completion.
- Focused tests for deterministic industry ranking/multiplier mapping, no-2026 barrier, unchanged label semantics, and metric/frontier math.

outputs:
- machine-readable full configuration/results grid
- updated multi-objective frontier versus JOB74R references
- episode-level comparison table
- concise sensitivity table around any recommended region
- `RESULTS/JOB76R_M50_B_D20_INSPIRED_SAME_LINEAGE_REFINEMENT_20260915.md`
- `CENTRAL/CURRENT_STATUS.md` concise replace-not-append terminal sync

terminal_recommendation_exactly_one_of:
- JOB76R_D20_INSPIRED_REFINEMENT_RECOMMENDED
- JOB76R_KEEP_M50_B_REFERENCE
- JOB76R_SAME_LINEAGE_RESEARCH_INCONCLUSIVE

completion: JOB76R_M50_B_D20_INSPIRED_SAME_LINEAGE_REFINEMENT_COMPLETE | JOB76R_M50_B_D20_INSPIRED_SAME_LINEAGE_REFINEMENT_BLOCKED | JOB76R_M50_B_D20_INSPIRED_SAME_LINEAGE_REFINEMENT_FAILED
