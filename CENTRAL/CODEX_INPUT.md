status: COMPLETE
task_id: JOB74R-M50-SAME-LINEAGE-SYNTHESIS-AND-SELECTOR-BENCHMARK-20260915
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 006fe0d533f1b51fc397da3b6a6beb867a631f53
dispatch_parent_commit: 59bd6ca7836ed2e148c76b5b32798a649c6611c9
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB74R

use_skills: SKILLS/research/SKILL.md, SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/research/SKILL.md, SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md

authority:
- README.md
- AGENTS.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md
- MODEL/RUN1_FINAL_SELF_CONTAINED_SPEC.yaml
- MODEL/Monster50/MONSTER50_CURRENT_DEFINITION.md
- MODEL/Monster50/MONSTER50_CURRENT_INCUMBENT_SPEC.md
- MODEL/Monster50/MONSTER50_D31_D36_RESEARCH_PROTOCOL.md
- MODEL/Monster50/MONSTER50_RESEARCH_LABEL_CONTRACT.md
- MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md
- DATA/derived/monster50_job1/m50_vs_a_b_c_comparison_20260915.csv
- DATA/derived/monster50_job1/job73r_m50_b_20260914/protocol_manifest.json
- DATA/derived/monster50_job1/job73r_m50_b_20260914/diagnostics.json
- RESULTS/JOB73R_R1_MONSTER50_CHALLENGER_RUNTIME_RECOVERY_AND_RESUME_20260915.md

research_intent:
Use the full 2017-2025 development period to discover, fit, compare, and refine stock-selection rules. Historical outcome labels MAY be used for research, feature/rule discovery, pool selection, threshold tuning, multiplier design, and fine-tuning inside 2017-2025. Do not impose a new internal walk-forward/OOS requirement as a gate. The project's single sealed forward validation remains 2026, and no 2026 strategy outcome may be read in this job.

The central question is NOT to force every selector into one model. Only same-logic lineages may be synthesized. Specifically:
1. Research whether the original/legacy Monster50 industry-multiplier idea and M50-B confirmation logic are expressions of the same underlying industry x stock-strength concept, and whether a bounded synthesis can improve both precision and Monster-event coverage.
2. Keep the archived/fine-tuned Monster50 D23/D30/D31/D36 lineage independent. Reproduce/benchmark it as its own selector where exact evidence permits. Outcome-based tuning in 2017-2025 is allowed; do not disqualify it merely because D23/D30/D36 used future research labels during development.
3. Keep Rapid20 independent. Benchmark its stock-selection behavior and cross-label overlap only; do not merge Rapid20 into Monster50 unless a future separately authorized decision says so.
4. Do not assume or require any daily Top-K candidate cap. Primary research must first measure the uncapped eligible candidate pool. Capacity/ranking/Top-K views may be reported only as optional diagnostics, not as the model definition or a required optimization target.

phase_0_targeted_lineage_recovery:
- Incremental/targeted read only; no broad Run One rescan.
- Recover the exact or best-supported structural meaning of the original Monster50 D20/legacy industry-multiplier lineage from canonical handoff plus narrowly targeted historical evidence for identifiers such as D20, Type1, industry multiplier, candidate_fundamental_raw_score, and legacy_fundamental_signal.
- Distinguish exact recovered parameters from conceptual lineage. If exact legacy multiplier values or fundamental inputs are incomplete, do not invent them and do not block the whole job; preserve the missing pieces explicitly and continue with same-concept research using only supported 2017-2025 fields.
- Recover/confirm the archived fine-tuned M50 selector evidence only from exact D23/D30/D31/D36 pointers or preserved artifacts. Do not infer missing pool membership or thresholds from downstream performance.
- Confirm canonical Rapid20 identity. If no distinct canonical `Rapid24` model exists, treat the user's reference as Rapid20 and do not manufacture a Rapid24 lineage.

phase_1_measurement_contract:
Use Monster50's existing research label semantics unchanged for Monster50-family evaluation:
- signal date d
- entry = next tradable open
- positive = future high within the next 20 trading sessions reaches at least +50% from entry
- CA handling remains the existing research-only fail-closed censor convention

Report at minimum, for every Monster50-family selector/variant:
- uncapped eligible candidate count and candidate-day distribution
- CA-admissible candidate count
- positive candidate count
- candidate precision / hit rate = positive admissible candidates / admissible candidates
- existing date-code recall = positive candidates / all positive date-code labels
- unique positive codes covered
- candidate concentration by code/year/industry
- lead-time distribution to first +50% hit when hit occurs
- overlap and incremental positives versus M50-B and versus archived fine-tuned M50 when replayable

