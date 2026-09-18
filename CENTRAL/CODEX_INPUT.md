status: COMPLETE
task_id: JOB2A2-TWG-FORMAL-G-RELEASE-GATE-DECISION-PACKAGE-20260919
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: fa0f37ef73114aa6361d754d098435c8d3b804a4
dispatch_parent_commit: d054a3ea81750119acdcda250f3280f7778a5f97
mainline_job: JOB2
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB2A2

required_skills: SKILLS/research/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
use_skills: SKILLS/research/SKILL.md, SKILLS/data/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

objective:
Produce a user-decision package for one canonical formal Job2 TW-G release gate. Design only 2-3 genuinely distinct, internally coherent gate alternatives; compare their implications using existing 2017-2025 availability/evidence only; recommend one if evidence supports a recommendation, but do not canonize, promote, freeze, or change the current G gate without explicit user approval.

problem_brief:
JOB2A proved that source admissibility is individually defined but the formal row/pool/global G release predicate is absent. All 69 current dependencies remain HISTORICAL_FAIL under project trust policy, so current formal contribution is zero. This task is therefore not a source-acquisition task and not a model-research task. It is a release-contract design and feasibility-analysis task.

frozen_authority:
- MODEL/LATEST_MODEL.md current CUTOVER composition.
- MODEL/modules/G_Market_Safety/V1/MODULE_VERSION.json current G Version.
- MODEL/ARCHITECTURE.md G role and downstream boundaries.
- MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md frozen G engine.
- DATA/PROJECT_DATA_TRUST_POLICY.md trust vocabulary/admissibility.
- MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md stricter source acceptance.
- DATA/JOB2A_TWG_FORMAL_G_GATE_CRITERIA_20260919.md identified the exact missing release predicate.
- No G formula, threshold, budget, cap, sensor semantic/weight, state taxonomy, PIT percentile window, or Recovery rule may change.

candidate_design_requirements:
Create only 2-3 alternatives. Every alternative must explicitly define:
1. admissible historical trust states for contributing sensors;
2. whether HISTORICAL_FAIL / forward-only inputs are always NA;
3. required sensor/pool set semantics;
4. per-pool row readiness;
5. global row readiness;
6. treatment of 40-59% pool coverage vs >=60%;
7. role of core pools P1/P2/P3;
8. 2017 rule, including percentile warm-up and source-unavailable early periods;
9. P5 and P7 minimum condition;
10. whether a row can be formal if some non-core pools are NA;
11. fail-closed behavior when readiness is not met;
12. whether the gate applies per row, per contiguous interval, or both;
13. minimum interval/year completeness required before Job2 use;
14. exact condition for JOB2_G_GATE_READY_FOR_USER_FREEZE_DECISION.

candidate_principles:
- Do not invent a gate merely to make current data pass.
- Do not require all 69 sensors unless a principled justification exists.
- Do not confuse engine CoverageFactor with release readiness; an alternative may deliberately reuse >=60% / 40-59% semantics only if it explains why this is appropriate as release policy.
- Missing stays NA.
- Core systemic detection must not become dependent on optional narrative/fundamental pools if that would structurally make G unavailable.
- Conversely, do not create a trivial core-only gate that makes P5/P7 permanently irrelevant without explaining why that preserves the architecture's intended breadth.
- Release policy must be monotonic/fail-closed: less admissible data cannot increase confidence or create a safer state.
- The release gate must not tune to crashes, returns, PnL, or favorable market outcomes.

preferred_alternative_shapes_to_consider_not_assume:
Consider whether the genuinely distinct options naturally map to:
A. strict broad-pool gate;
B. balanced engine-aligned gate;
C. core-first/degraded-information gate.
Use different alternatives only if they represent materially different release philosophies. Do not force three if only two are coherent.

feasibility_simulation:
Use existing 2017-2025 research availability/valid-interval evidence only to estimate structural usability under each proposed gate.
Allowed evidence includes:
- existing daily research ledger;
- sensor integrity valid_from/valid_to;
- coverage_summary_by_pool_year;
- failure/NA ledger;
- Job83 and JOB2A reconciliation.
The simulation must be explicitly labeled:
AVAILABILITY-ONLY / NON-FORMAL / NOT-PIT-CERTIFICATION / NOT-PERFORMANCE.

