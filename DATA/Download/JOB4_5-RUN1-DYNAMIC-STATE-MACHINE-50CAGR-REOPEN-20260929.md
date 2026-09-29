# Job4.5 Run1-informed Dynamic Portfolio State Machine / 50%-CAGR reopen

status: USER_AUTHORIZED_REOPEN
task_id: JOB4_5-RUN1-DYNAMIC-STATE-MACHINE-50CAGR-REOPEN-20260929
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
mainline_job: JOB4_5
reopen_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

## User authorization

On 2026-09-29 the user authorized replacing the not-yet-executed simple 0-5 Top-K READY design with a Run1-informed Dynamic Portfolio State Machine.

The user specifically requires interaction logic rather than a naive fixed-K sweep:
- a held stock should not necessarily be sold merely because its current cross-sectional rank falls just outside the entry K;
- hold/exit needs tolerance / hysteresis and stock-specific deterioration;
- a bull / strong-ignition environment may justify expansion beyond the normal concentrated book, potentially toward 15 names;
- an exceptionally strong challenger may overtake an existing acceptable holding;
- all mechanisms must interact with G, capital, persistence and the <=10 total-human-actions/day limit.

There is NO user rule imposing a YELLOW/ORANGE 1% per-stock target ceiling. Do not reintroduce it.

## Exact retained Run1 / Job3 priors to consume first

Do not reinvent these mechanisms. Read and bind exact semantics/provenance before implementation:

1. DATA/Download/JOB3_THIRD_REVISION_RUNTIME_EXPANSION_RUN1_HISTORICAL_RESCUE_PRIORS_20260923.md
   - D58: wide discovery + quick-loss/no-ignite handling; weak/filler negative median holding reduced about 10bd -> 5bd.
   - D62/D63: 2025 losers largely no-follow-through; blanket early release also released winners, so conditioning is required.
   - D69: repeated WEAK/ADDON pressure restricted; STRONG ignition explicitly excluded.
   - D72: entry allowed; repeat weak pressure tightens proof D5 toward D3; strong entries not targeted.
   - D73/D74 lesson: preserve winners while selectively blocking/releasing weak losers.

2. DATA/Download/JOB3_THIRD_REVISION_RUN1_FULL_RECOVERY_VALIDATION_20260923.md
   - exact recovery pointers include MODEL/RUN1_FINAL_SELF_CONTAINED_SPEC.yaml,
     RESULTS/RUN1_FINAL_AUTHORITY_RESOLUTION_DETAIL_20260909.md,
     RESULTS/JOB2_BLOCK_E_D63_D65_D72_RECONSTRUCTION_20260920.md,
     DATA/derived/job2_block_e/d63_d65_d72_reconstruction_20260920/.
   - reconstruct STRONG_IGNITION / WEAK_IGNITION / BALANCED_ADDON from decision-time state; no realised outcome labels.

3. DATA/Download/JOB3_RESCUE_PORTFOLIO_CONVERSION_ATTRIBUTION_DELTA_20260924.md
   - OpportunityQueue / ReplacementEngine prior:
     stronger new candidate may replace weakest eligible holding only with a bounded replacement margin;
     next-observable-open, shared cash, G cap, no leverage.
   - causal order prior: ConvictionScore -> Replacement -> Sizing/Add -> Winner Lifecycle.

4. DATA/Download/JOB3_RESCUE_REPEAT_SIGNAL_STACKING_DELTA_20260924.md
   - repeated same-code signals may be positive strength/add evidence when observable and capital/G permit;
   - strong repeated confirmation must not be confused with repeated weak failure.

Historical outcome-selected accepted paths remain non-promotable. Reuse mechanism priors, not hindsight decisions.

## Architecture hypothesis

Research a persistent Dynamic Portfolio State Machine, not a daily Top-K rebalance.

### State dimensions

A. G = RISK CAPACITY
- G remains the outer portfolio safety/exposure control.
- G constrains how much risk/capital may be deployed.
- RED / zero-G can require zero exposure under inherited semantics.

B. OPPORTUNITY / IGNITION BREADTH = OPPORTUNITY CAPACITY
- derive only from decision-time quality/strength evidence already available or lawfully reconstructed;
- measure how many sufficiently strong opportunities exist and whether strong ignition is broadening;
- this may expand desired slot count in strong/bull opportunity regimes;
- do not use index/year identity or future returns as the expansion trigger.

