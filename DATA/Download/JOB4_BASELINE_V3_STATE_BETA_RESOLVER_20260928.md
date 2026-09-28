# Job4 Baseline V3 Adoption + State-Conditioned Alpha/Beta Resolver

status: USER_AUTHORIZED_REOPEN
task_id: JOB4-BASELINE-V3-STATE-BETA-RESOLVER-20260928
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
mainline_job: JOB4
reopen_job: JOB4
authority_mode: GOVERNANCE_REOPEN
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

## User authorization

The user accepts promotion of the best measured Job4 composite under the long-horizon geometric-return objective and asks how to address the remaining 2019/2024/2025 benchmark deficits.

Promote:
SALVAGE_COMPOSITE_RET20_GREEN_MIDDLE130_YELLOW75_G
to:
JOB4_RESEARCH_BASELINE_V3
/ PRE_EXECUTION_RESEARCH_BASELINE
/ PIT_PROXY_RESEARCH_ONLY
/ NOT_FROZEN.

Preserve Baseline V2 and all prior candidates as historical evidence.

This is NOT production Freeze and does not authorize Job4.5.

## Exact inherited facts

Baseline V2 + Current G geometric annual equivalent: 26.2829%.
Baseline V2 + Yellow75: 27.2015%.
Baseline V3 composite:
- Baseline V2
- Yellow75 G variant
- GREEN-only Ret20 tilt
- Middle1.3
geometric annual equivalent: 27.8795%.
Arithmetic mean: 29.5267%.
Excluding largest incremental year 2020: +1.0611 pp geometric vs Baseline V2.
2022 return: -3.6135%.
2022 MDD: -11.1905%.
Worst annual MDD: -22.0921%.
Vs Baseline V2 Current G:
- 2019: -0.5189 pp
- 2024: +0.9053 pp
- 2025: +2.5675 pp.

Thus 2019 is not the same failure mode as 2024/2025.

## Primary objective

MAXIMIZE_LONG_HORIZON_GEOMETRIC_RETURN.

Local annual or local-MDD tradeoffs are acceptable if:
- long-horizon geometric return improves;
- no cap/leverage/RED-safety breach;
- no chronology/PIT leakage;
- no single-year dependence hidden by averages;
- no catastrophic downside-regime shift;
- no 2026 fitting.

## Block 1 — Baseline V3 adoption

Update canonical Job4 research authority:
- Baseline V3 = SALVAGE_COMPOSITE_RET20_GREEN_MIDDLE130_YELLOW75_G.
- Baseline V2 becomes prior research baseline evidence.
- FMB remains prior incumbent/champion evidence.
- update CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json with exact V3 definition, annual results, geometric objective, and remaining weak-year deficits.

No production Freeze.

## Block 2 — Do NOT reopen weak-year root cause from zero

Use the durable knowledge registry and exact warm pointers only.

Known:
- wholesale leader absence is not the primary corrected-carrier mechanism;
- capital routing / weak-name dilution / lifecycle are real;
- concentration/routing substantially improved 2024/2025;
- V3 does not improve 2019;
- G is not the sole cause;
- year identity is forbidden as a live rule.

Question:
What observable state distinguishes sessions where concentrated alpha routing works from sessions where broader market/beta participation should be retained?

## Block 3 — Observable state resolver

Build a compact decision-time state signature from existing PIT/research-safe fields only.

Candidate state dimensions, used only if exact current evidence exists:
- G state / G subpool stress;
- 0050 contemporaneous trend (e.g. existing ret20/ret60 fields, no future return);
- cross-sectional candidate-quality distribution / score dispersion;
- fraction of eligible names with strong ret20;
- revenue-confirmed / high-precision share;
- effective candidate count / concentration pressure;
- alpha target utilization versus G-allowed exposure;
- idle capacity inside the G cap;
- PIT-safe breadth / leadership-concentration fields only where already admissible.

Do not use calendar year as input.
Do not use future benchmark return, leader label, future PnL, MFE/MAE or post-exit outcomes.

The resolver may choose among a small fixed policy set only:
- V3 concentrated alpha policy;
- V2 Current-G policy;
- V2 Yellow75 policy;
- a bounded residual 0050 beta sleeve candidate defined below.

No unrestricted ML search. Prefer an interpretable decision tree / state rule with a small number of predeclared branches.

