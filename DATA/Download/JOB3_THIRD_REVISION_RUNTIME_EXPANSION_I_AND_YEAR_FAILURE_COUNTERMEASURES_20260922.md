# Job3 Third Revision — Runtime Expansion Authority

status: USER_AUTHORIZED_RUNNING_SCOPE_EXPANSION
task_id: JOB3-THIRD-REVISION-COUNTERFACTUAL-IDENTIFICATION-20260922
mainline_job: JOB3
uses_2026_outcomes: false

## Purpose

This sidecar expands the currently RUNNING Job3 third revision without replacing
or invalidating its frozen running input blob. It must be consumed as an
additional runtime authority only. Do not rewrite prior Job2/Job3 history and
do not restart a second Roadmap Job.

The user explicitly authorizes two additional research lines inside the same
Job3 RUNNING lock:

1. formalize and test an Information-confirmation layer, referred to here as I;
2. expand the countermeasures for the distinct 2019 / 2024 / 2025 failure
   mechanisms, while preserving year-agnostic live rules.

## I-layer authority

### Current truth

No canonical repo implementation or frozen definition of an I multiplier was
located. Therefore do not pretend an existing I formula is authoritative.

Treat I as a new Job3 research candidate with this role:

> decision-time, PIT-safe information confirmation that is separate from the
> existing market-safety G and separate from the existing model/candidate
> quality score M.

I may filter, rank, or weight already-admissible candidates only if its inputs
were genuinely observable at the decision time.

### Required first step: source inventory

Before constructing I, inventory the already materialized PIT-safe data that can
legitimately support information confirmation. Examples of candidate categories
to inspect, only if actually present with usable historical availability:

- company fundamental / financial information;
- industry / sector information;
- theme / business exposure information;
- corporate event / earnings / guidance style information;
- other canonical decision-time information fields already retained in the repo.

Do not introduce a field merely because it would explain historical winners.

Produce an exact availability matrix:
source/field -> available_from -> PIT timestamp semantics -> coverage by year ->
missingness -> leakage risk -> admissible for I yes/no.

### I counterfactual families

If source coverage supports it, build 2-3 conceptually distinct I families:

A. confirmation-only:
- existing Select/M ordering remains primary;
- I only boosts/reduces confidence/weight when independent information confirms
  or contradicts the candidate.

B. gate/quality filter:
- remove only candidates failing a clearly defined PIT-safe information test.

C. continuous information weight:
- bounded scalar/rank weight using only decision-time available information.

These are candidate families, not mandatory formulas. Use the actual source
inventory to decide what is admissible.

Hold G and downstream execution semantics fixed for the first I-only
counterfactual. Then, only after independent attribution, test I x M /
I x Allocation or I x G interactions.

### I anti-overfit rules

- I may be motivated by 2019/2024/2025 diagnostics, but the same rule must apply
  unchanged across 2017-2025.
- no calendar-year flag, no date carveout, no future-winner label;
- no future earnings/restatement value unavailable at the decision date;
- no benchmark-leader hindsight as a live feature;
- 2026 remains sealed.

## Failure-specific countermeasure expansion

The following are research hypotheses / repair directions, NOT year-specific
live branches. Each observed bad year motivates general rules that must then be
replayed unchanged across 2017-2025.

### 2019 — positive alpha but participation/capital-deployment deficit

Observed mechanism:
- retained upstream alpha is positive;
- formal benchmark gap remains large;
- liquidity explains little;
- current evidence points to under-capture of available alpha through
  participation/capital deployment.

Expand countermeasures around:

1. Allocation/Sizing quality weighting:
   - compare equal allocation against decision-time quality-weighted deployment;
   - identify high-quality eligible signals displaced by lower-quality concurrent
     positions;
   - test M-only and, if admissible, I x M weighting.

2. Global G:
   - continue bounded global G composition/threshold/light-switch/cap-map
     counterfactuals;
   - specifically measure false de-risking / late re-risking opportunity cost;
   - preserve 2022 downside protection as a control.

