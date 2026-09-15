status: COMPLETE
task_id: JOB77R-RAPID20-INDEPENDENT-SELECT-ENTRY-RESEARCH-20260915
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 5d957d9e0115365344149dc5931d7867f08d164d
dispatch_parent_commit: 148e9581405947af547d8b1c60ce43db78ea2fdc
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB77R

use_skills: SKILLS/research/SKILL.md, SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/research/SKILL.md, SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md

authority:
- README.md
- AGENTS.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md
- MODEL/RUN1_FINAL_SELF_CONTAINED_SPEC.yaml
- MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md
- MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml
- RESULTS/JOB76R_M50_B_D20_INSPIRED_SAME_LINEAGE_REFINEMENT_20260915.md

research_intent:
Rapid20 remains an independent Job1 Select/Entry lineage. Do not merge it with Monster50. Monster50's current leading research candidate `B_SOFT_W0.5_S3.50` is frozen out of scope for this job and must not be modified.

Use the full 2017-2025 development period to discover, fit, compare, and refine Rapid20 Select/Entry rules. Historical outcome labels MAY be used for research, clause discovery, threshold tuning, pool selection, and fine-tuning within 2017-2025. Do not impose an internal walk-forward/OOS gate. The project's single sealed forward validation remains 2026; no 2026 strategy outcome or price may be read.

native_objective:
Rapid20's native evaluation label is the historical short-horizon event:
- signal date d
- hypothetical entry = next tradable open
- positive = future high within the next 10 trading sessions reaches at least +30% from entry
- this +30%/10-session outcome is research/evaluation only, not a live forced exit or Profit rule
- preserve existing CA quarantine/fail-closed semantics
- 2017-2025 only

fixed_upstream_boundary:
- Preserve the existing D93-8 scanner / prior-year-threshold lineage as the upstream Rapid20 candidate generator reference.
- Do not reopen generator-family selection unless an exact execution blocker prevents evaluation.
- D93-8 feature family remains: `ret60`, `ret10`, `vol20`, `vol5_20`, `rs20` with prior-year threshold semantics and training_end < signal_date.
- Do not add Monster50 industry features, M50-B fields, G/TW-G, Profit/Exit, portfolio, NAV, or downstream performance fields to Rapid20 Select/Entry.

phase_1_exact_reference_benchmarks:
Benchmark Rapid20 Select/Entry as its own lineage under the native +30%/10-session label.

A. ARCHIVED_D32_D36_FINE_TUNED_REFERENCE
- Treat archived D32/D36 as a legitimate 2017-2025 development/fine-tuned research selector. Do not reject it merely because D32/D36 used future outcome labels during discovery.
- Known archived D32 clauses from current authority include:
  - `ret60 >= 0.542767555 AND vol5_20 >= 3.03436986`
  - `vol5_20 <= 2.42846134 AND rs20 >= 0.59395282`
- Recover/use only exact preserved D32/D36 evidence already reachable from the current authority or narrowly targeted exact pointers. Do not broad-rescan Run One.
- If exact archived candidate stream or D36 exclusions are not fully reproducible, report the strongest exact stored performance evidence and the precise missing artifact. Do not reverse-engineer missing rules from outcomes.

B. CURRENT_OUTCOME_SAFE_REBUILD_REFERENCE
- Evaluate the existing `R20-R2-D32STYLE-V1` / current prior-only reconstruction exactly as implemented.
- Do not silently substitute it for archived D32/D36 when discussing historical fine-tuned performance.

C. D93_8_PARENT_REFERENCE
- Where reproducible, measure the uncapped upstream D93-8 candidate stream before Select/Entry filtering, so Select/Entry precision-versus-coverage effects are visible.
- No mandatory daily Top-K cap may define the model.

measurement_contract:
For every reproducible Rapid20 selector/reference report at minimum:
- eligible candidate count and candidate-day distribution
- CA-admissible candidate count
- positive count
- hit rate / precision = positives / CA-admissible candidates
- date-code recall = selected positive date-code labels / all CA-admissible +30%/10-session positive labels
- unique positive codes
- yearly density/stability
- candidate and positive concentration by code/year where useful
- lead-time distribution to first +30% hit
- overlap and incremental positives among D93-8 parent, archived D32/D36 where reproducible, and outcome-safe rebuild

rapid_episode_diagnostic:
Raw positive date-code labels may duplicate the same short rally. Add a deterministic Rapid episode diagnostic without changing the canonical +30%/10-session label:
- cluster same-code positive signal dates into contiguous positive runs on the market-session calendar
- report merge-gap sensitivity for at least 0 / 1 / 3 sessions
- report global Rapid episode count, episodes hit, episode recall, duplicate-hit multiplier, and lead time
- clearly label episode metrics as diagnostics, not as a new Rapid20 definition

phase_2_bounded_internal_refinement:
Only if Phase 1 shows a material precision/coverage gap worth improving, run one bounded Rapid20-only refinement round.

Allowed feature set only:
- ret60
- ret10
- ret20 if already present in the canonical Rapid20 implementation path
- vol20
- vol5_20
- rs20
- existing prior-year threshold/reference transforms derived from these fields