C. HOLDING STATE
Each held code must be classified from observable state, e.g.:
- STRONG / strengthening / confirmed;
- NORMAL / acceptable;
- WEAK / no-follow-through / proof-required;
- DETERIORATING / exit-eligible.
Exact labels must reuse retained semantics where possible.

### Dynamic slots

Do NOT fix K=5.

Search for a robust sweet spot over a bounded dynamic range:
- normal/base concentration neighborhood: 1..10;
- bull/strong-opportunity expansion may extend up to 15;
- zero positions allowed when G/opportunity state warrants;
- use coarse-to-fine search / monotone neighborhoods, not brute-force combinatorial tuning.

Conceptually:
desired_slots = OpportunityCapacity(state)
allowed_slots = RiskCapacity(G, action-feasibility)
active_slot_target = bounded interaction of desired_slots and allowed_slots.

Do not assume G alone determines K. Do not assume opportunity breadth can override G.

### Entry / Hold / Exit hysteresis

Entry and exit thresholds must differ.

- ENTRY: only sufficiently high-ranked / high-conviction candidates may enter an empty or expansion slot.
- HOLD: a held stock may remain even if it falls outside the current entry Top-K; do not sell simply because rank moves from K to K+1.
- WEAK PROOF: weak/no-follow-through holdings receive a bounded proof window using retained D58/D63/D69/D72 priors.
- EXIT: require stock-specific deterioration / proof failure / lifecycle condition, or G-driven contraction.
- Rank hysteresis / hold tolerance must be tested as a neighborhood, not hard-coded from hindsight.

### Challenger override / replacement

A new challenger may replace the weakest acceptable holding only when:
- challenger is lawful and decision-time observable;
- advantage over weakest holding exceeds a tested replacement hurdle;
- replacement respects shared cash, G and action budget;
- ordinary rank jitter cannot trigger replacement.

Strong ignition / exceptional conviction may support challenger override, but must remain PIT-safe and year-agnostic.

### Winner persistence

Strong / I-confirmed / repeated-strength holdings should not inherit weak-failure tightening.
Test whether observable renewed strength justifies:
- continued hold;
- bounded add / capital concentration;
- resistance to challenger replacement.
Reuse existing repeat/I/tier/ret20/Conviction evidence first.

## Capital allocation and idle cash

Within active slots:
- compare equal-weight versus bounded conviction/strength-weighted capital;
- G controls total portfolio exposure;
- no inherited 1% per-stock ceiling applies as user policy;
- no leverage.

Explicitly decompose cash into:
1. G_REQUIRED_CASH: cannot be deployed because of G/risk state.
2. OPPORTUNITY_REQUIRED_CASH: G permits exposure but insufficient candidates meet entry/quality criteria.
3. AVOIDABLE_IDLE_CASH: both G and valid opportunity capacity permit deployment but portfolio construction leaves capital unused.

Only category 3 is an architecture defect by default. Do not optimize raw idle cash to zero.

## Human action hard constraint and G-contraction interaction

HARD MAXIMUM = 10 TOTAL human order actions per trading day.
Count ALL human-required entries, exits, replacements, adds/reduces, lifecycle exits and G/risk reductions. No mandatory-action exclusion.

This creates a real interaction with bull expansion:
- if the portfolio expands to >10 names, a sudden G contraction/RED event may require more than 10 sells to comply immediately.
- Do not hide this with an exception.
- Test architectures that make Dynamic K, concentration, staged/non-staged contraction semantics and inherited G rules jointly feasible.
- If exact inherited G compliance and <=10 total actions/day are mathematically incompatible for a K>10 state, document the conflict and either reject that state/candidate or stop at the reserved architecture gate; do not silently weaken G or Action10.
- A 15-slot bull expansion is a research hypothesis, not a required outcome.

## Objective and 50%-CAGR gap

SOLE ranking KPI:
maximize full 2017-2025 same-chain compounded terminal wealth under the existing central primary research cost convention.

~50% CAGR is the user's performance aspiration and a gap-decomposition reference, not a guaranteed pass threshold and not permission for overfit.

Diagnostics/guards:
MDD, yearly returns, 0050, turnover, action distribution, cost sensitivity, idle-cash categories, concentration and tracking.

