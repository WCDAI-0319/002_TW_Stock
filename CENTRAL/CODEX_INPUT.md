status: BLOCKED
task_id: JOB2-ROADMAP-CONTINUATION-P5P7-POOL-REDESIGN-THROUGH-G-20260919
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 3b8b26e0c02489ece0db48d6c9b44ff5ebd7308f
dispatch_parent_commit: 48d92210f37c8ab259d706370bf339ea4cf21647
mainline_job: JOB2
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: P5P7REDESIGN
use_skills: SKILLS/research/SKILL.md,SKILLS/data/SKILL.md,SKILLS/optimize/SKILL.md,SKILLS/validation/SKILL.md,SKILLS/profit_sum/SKILL.md,SKILLS/performance/SKILL.md,SKILLS/backup/SKILL.md,SKILLS/rule_audit/SKILL.md,SKILLS/workspace-hygiene/SKILL.md
additional_skills: global:diagnosing-bugs,global:tdd,global:implement,global:code-review

objective:
Resume the active Roadmap Job2 under the Job-scoped controller. Replace the exhausted source-locked P5/P7 sensor implementation with a user-approved pool-level redesign, formalize G if the redesigned P5/P7 pools pass source/PIT/readiness gates, then continue autonomously through Job2 Blocks B-G and the Job2 conclusion package under the same outer RUNNING transaction unless a genuine user gate or all-paths-exhausted blocker is reached.

user_approved_delta:
The user explicitly authorizes a bounded redesign of P5 and P7 because the original sensor/source implementation is blocking Job2 while the pool-level economic objectives remain valid.

P5 frozen pool objective:
- Corporate fundamental / earnings deterioration breadth across Taiwan listed/OTC companies.
- The pool should detect broad weakening in company revenue/profitability/cash-return/demand fundamentals, not merely one company's deterioration or a downstream strategy outcome.

P7 frozen pool objective:
- Market valuation / leverage / concentration / speculative-excess fragility.
- The pool should detect market-level overheating and fragility arising from expensive valuation, leverage, crowding/concentration, and speculative participation.

This authorization supersedes prior wording that prohibited any P5/P7 sensor-economic-meaning change ONLY to the extent needed to replace/rebuild P5/P7 sensor composition inside these fixed pool objectives. It does NOT authorize reopening P1-P4/P6, global G aggregation/state logic, pool budgets, G caps, Crash/Recovery definitions, Job1 frozen alpha, or Job4-owned G-conditioned alpha interaction.

redesign_boundaries:
1. Preserve:
   - P5 pool budget = 12.
   - P7 pool budget = 8.
   - global P1-P7 pool budgets otherwise unchanged.
   - PoolRisk aggregation, normalization framework, coverage-factor concept, StressBreadth logic, G state taxonomy, G caps and Recovery Wave 2 cap unless an existing current authority already says otherwise.
   - Candidate-B pool-level formal release philosophy: P5/P7 remain complete-year breadth requirements. Re-express coverage against the redesigned pool composition/budgets; do not weaken the breadth requirement merely to pass.
2. P5/P7 sensor composition, exact formulas, source implementation, and intra-pool weights may be redesigned when justified by economic coverage, source/PIT quality, nonredundancy and reproducibility.
3. Do NOT select sensors, formulas, weights, thresholds, or transforms using strategy return, trade PnL, NAV, alpha outcomes, downstream Job2 performance, calendar-year winner identity, or 2026 strategy outcomes.
4. 2026 official source/publication observations may be used only for source-chain/forward-reproducibility/available-at validation, never for strategy outcome or model-performance selection.
5. Prefer simple, interpretable, economically distinct sensors with stable official/free source chains and deterministic 2017-2025 reconstruction.
6. Avoid duplicate measurement of the same construct within a pool and avoid material duplication of P1-P4/P6.
7. Preserve higher-is-riskier normalization before pool aggregation.
8. If an existing original sensor remains strong and source/PIT-complete, it may remain. The redesign is not required to replace everything.
9. Near proxies become valid only if adopted transparently as NEW redesigned sensor definitions inside the fixed pool objective; they must not masquerade as the old slot identity.
10. Historical sidecar/semantic-break records remain history; do not silently overwrite them as though they were exact-original recovery.