## Block 4 — Residual 0050 beta sleeve

This is a NEW bounded Job4 architecture candidate because repo search found no prior 0050/beta residual-sleeve test.

Economic purpose:
When G allows exposure but the alpha book does not use the full allowed exposure because of concentration ceilings, tradability, or insufficient high-confidence targets, residual risk budget should not automatically remain cash or be forced into weak names.

Define:
allowed_total_exposure = G cap × NAV.
alpha_target_exposure = executable target exposure from the selected alpha policy.
residual_capacity = max(0, allowed_total_exposure - alpha_target_exposure).

Beta sleeve:
- alpha book always has first priority;
- 0050 may fill some/all residual_capacity only;
- beta sleeve may NEVER raise total exposure above G cap;
- RED remains zero exposure;
- no leverage;
- no replacement of existing alpha targets;
- no use of future benchmark return.

Before executable replay:
- verify a same-accounting-basis, tradable 0050 price/dividend/corporate-action path exists for 2017–2025;
- if only a total-return benchmark reference exists and cannot be made execution-compatible, treat sleeve as DIAGNOSTIC_UPPER_BOUND_ONLY, not an executable candidate.

Predeclared scope variants only:
A. residual sleeve GREEN only;
B. residual sleeve GREEN+YELLOW;
C. residual sleeve all non-RED states.
No finer grid unless Jev/evidence shows one of these is non-actionable for a deterministic reason and a single bounded replacement is explicitly justified.

## Block 5 — Active Jev state reasoning

Codex MUST proactively call live Jev after deterministic state summaries are built.

Use the existing lawfully available local TypeSafe credential path; secret stays process-memory only and must never be printed/logged/committed.

First Jev call:
rank which observable state dimensions are most useful for distinguishing:
- 2019-like under-capture;
- 2024/2025-like concentration opportunity;
without using year identity in live logic.

Typed choices should be named state hypotheses, not free-form hidden rules.

Second Jev call:
rank the bounded resolver/beta-sleeve candidates after exact replay:
- V3_GLOBAL
- V3_STATE_RESOLVER
- V3_PLUS_BETA_GREEN
- V3_PLUS_BETA_GREEN_YELLOW
- V3_PLUS_BETA_NON_RED
- NEED_MORE_EVIDENCE

Objective:
MAXIMIZE_LONG_HORIZON_GEOMETRIC_RETURN
with local tradeoffs allowed.

Jev is advisory only.

## Block 6 — Weak-year resolution matrix

For every lawful candidate report:
- geometric annual equivalent 2018–2025;
- arithmetic mean;
- annual return 2019/2024/2025;
- excess vs 0050 in those years;
- 2022 return/MDD;
- worst annual MDD;
- strongest-year exclusion;
- utilization / idle cash;
- alpha exposure / beta sleeve exposure;
- leader capital-day share;
- effective holdings;
- turnover;
- matched incremental effect vs V3;
- contribution by state.

The task is successful even if no candidate closes all benchmark gaps.
Do not force-fit to 0050.

The terminal question is:
Does a state-conditioned alpha/beta architecture materially improve long-horizon geometric return and reduce weak-year under-capture without creating a new structural risk regime?

## Block 7 — Validation

Required:
- same rule across 2017–2025;
- YEARLY_RESET exact replay;
- no 2026;
- leave-one-year / strongest-year diagnostics;
- diagnostic exclusion of 2019/2024/2025 without fitting to those labels;
- exact 0050 comparison;
- source/PIT accounting for any beta sleeve;
- cap invariants;
- exact lineage;
- research-conclusion regression audit;
- live Jev evidence;
- exact pushed-SHA CI.

## Terminal

Produce:
- RESULTS/JOB4_BASELINE_V3_STATE_BETA_RESOLVER_20260928.md
- baseline_v3_decision.json
- state_signature_matrix.csv
- alpha_beta_resolver_candidates.csv
- beta_sleeve_annual.csv
- weak_year_resolution_matrix.csv
- state_contribution_attribution.csv
- jev_state_hypothesis_ranking.json
- jev_resolver_ranking.json
- exact lineage/source manifest
- updated knowledge registry

Stop at Job4 user gate.
No Job4.5 READY.
No Freeze.
No Job5/6.
No 2026 outcomes.