Decompose the residual performance gap across:
- upstream opportunity/selection quality;
- G risk capacity;
- opportunity breadth / ignition;
- Dynamic K / concentration;
- capital allocation/utilization;
- winner persistence;
- weak/no-follow-through early exit;
- challenger replacement;
- Action10 constraint.

Oracle/hindsight may only provide labeled diagnostic upper bounds.

## Required comparisons and cohorts

Compare on one consistent convention:
- fixed V4 incumbent;
- A10_Q90_D10_ADV25 prior Action10 incumbent;
- simple persistent Dynamic-K controls;
- serious integrated State Machine survivors.

2024/2025 = primary failure diagnostics.
2019 = non-target diagnostic.
No calendar-year live rule.

Specifically report:
- whether 2025 bad-stock persistence/no-follow-through is materially repaired;
- whether 2020/2021 strong-year capture lost under prior Action10 is recovered;
- whether bull expansion adds compound wealth or merely reintroduces weak-name dilution.

## Search design

Use coarse-to-fine / mechanism-first interaction search, not exhaustive Cartesian brute force.

Required interaction families:
1. G x OpportunityBreadth x K/base-expansion.
2. Entry threshold x Hold tolerance x Weak-proof/early-exit.
3. Challenger margin x Hold state x Opportunity strength.
4. K x Allocation concentration x idle-cash decomposition.
5. Expansion x G contraction x total Action10 feasibility.
6. Full integrated interaction of surviving mechanisms.

For each mechanism, reuse retained evidence and test ablations. Do not optimize each module independently then blindly concatenate.

## Decomposition / agents

Up to three independent read/research workers plus one coordinator are authorized where scopes do not mutate the same implementation files:

Worker A:
- G x OpportunityBreadth/Ignition x Dynamic K/base/bull expansion;
- capital utilization/concentration;
- G-contraction x Action10 feasibility.

Worker B:
- exact Run1 lifecycle transfer;
- Entry/Hold hysteresis;
- weak fast-proof / early exit;
- winner persistence;
- OpportunityQueue / challenger replacement.

Worker C:
- 50%-CAGR ceiling/gap attribution;
- same-convention incumbent comparisons;
- lawful oracle upper bounds and bottleneck classification.

Coordinator:
- exact shared definitions;
- retained-evidence binding;
- state-machine architecture;
- shared implementation;
- factorial/interaction design;
- integrated replay;
- deterministic guards;
- final compound ranking and governance.

Workers return compact evidence artifacts. Coordinator owns all shared code edits and final integration.

## Boundaries

- V4 and A10_Q90_D10_ADV25 remain incumbent evidence, not frozen architecture.
- No user 1% YELLOW/ORANGE per-stock ceiling.
- Preserve G/RED safety semantics and no leverage unless a genuine incompatibility reaches a user architecture gate.
- Continuous fractional-equivalent research accounting remains authorized.
- Exact market capacity/fill is external production uncertainty, not research hard gate.
- No paid execution data.
- No hindsight live features, MFE/perfect-exit decisions or realised-return ranking.
- No 2026 outcomes.
- No Freeze/production.
- No Job5/6.
- Closed research is reused, not rerun under renamed labels.

## Completion

Continue autonomously through all productive in-envelope research.

Terminal package must:
1. identify the highest-compound lawful Dynamic State Machine survivor under <=10 TOTAL human actions/day;
2. provide exact G/opportunity/K mapping and bull-expansion semantics;
3. provide exact Entry/Hold/Weak/Exit/Replacement state transitions;
4. compare V4, prior A10 incumbent and new survivor on the same compound convention;
5. report idle cash split into G-required / opportunity-required / avoidable;
6. report 2020/2021 capture, 2024/2025 attribution and 2019 diagnostic;
7. quantify 50%-CAGR gap/ceiling by architecture layer;
8. prove total-action max/p95/mean and days >10;
9. prove PIT/leakage/G/RED/cash/accounting/no-2026 guards;
10. run independent semantic review and terminal Jev after deterministic filtering when available;
11. exact-SHA CI and terminal sync;
12. stop at the user gate before Freeze/production/Job5/6/2026.

Missing 50% CAGR alone is not a blocker. If the state-machine architecture remains far below target, identify whether the residual ceiling is upstream alpha/selection, G, opportunity scarcity, concentration/lifecycle, or Action10.