Because raw positive date-code labels massively duplicate the same rally, add non-canonical event/episode diagnostics to avoid misleading recall:
- preserve the existing date-code label metric unchanged
- additionally cluster same-code positive label runs into deterministic Monster episodes using at least one clearly documented contiguous-run rule, plus a reasonable merge-gap sensitivity view
- report episode count, episodes hit, episode recall, and median/quantile lead time
- label these episode metrics as diagnostics, not as a new canonical Monster50 definition

phase_2_same_lineage_synthesis:
- M50-B is the current strongest same-lineage research signal from JOB73R-R1 and must remain an explicit benchmark.
- The synthesis scope is limited to the original/legacy Monster50 industry-multiplier concept plus M50-B's industry/stock-strength and momentum/volume confirmation concept.
- Do NOT force archived fine-tuned M50 or Rapid20 into the synthesized formula.
- Start from the uncapped M50-B eligibility logic before any optional rank/cap layer. Do not preserve the prior <=5/day cap as a primary research constraint; that cap was a JOB73R frozen experiment, not a user requirement for this round.
- Explore a bounded, interpretable family rather than an unbounded brute-force search. Permitted structural families include:
  a) industry-strength multiplier applied to a stock/confirmation score;
  b) multiplier used as a soft rank/weight rather than a hard gate;
  c) B-style confirmation used to modulate an original-multiplier-style candidate score;
  d) if supported legacy fundamental signal is actually available at decision time in the preserved 2017-2025 research data, a clearly separated fundamental-score x industry-multiplier x confirmation family.
- The research may use 2017-2025 outcomes to tune thresholds/weights and identify promising regions. Preserve every tested family/configuration and do not report only the best winner.
- Avoid fake precision from tiny samples: every reported high-hit variant must include sample size, year distribution, distinct codes, distinct Monster episodes, and concentration diagnostics.
- Optimize on a transparent multi-objective frontier: precision/hit-rate, episode recall/coverage, candidate volume, and concentration. Do not collapse the research to one scalar objective unless the formula is explicitly shown as a diagnostic only.
- Prefer interpretable plateau regions over a single brittle numeric optimum; report sensitivity around any recommended configuration.

phase_3_independent_selector_benchmarks:
A. Archived/fine-tuned Monster50:
- Treat D23/D30/D31/D36 as a legitimate 2017-2025 development/fine-tuned selector, not as invalid merely because outcomes were used in research.
- Replay exact archived selector behavior if preserved inputs/pools/thresholds are sufficient; otherwise provide the best exact stored performance evidence and the precise unrecoverable gap.
- Do not silently substitute the outcome-safe Run Two quantile rebuild for the archived fine-tuned selector when discussing its historical hit rate.
- Report its 2017-2025 research precision, coverage/episode recall where reproducible, candidate density, and concentration under the same Monster50 label contract.

B. Rapid20:
- Keep native Rapid20 logic and objective independent.
- Report its native 10-trading-session +30% research metrics from the current/preserved selector evidence where reproducible.
- Additionally, as cross-diagnostic only, score the Rapid20 candidate stream against the Monster50 +50%/20-session research label and report date-code/episode overlap with the Monster50-family selectors.
- Do not combine formulas, thresholds, Profit/Exit logic, or model identities with Monster50 in this job.

comparison_and_decision_output:
Produce one concise comparison that answers:
1. How much of M50-B's 10.857% hit rate survives when the prior 5/day cap is removed and all eligible B candidates are evaluated?
2. Can a same-lineage multiplier x B synthesis improve precision without collapsing Monster-episode coverage, or improve episode coverage without destroying precision?
3. Does the archived/fine-tuned M50 still show meaningful 2017-2025 Alpha when measured under the exact same +50%/20-session label semantics, and how much of that result can be exactly reproduced?
4. Are M50-B/hybrid and fine-tuned M50 capturing the same Monster episodes or materially different ones?
5. Does Rapid20 select meaningfully overlapping stocks/events, or is it a genuinely distinct short-horizon Alpha source?
6. Which selector(s) should remain alive as separate candidates for the next research stage? Do not merge unlike lineages merely to reduce model count.