Allowed research structures:
- Strong/Weak technical clauses in the existing D32-style family
- soft score/rank combinations using the same Rapid20 technical fields
- bounded threshold/weight grids around interpretable regions
- optional removal/relaxation of an existing hard clause only as an explicit named Rapid20 variant

Forbidden:
- Monster50 industry_rs20 / stock_vs_ind20 / D20 multiplier
- fundamental or revenue fields not already owned by Rapid20 Select/Entry
- Profit/Exit/Hold signals
- D46 outcome as an Entry feature
- G/TW-G, Crash, Recovery, allocation, sizing, execution, NAV
- 2026 data
- unbounded brute-force feature mining

optimization_rules:
- 2017-2025 native outcomes may be used to tune bounded Rapid20 Select/Entry configurations.
- Preserve the full tested grid/configuration table; do not report only the winner.
- Maintain a multi-objective frontier over at least precision, Rapid-episode recall, candidate volume, and concentration.
- Avoid tiny-sample winners: any leading research candidate must show non-trivial sample size, multi-year support, distinct codes, and episode coverage.
- Prefer stable plateau regions over isolated optima; include local sensitivity around a recommended configuration.
- No mandatory Top-K/day cap. Optional capacity views are diagnostics only after uncapped evaluation.

phase_3_independent_lineage_decision:
Answer directly:
1. What is the best reproducible evidence for archived fine-tuned D32/D36 under the native +30%/10-session label?
2. How does the current outcome-safe rebuild compare on precision, date-code recall, and Rapid-episode recall?
3. Does a bounded Rapid20-only refinement materially improve the precision-versus-episode-coverage frontier?
4. Which Rapid20 Select/Entry candidate(s) should remain alive for Job1?
5. Is Rapid20 still meaningfully distinct from Monster50? Use only existing JOB74/JOB76 cross-label context descriptively; do not merge formulas or rerun M50 optimization.

important_two_lane_state:
At terminal completion, preserve both independent Job1 selection lanes explicitly:
- Monster50 lane: current leading research candidate remains `B_SOFT_W0.5_S3.50` from JOB76R unless a future Monster50-specific job changes it.
- Rapid20 lane: select/retain the best Rapid20 research candidate(s) from this job.
Do not collapse these into one selector and do not declare one lane obsolete merely because the other has a higher metric under a different native objective.

agent_policy:
- Reuse/resume ONE existing Rapid20 research executor/context only.
- Do not create, spawn, or dispatch any new agent/subagent/worker.
- Do not reuse the Monster50 research executor as justification to merge lineages; executor reuse is operational only, model semantics remain separate.
- If direct Rapid20 resume is unavailable, use compact baton/state handoff into an already-existing suitable executor context. New-agent creation is not authorized.

boundaries:
- 2017-2025 research/fine-tuning allowed.
- 2026 remains sealed.
- No Monster50 formula change or M50 refinement.
- No Rapid20 Profit/Exit/Hold optimization; D46 may be read only as existing contextual evidence, never tuned here.
- No formal PIT/source certification campaign or blocker relaxation.
- No Job2+, G/TW-G, Crash, Recovery, portfolio/allocation/sizing/NAV work.
- No broad Run One rescan.
- Research-only; no production promotion.

implementation_and_artifacts:
- Reuse existing Rapid20 code/runtime and recovered JOB73R Python runtime where compatible; do not create another runtime if the existing one works.
- Persist all important intermediate configuration grids, candidate streams, selector metrics, overlap tables, episode diagnostics, and sensitivity tables under `DATA/derived/rapid20_job1/job77r_select_entry_20260915/` or an equivalently clear scoped directory.
- Every tuned configuration must be reproducible from saved parameters.
- Preserve unavailable/unverified values as NA, never zero.
- Focused tests for native +30%/10-session label semantics, no-2026 barrier, deterministic episode construction, uncapped evaluation, and comparison math.
- Temporary Sweep before terminal completion.

outputs:
- machine-readable Rapid20 selector comparison table
- full bounded refinement configuration/results grid if Phase 2 runs
- Rapid episode diagnostic/sensitivity table
- overlap/incremental-positive table for reproducible Rapid20 references
- concise two-lane Job1 status preserving M50 and Rapid20 separately
- `RESULTS/JOB77R_RAPID20_INDEPENDENT_SELECT_ENTRY_RESEARCH_20260915.md`
- `CENTRAL/CURRENT_STATUS.md` concise replace-not-append terminal sync

terminal_recommendation_exactly_one_of:
- JOB77R_RAPID20_SELECT_ENTRY_RECOMMENDED
- JOB77R_KEEP_RAPID20_REFERENCE
- JOB77R_RAPID20_SELECT_ENTRY_INCONCLUSIVE
- JOB77R_RAPID20_SELECT_ENTRY_BLOCKED

completion: JOB77R_RAPID20_INDEPENDENT_SELECT_ENTRY_RESEARCH_COMPLETE | JOB77R_RAPID20_INDEPENDENT_SELECT_ENTRY_RESEARCH_BLOCKED | JOB77R_RAPID20_INDEPENDENT_SELECT_ENTRY_RESEARCH_FAILED