PHASE 0 ??AUTHORITY SYNC:
Before research:
- Update CENTRAL/ACTIVE_JOB_CONTRACT.json to record this explicit P5/P7 pool-redesign authorization and remove the conflicting blanket frozen-boundary wording for P5/P7 only.
- Update MODEL/TW_G current authority minimally so pool-level objective is frozen while P5/P7 sensor implementation is redesignable under this task.
- Preserve provenance: old original-sensor definitions remain historical/recovery evidence, not deleted.
- Update CURRENT_STATUS only at durable checkpoints/outer terminal.
This sync is not a user gate.

PHASE 1 ??P5/P7 REDESIGN RESEARCH, NO PERFORMANCE SELECTION:
Use incremental reads and current official/source authorities. Do not broad-rescan Run One.

A. P5 candidate sensor families to evaluate may include, but are not limited to:
- monthly revenue growth breadth / deterioration breadth;
- operating-profit or operating-margin breadth;
- EPS/profitability breadth when first-release PIT reconstruction is defensible;
- cash-flow / FCF / capex-return deterioration breadth;
- export / electronic export / demand/order momentum when official release timing is reproducible;
- semiconductor/ICT demand breadth only if distinct from P6 macro export activity and source/PIT semantics are clear.

B. P7 candidate sensor families may include, but are not limited to:
- broad Taiwan market valuation level/percentile (P/E, P/B, earnings yield) under a defensible cross-market universe;
- equity-risk-premium style valuation spread where Taiwan 10Y and market earnings yield are aligned;
- margin leverage level/growth normalized by defensible same-scope market value;
- TSMC/top-N concentration and broader market-cap concentration;
- sector concentration/HHI with dated industry/lifecycle mapping;
- turnover/speculative participation normalized by market value;
- IPO/new-listing speculative activity;
- unprofitable/high-valuation speculative participation if PIT profitability and universe are reconstructible;
- foreign ownership/crowding concentration where publication/vintage chain is defensible.

For each proposed sensor record:
- economic construct and why it belongs to P5 or P7;
- formula/risk direction/cadence;
- exact universe/population;
- official/free source identity and source tier;
- historical 2017-2025 coverage;
- observation/release/available-at timing;
- revision/vintage behavior;
- forward reproducibility;
- deterministic reconstruction path;
- redundancy versus other sensors/pools;
- chosen weight and rationale;
- whether it replaces an old slot, retains an old sensor, or is a new redesigned sensor.
No downstream performance evidence is allowed in this selection.

C. Sensor-set selection:
- Build a small number of coherent P5 and P7 pool-design Candidates based on economic completeness, PIT/source strength, coverage, redundancy, interpretability, and forward maintainability.
- Use project research/data/validation procedures; do not use optimize against strategy PnL for choosing the sensor set.
- Select the strongest defensible pool design autonomously when evidence clearly dominates. If there is a genuinely irreducible MATERIAL conceptual trade-off between pool designs that existing objectives cannot resolve, PENDING may be used; ordinary differences are not a user gate.
- Prefer a robust pool with enough independent weight coverage to satisfy the formal breadth test over a fragile many-sensor design.

PHASE 2 ??MATERIALIZE / VALIDATE REDESIGNED P5/P7:
- Materialize official/raw/derived evidence with provenance/hashes.
- Implement deterministic 2017-2025 daily or release-held-forward series using only data actually available at each decision time.
- Validate forward source/reproduction chain under the project trust doctrine.
- Update DATA dependency/trust authority only where justified.
- Validate pool-level coverage by year and sensor contribution.
- Rebuild/reconcile TW-G daily ledger using redesigned P5/P7 while preserving all other G engine semantics.
- Produce exact before/after semantic map showing old P5/P7 implementation -> new redesigned pool implementation.
- Run no strategy PnL/NAV/alpha evaluation during sensor design or G reconstruction.

PHASE 3 ??FORMAL G RELEASE:
Apply the selected Balanced Engine-Aligned formal release philosophy to the redesigned pool implementation.
- P1/P6/global degraded rules remain as already approved.
- P2/P3/P4 existing requirements remain.
- P5/P7 remain complete-year breadth gates under their redesigned pool budgets.
- mathematical warm-up remains distinct from source gaps.
If the predicate passes:
- materialize the formal 2017-2025 G ledger/release evidence;
- validate Module/Data/reference/PIT integrity;
- immediately continue into Blocks B-G under the same ROADMAP_JOB lock.
If it fails:
- continue redesign/source work while an actionable in-envelope path remains.
- outer BLOCKED only with alternatives-exhausted proof under GOV79R controller rules.