3. Entry/Exit:
   - quantify how much of the remaining 2019 deficit can be recovered by
     executable Entry/Exit variants before concluding the problem is purely
     capital deployment.

Do not create a "2019 mode".

### 2024 — weaker upstream yield plus participation interaction

Observed mechanism:
- upstream independent yield is weaker than strong control years;
- participation/capacity still matters;
- liquidity alone is negligible.

Expand countermeasures around:

1. Select frontier:
   - test whether current threshold/rank composition admits too many weak
     candidates or excludes stronger near-miss candidates.

2. I layer:
   - test whether PIT-safe company/industry/theme confirmation can separate
     stronger and weaker candidates before capital allocation.

3. Allocation/Sizing:
   - test whether quality-weighting improves capture when upstream alpha is
     heterogeneous.

4. Global G:
   - test whether the global G state/cap path is mistimed in strong bull periods
     without sacrificing the 2022 downside-control behavior.

Do not create a "2024 mode".

### 2025 — weak upstream alpha / candidate quality

Observed mechanism:
- upstream independent return is much weaker than controls;
- M50 Radar is particularly weak;
- liquidity relaxation helps only modestly;
- simple utilization underfill does not explain the deficit.

Expand countermeasures around:

1. Select:
   - test adjacent admissible Select frontier candidates (including the current
     B_RELAX_W0.5_S3.50 replay already in progress);
   - test both relax and tighten/quality-improve directions where the canonical
     frontier permits them;
   - distinguish more opportunities from better opportunities.

2. I layer:
   - prioritize whether independent information confirmation can suppress weak
     upstream candidates or raise strong candidates before funding.

3. M / Allocation:
   - test whether weak Radar candidates receive too much capital relative to
     stronger Core/HP candidates;
   - evaluate I x M or M-only weighting only after single-factor attribution.

4. Entry/Exit:
   - still quantify executable capture improvement, but do not assume Exit can
     repair a fundamentally weak candidate set.

Do not create a "2025 mode".

## Cross-year repair selection

After current T1-T4 and this expansion produce evidence:

1. construct one unified mechanism matrix across:
   Select, Entry, Profit/Exit, I, M/Allocation/Sizing, global G, liquidity,
   execution and interactions;

2. rank each mechanism by:
   - directly recoverable benchmark-relative opportunity;
   - confidence / identifiability;
   - persistence outside the motivating year;
   - MDD effect;
   - complexity;
   - PIT/source quality;

3. form 2-3 repair paths only from mechanisms with strong evidence;

4. candidate paths may combine modules only after the single-factor
   counterfactual shows that each component contributes a real effect.

Examples of admissible combined paths if supported:
- Select + I;
- I x M Allocation;
- Global G + Allocation;
- Select + Entry/Exit;
- Select + I + Allocation.

Do not combine modules merely because the combined result backtests better.

## Validation standard

Every serious finalist must include:
- 2017-2025 YEARLY_RESET;
- formal 0050 Total Return and annual excess;
- 2019 / 2024 / 2025 improvement;
- 2020 / 2021 / 2022 / 2023 control behavior;
- MDD mean/worst;
- utilization / idle cash;
- turnover;
- lane/tier contribution;
- PIT/source status;
- parameter-neighborhood stability;
- focal-year exclusion / leave-one-year-out robustness;
- complexity-adjusted benefit.

Beating 0050 is a minimum floor, not the finish line.

## Runtime behavior

- Continue under the current RUNNING lock.
- Do not create a second Job3 task.
- Consume any already-completed T1/T2/T3/T4 outputs and do not duplicate work.
- If the executor has already reached a later block, integrate this authority
  at the next safe internal checkpoint.
- Do not stop merely because one I family or one year-specific hypothesis fails.
- Stop only at the existing terminal conditions of the running Job3 task.
- Do not read 2026.