agent_and_execution_policy:
- SINGLE existing/reused executor only for this whole job because the scopes share the same labels, candidate universe, and comparison state.
- Do not create, spawn, or dispatch any new agent/subagent/worker.
- Do not split original multiplier, M50-B, fine-tuned M50, or Rapid20 into separate agents.
- Execute the phases sequentially in the same reused lineage/context. If context transfer is unavoidable, use compact baton/state handoff into an already-existing executor context; no new-agent creation is authorized.

boundaries:
- 2017-2025 outcomes are allowed for development research and fine-tuning in this job.
- 2026 remains sealed. No 2026 prices/outcomes/strategy results may be used for model selection, tuning, comparison, or validation.
- Do not promote any result to production or formal PIT-certified status.
- Formal Monster50 and Rapid20 source/PIT blockers remain separate and unchanged.
- No Job2 portfolio allocation/sizing, G/TW-G, Crash, Recovery, execution, NAV, or portfolio optimization.
- No Profit/Exit/Hold optimization except reading existing Rapid20 native outcome evidence needed to identify selector lineage; this job is Select/Entry research.
- No assumption that all selectors must be combined.
- No mandatory Top-K/day cap.
- Do not rename M50 baseline to V1 in user-facing outputs.
- Do not reopen 2026.

implementation_and_artifact_rules:
- Reuse the recovered JOB73R-R1 Python runtime if intact; do not create another Python installation when the existing ignored runtime works.
- Research-only code may be added under the existing Monster50/Rapid20 research modules where needed; avoid unrelated refactors.
- Important intermediate research tables/configuration grids/frontiers must be persisted under DATA/derived/monster50_job1/job74r_* or an equivalently clear scoped directory, not left only in terminal/chat.
- Every tuned configuration row must record enough fields to reproduce it.
- Preserve CA-censored/fail-closed semantics and identify any unavailable labels as NA/excluded, never zero.
- Run focused tests for label semantics, uncapped candidate generation, no-2026 barrier, deterministic episode construction, and comparison math.
- Temporary Sweep before terminal completion; no uncontrolled scratch residue.

outputs:
- One machine-readable same-lineage configuration/frontier table including M50-B uncapped and all bounded hybrid variants.
- One machine-readable selector comparison table covering at least M50-B capped reference, M50-B uncapped, recommended same-lineage hybrid candidate(s), archived/fine-tuned M50 where reproducible, and Rapid20 as independent reference/cross-diagnostic.
- One episode-level diagnostic table with explicit clustering rule/sensitivity metadata.
- Targeted lineage-recovery note identifying what exact original multiplier/fine-tuned evidence was recovered versus unavailable.
- RESULTS/JOB74R_M50_SAME_LINEAGE_SYNTHESIS_AND_SELECTOR_BENCHMARK_20260915.md as the primary terminal result.
- CENTRAL/CURRENT_STATUS.md concise replace-not-append terminal sync.

acceptance:
- 2017-2025 is treated as the allowed development/fine-tuning set; no invented internal OOS gate blocks research.
- 2026 remains untouched.
- No new agents are created.
- M50-B uncapped is evaluated before imposing any optional capacity view.
- Same-lineage hybrid research is limited to original multiplier concept x M50-B; unlike lineages are not forcibly merged.
- Archived/fine-tuned M50 is evaluated as an independent legitimate research selector, with exact reproducibility limits disclosed.
- Rapid20 remains independent and is only cross-diagnosed against Monster50 labels/episodes.
- Results distinguish candidate precision from date-code recall and episode recall.
- High hit rate claims include sample size/concentration/episode coverage and are not allowed to hide trivial tiny-sample solutions.
- All artifacts are reproducible and research-only; formal PIT/source status is unchanged.
- Terminal recommendation is exactly one of:
  JOB74R_M50_LINEAGE_RESEARCH_COMPLETE
  JOB74R_M50_LINEAGE_RESEARCH_INCONCLUSIVE
  JOB74R_M50_LINEAGE_RESEARCH_BLOCKED

completion: JOB74R_M50_LINEAGE_SYNTHESIS_AND_SELECTOR_BENCHMARK_COMPLETE | JOB74R_M50_LINEAGE_SYNTHESIS_AND_SELECTOR_BENCHMARK_BLOCKED | JOB74R_M50_LINEAGE_SYNTHESIS_AND_SELECTOR_BENCHMARK_FAILED