PHASE 4 ??JOB2 B-G, CONDITIONAL ON FORMAL G RELEASE:
North-star:
For each calendar year 2017-2025 independently start with NT$1,000,000 and maximize defensible year-end wealth within PIT-safe/real-world executable constraints, while avoiding unacceptable MDD, fragility/overfit, capital inefficiency, and infeasible execution. Secondary diagnostics explain the primary wealth result.

B. Causal stacking/cross-lane confirmation:
- frozen Job1 Monster50/Rapid20 alpha rules unchanged;
- optimize only Job2-owned stacking/confirmation;
- Candidate creation/comparison autonomous.

C. Crash:
- optimize PIT-safe generated Crash state/permission Candidates;
- assess protection, false positives, missed upside, MDD.

D. Recovery:
- jointly optimize Recovery with G/Crash evidence;
- assess delay, false recovery, missed upside and re-entry quality.

E. Allocation/M:
- optimize ranking/allocation inside G/Crash limits;
- G remains outer exposure permission under current architecture, not Job1 alpha ranking.

F. Sizing:
- optimize size/add/reduce inside caps;
- no leverage/short directional/derivative directional exposure.

G. Portfolio/daily NAV:
- executable accounting/execution facts are evidence constraints, not free knobs;
- use SKILLS/profit_sum/SKILL.md YEARLY_RESET;
- each 2017-2025 calendar year independently begins NT$1,000,000;
- PRIMARY table: year, starting capital, year-end value, yearly return.
- SECONDARY: MDD, utilization, idle cash, turnover, opportunity loss, exposure, Crash false positives, Recovery delay, missed upside, robustness/execution.

Recursive optimization:
- B-G may cross-compare/backtrack/retune/recombine under Job2 ownership using full-stack evidence.
- Job1 freeze remains immutable.
- use small attributable experimental deltas while allowing recursive full-stack search.
- stop when Pareto frontier/robust region is materially stable and further search adds little value/information; do not chase trivial CAGR noise.

Final workflow:
research/data -> optimize -> Candidate -> validation -> profit_sum/performance as applicable -> recursive optimize -> finalist Candidate(s) -> GPT coordinator review -> USER Freeze -> validation Freeze profile -> release.
Do not Freeze or enter Job3 automatically.

job_controller_rules:
- Same outer ROADMAP_JOB RUNNING lock across all internal phases.
- Internal COMPLETE/BLOCKED_PATH are checkpoints only.
- Continue alternative in-envelope paths automatically.
- PENDING only for exact reserved-user/outside-envelope decision.
- BLOCKED only when all present productive in-envelope alternatives are exhausted.
- Do not stop just because P5/P7 redesign, G release, B, C, D, E, F, or G individually completes.

outputs:
- updated active Job2 contract and P5/P7 pool-level authority
- P5/P7 redesign research/evidence and semantic map
- redesigned P5/P7 deterministic historical panels
- formal G ledger/release if predicate passes
- downstream B-G Candidate/evidence artifacts if unlocked
- Job2 2017-2025 YEARLY_RESET primary wealth table if unlocked
- RESULTS/JOB2_P5P7_POOL_REDESIGN_THROUGH_G_20260919.md
- final Job2 conclusion package if reached
- alternatives-exhausted blocker proof only if genuinely necessary

verification:
- no strategy performance used for P5/P7 sensor selection/design
- no 2026 strategy outcome leakage
- P1-P4/P6 and global G engine unchanged except explicit P5/P7 redesign interface
- Job1 frozen alpha unchanged
- source/PIT/replay/data dependency validation
- Candidate/Validation lifecycle audits
- profit_sum/performance separation
- rule audit, repository ownership audit, model/reference/dependency audits
- git diff --check, workspace hygiene
- exact final main SHA governance.yml SUCCESS before outer terminal ACK

completion:
JOB2_P5P7_REDESIGN_AND_JOB2_COMPLETE
JOB2_P5P7_REDESIGN_AND_JOB2_BLOCKED
JOB2_P5P7_REDESIGN_AND_JOB2_PENDING_USER
JOB2_P5P7_REDESIGN_AND_JOB2_FAILED

interruption_rule:
Do not yield after authority sync, redesign research, a sensor-set Candidate choice, source materialization, formal G release, or any B-G block checkpoint. Continue under the Job controller.
PENDING only for Freeze, cross-Job transition, irreducible material trade-off, true topology/frozen-boundary change outside this authorization, or another exact reserved-user decision.
INTERRUPTED only for a short-lived external result/CI or unavoidable execution interruption.
BLOCKED only after all present in-envelope productive alternatives are exhausted with required evidence.