For each candidate report:
- percentage/count of 2017-2025 trading rows structurally gate-ready under existing research availability;
- by-year readiness;
- by-pool readiness;
- first usable date;
- longest unavailable interval;
- P1/P2/P3 failure frequency;
- P5/P7 contribution/absence impact;
- how much readiness depends on currently PENDING or HISTORICAL_FAIL inputs;
- number/list of dependencies that would become highest-priority source/PIT blockers if this gate were chosen.

CRITICAL:
Because all current dependencies are HISTORICAL_FAIL, do not call any simulated row formally usable. Simulate only the availability shape that would result if the same rows later became formally admissible. Current formal readiness remains zero for every candidate.

2017_analysis:
Separate:
- unavoidable mathematical warm-up caused by frozen percentile windows;
- missing historical source availability;
- gate-policy failure.
Do not require "every 2017 trading day" if frozen mathematics make early warm-up impossible unless that is an intentional candidate design. Show the practical consequence of each choice.

p5_p7_analysis:
Explicitly test at least these policy concepts where relevant:
- hard-blocking P5/P7;
- P5/P7 required only once their pool coverage reaches an explicit threshold;
- P5/P7 permitted NA with confidence/coverage degradation but not complete exclusion from long-run certification.
Explain architecture implications. Do not choose based on maximizing row availability alone.

decision_dimensions:
Compare candidates on:
- fidelity to existing G architecture;
- systemic-risk coverage;
- robustness to missing data;
- dependence on hard-to-source sensors;
- formal auditability;
- historical feasibility;
- forward operational feasibility;
- risk of false confidence from sparse data;
- risk of making G unusably strict;
- long-run maintainability;
- amount of source/PIT closure still required.

no_political_or_subjective_scoring:
Do not assign arbitrary numeric overall scores. Use factual trade-off comparison and, if appropriate, a reasoned recommended candidate based on explicitly stated design objectives. Final selection remains the user's decision.

canonical_change_boundary:
This task is analysis/decision-package only.
Do NOT:
- edit MODEL/LATEST_MODEL.md;
- create G/V2;
- change G/V1;
- change DATA trust states;
- promote any source;
- build a formal ledger;
- change current JOB2_G_GATE_BLOCKED;
- start source acquisition;
- start Job2 Blocks B-G.

A small terminal CURRENT_STATUS update to say "G release gate decision awaiting user" is allowed only if normal project convention requires it; if written, it must not embed candidate details as authority.

outputs:
Create:
RESULTS/JOB2A2_TWG_FORMAL_G_RELEASE_GATE_DECISION_PACKAGE_20260919.md

Optional machine-readable comparison:
DATA/derived/job2_g_gate/job2a2_gate_decision_20260919/gate_feasibility_comparison.csv

The report must contain:
- 2-3 candidate gate definitions in exact pseudo-contract form;
- availability-only feasibility results;
- trade-offs;
- unresolved design risks;
- recommended candidate if justified;
- exact user decision requested;
- explicit statement that current formal readiness remains 0 because 69/69 are still HISTORICAL_FAIL;
- exact source/PIT priorities that would follow each option.

tests:
- deterministic feasibility simulation from existing evidence only;
- no 2026 inputs;
- no alpha/PnL/future-derived columns used;
- no canonical MODEL/DATA trust mutation;
- repository ownership audit;
- model_version governance + cutover audits to prove no Version change;
- git diff --check;
- workspace hygiene.

user_gate:
End at:
JOB2A2_G_RELEASE_GATE_AWAITING_USER_DECISION

Do not auto-select/canonize even if one option is recommended.

no_agents:
Do not create new agents, subagents, workers, or parallel agent waves.

interruption_rule:
No voluntary interruption for phase completion, duration, checkpoint, or context conservation. Continue through analysis, simulation, report, local verification, commit/push. Final exact-SHA CI is the only planned external wait.

terminal_gate:
- exact final main SHA governance.yml SUCCESS required before terminal ACK.
- no main mutation after exact-SHA remote green.

completion:
JOB2A2_G_RELEASE_GATE_AWAITING_USER_DECISION
JOB2A2_G_RELEASE_GATE_ANALYSIS_BLOCKED
JOB2A2_G_RELEASE_GATE_FAILED
