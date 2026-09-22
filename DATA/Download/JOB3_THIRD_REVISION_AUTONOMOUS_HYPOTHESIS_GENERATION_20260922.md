# Job3 Third Revision — Autonomous Hypothesis Generation Authority

status: USER_AUTHORIZED_RUNNING_SCOPE_EXPANSION
task_id: JOB3-THIRD-REVISION-COUNTERFACTUAL-IDENTIFICATION-20260922
mainline_job: JOB3
uses_2026_outcomes: false

## User intent

The user should not have to manually enumerate research ideas one by one.
Inside the current RUNNING Job3 lock, the executor is explicitly authorized and
expected to generate additional evidence-driven repair hypotheses autonomously,
screen them, and pursue the most promising mechanisms.

The user's role is to define objectives and guardrails. The research system owns
hypothesis generation, prioritization, falsification, bounded interaction search,
and candidate synthesis.

Do not wait for the user to suggest the next mechanism if existing evidence
supports a reasonable next test.

## Evidence already available

Use existing durable evidence before inventing new hypotheses.

Examples already visible in the repo:

1. Rapid20 signal clustering / repeated episode evidence:
   Job77 reports duplicate-hit multipliers roughly 1.63-2.08 across retained
   selectors and episode merge windows. This is direct evidence that repeated
   signals cluster and may contain incremental information.

2. Tier-quality separation:
   Rapid20 High-Precision has materially higher native precision than Core and
   Radar. Monster50 and Rapid20 tier/lane contributions also differ materially
   by year.

3. Cross-lane resonance:
   Job78 reports strong M50 native-label lift for exact-date and bounded
   cross-lane co-signals. This is evidence for confirmation/stacking research,
   not merely an intuition.

4. Winner-tail evidence:
   Job79 return tails show materially fat upside tails, especially M50 Core
   Terminal-40BD and Rapid20 HP. Historical active exits often reduce mean
   return versus terminal comparators, suggesting winner-extension / conditional
   hold logic deserves explicit testing.

5. Weak-pool evidence:
   Some lane/tier/year combinations, especially M50 Radar in 2025 and Rapid
   Radar in 2024, have weak or negative independent contribution while stronger
   tiers remain positive.

6. I evidence:
   Job3 I-only continuous revenue weighting is monotonic across 1.10/0.90,
   1.25/0.75, and 1.40/0.60 and improves most years. I is now a supported repair
   target, not a speculative placeholder.

7. Allocation evidence:
   Job3 allocation counterfactuals produce positive but modest improvement,
   implying capital ranking/deployment can matter even when selection identities
   are held fixed.

8. Simple M50 Select relaxation is already falsified:
   B_RELAX_W0.5_S3.50 adds candidates but does not materially repair 2019/2024/2025.

These are not exhaustive. Search the existing Job1/Job2/Job3 evidence for other
mechanisms before proposing blind candidates.


## Problem-year-first research order

The research order is explicitly **problem-year first**, followed by cross-year
side-effect validation.

This does NOT authorize year-specific live rules. It changes the experimental
sequence only.

### Stage 0 — establish target gaps

Primary repair years:
- 2019: large benchmark deficit with positive upstream alpha; primary question is
  participation / capital deployment / capture.
- 2024: large benchmark deficit with weaker upstream yield plus participation
  interaction.
- 2025: largest benchmark deficit with clearly weak upstream candidate quality.

2023 is a near-control / small deficit, not a primary optimization target.
2020, 2021, 2022 are important positive/downside controls.

### Stage 1 — target-year diagnostic screen

For every new hypothesis, first ask:

1. Does the mechanism directly address the diagnosed failure mode?
2. Does it improve at least one primary problem year materially?
3. Does it avoid clearly worsening another primary problem year for the same
   mechanism class, unless there is a strong compensating rationale?
4. Is the effect large enough to matter relative to the original benchmark gap?

Use the problem-year data to prioritize and cheaply screen hypotheses.

Do not run expensive full-period NAV on every speculative branch.

Suggested target-year priority:

#### 2019 first
Prioritize:
- capital replacement / opportunity routing;
- repeat ignition and add-on;
- cross-lane confirmation;
- I x M / tier allocation;
- winner extension;
- ranked allocation x global G;
- relaxed discovery x failure exit where it increases usable participation.

The candidate must show measurable recovery of the 2019 benchmark gap before
being considered a serious 2019 repair path.

#### 2025 first
Prioritize:
- weak-pool suppression;
- I x tier / I x M;
- strong-pool concentration;
- cross-lane confirmation;
- repeat ignition quality;
- weak-trade early failure exit;
- capital recycling;
- relaxed Select/Entry x tight failure Exit factorial.

The candidate must improve 2025 because of better quality/capital routing, not
merely by adding more trades.

#### 2024 after / alongside 2025 quality tests
Prioritize:
- I/tier quality separation;
- weak-trade release;
- strength-aware allocation;
- winner extension;
- global-G timing only where it also remains credible in 2019/2022 controls.

### Stage 2 — target-year interaction screen

If a main effect or a mechanism-motivated pair shows promise in a problem year,
test the smallest interpretable interaction needed to explain it.

Examples:
- I x tier;
- repeat ignition x add size;
- strong pool x hold extension;
- relaxed Select x tight Exit;
- freshness x capital replacement;
- ranked allocation x global G.

A neutral main effect may still proceed when a pre-specified interaction
mechanism requires both components.

### Stage 3 — side-effect gate

Only hypotheses that produce a meaningful target-year improvement advance to
full 2017–2025 side-effect validation.

Then measure:
- changes in 2020/2021/2022/2023;
- whether another problem year deteriorates;
- worst and mean MDD;
- turnover / concentration;
- utilization / idle cash;
- locked / forced exits;
- lane/tier contribution;
- parameter-neighbour stability.

Reject a candidate when target-year gain is paid for by an unacceptable loss in
control years or downside protection.

### Stage 4 — robustness / overfit gate

For survivors:
- run unchanged logic across all 2017–2025;
- focal-year exclusion / leave-one-year-out;
- nearby parameter neighbourhood;
- concentration by code / lane / tier / period;
- complexity-adjusted incremental benefit.

The problem years guide discovery; they never become features.

### Stage 5 — synthesis

Combine survivors only after their mechanisms are supported.

Prefer a repair path that:
1. directly closes meaningful portions of 2019/2024/2025 gaps;
2. has limited side effects elsewhere;
3. survives focal-year exclusion;
4. improves the integrated portfolio, not merely an independent-trade proxy.


## Autonomous research loop

At each internal checkpoint, follow the problem-year-first order above:

1. EVIDENCE MINE
   - inspect durable diagnostics already produced;
   - identify anomalous cohorts, repeated signals, tail behavior, capital
     displacement, state transitions, and interaction clues;
   - produce a concise mechanism hypothesis with exact supporting evidence.

2. HYPOTHESIS GENERATE
   - generate multiple distinct mechanism families;
   - separate evidence-backed hypotheses from exploratory blind probes;
   - do not merely enumerate nearby parameter values.

3. PRIORITIZE
   Rank hypotheses by:
   - direct evidence strength;
   - estimated recoverable benchmark gap;
   - causal identifiability;
   - PIT feasibility;
   - cross-year plausibility;
   - implementation complexity;
   - overlap/redundancy with already tested mechanisms.

4. SCREEN
   - use cheap diagnostic / proxy / small factorial tests first when valid;
   - advance only promising mechanisms to full stateful portfolio NAV;
   - do not use proxy results as final portfolio claims.

5. INTERACTION SEARCH
   - after main effects are understood, test evidence-motivated pairwise
     interactions;
   - allow an interaction even if one main effect is neutral when the mechanism
     logically requires the pair (e.g. relaxed discovery x fast failure exit);
   - use small factorials, not combinatorial brute force.

6. SYNTHESIZE
   - combine only mechanisms with causal support;
   - validate 2017-2025 and formal 0050;
   - preserve 2026 seal.

## Required autonomous hypothesis families

The following are the minimum families to consider, not a closed list.

### 1. Signal persistence / repeat ignition

Use repeated valid signal events as a candidate information source:
- first ignition versus second/third+ ignition;
- signal count within bounded past-session windows;
- same-lane persistence;
- tier upgrade persistence;
- cross-lane new confirmation;
- I-confirmed repeat ignition.

Test whether repeat ignition predicts stronger forward trade quality before using
it for add-on capital.

### 2. Tier transition / conviction upgrade

Treat transitions as events:
- Radar -> Core;
- Core -> HP where a formal HP exists;
- single-lane -> cross-lane confirmation;
- unconfirmed -> I-confirmed if the information becomes newly observable.

Test:
- add on upgrade;
- hold/extend on upgrade;
- avoid/reduce on downgrade or failure of confirmation, where observable.

Do not create a Monster50 HP label unless a reproducible decision-time selector
exists.

### 3. Capital replacement / opportunity-cost routing

Current portfolio mechanics can trap capital in older/weaker positions while
new high-quality signals arrive.

Test deterministic replacement policies:
- no replacement baseline;
- new STRONG candidate may replace the lowest-ranked held WEAK candidate;
- replacement only when score/I/tier gap exceeds a bounded threshold;
- partial replacement versus full replacement.

Measure displaced holdings' subsequent outcome and new candidate incremental
PnL only as diagnostics; live decisions must use decision-time rank only.

### 4. Position aging / signal decay

Test whether old positions without renewed confirmation should keep consuming
capital:
- position age;
- sessions since latest ignition;
- sessions since latest I confirmation;
- absence of follow-through.

Candidates:
- decay weight gradually;
- require renewed ignition to retain full capital;
- recycle capital from stale weak positions to fresh strong signals.

### 5. Winner extension / conditional hold

Because winner tails are large and some historical active exits reduce mean
return, test:
- baseline hold;
- extend hold only when a new strong/repeat ignition occurs after entry;
- extend hold on cross-lane confirmation;
- extend hold on I-confirmed persistence;
- trailing exit only after confirmation decays.

This must be distinct from perfect/MFE hindsight.

### 6. Weak-trade failure release

Use observable early post-entry evidence:
- D1/D3 failure mechanics;
- no-follow-through;
- weak pool + failure exit;
- relaxed Select + failure exit factorial.

Measure whether capital release creates value by funding later opportunities,
not only whether the exited trade itself would have lost.

### 7. Lane/tier capital routing

Given year-varying lane quality, test decision-time structural ranking that does
not know the year:
- native tier;
- I-confirmation;
- cross-lane resonance;
- repeat ignition strength;
- combinations such as I x tier and I x repeat ignition.

Do NOT hard-code 2025 Radar suppression. The rule must be year-agnostic.

### 8. Concentration versus breadth

Test whether equal spreading is diluting alpha:
- top-N / capped rank allocation within the currently eligible cohort;
- minimum score-gap requirements before concentration;
- adaptive breadth based on number of strong candidates, not market year.

No leverage. Stay inside global G cap.

### 9. Freshness / signal competition

When many signals arrive together:
- rank by fresh ignition versus stale carry;
- strong fresh signal versus old weak held position;
- new cross-lane confirmation versus single-lane stale holding.

This is a portfolio opportunity-cost mechanism, not a Select rule.

### 10. Re-entry after failure

After a failure exit:
- allow re-entry only on a genuinely new signal;
- compare no cooldown, short cooldown, confirmation-required re-entry;
- separate same-lane re-ignition from cross-lane/I-confirmed re-entry.

### 11. Liquidity x conviction

OBS10 is retained globally, but test whether high-conviction identities have a
different opportunity-cost profile under the same eligibility rule:
- diagnose strong candidates excluded by OBS10;
- do not change liquidity by tier unless evidence justifies a new uniform,
  decision-time rule and it remains execution-realistic.

### 12. G x capital routing (Job3-owned global interaction)

G itself may be tuned globally in Job3.
Test whether better capital ranking changes the optimal global G cap map:
- baseline allocation under alternative G;
- I/tier-ranked allocation under alternative G;
- quantify whether prior G failures were partly caused by poor capital routing.

Do not create G-state-specific downstream Alpha rules; those remain Job4.

## Data-driven candidate generator

Create a durable hypothesis registry with one row per mechanism candidate:

- hypothesis_id
- evidence_pointer
- mechanism
- owned_modules
- decision_time_inputs
- PIT_status
- target_failure_mode
- expected_effect
- falsification_test
- cheap_screen_available
- full_NAV_required
- estimated_complexity
- overlap_with_existing_test
- status

The registry should be produced automatically from the current evidence set and
updated as candidates are tested.

Required durable outputs:
- DATA/derived/job3_third_revision/autonomous_hypothesis_registry_20260922.csv
- RESULTS/JOB3_THIRD_REVISION_AUTONOMOUS_HYPOTHESIS_REGISTRY_20260922.md

## Search strategy

Do NOT brute-force the Cartesian product of every parameter.

Use staged experimental design:

Stage A — main-effect / diagnostic screening
- pool strength;
- I;
- repeat ignition;
- signal freshness;
- tier transitions;
- early failure;
- capital displacement.

Stage B — evidence-backed 2-way interactions
Priority examples, subject to data:
- I x tier;
- I x repeat ignition;
- tier x repeat ignition;
- repeat ignition x add size;
- relaxed Select x tight failure Exit;
- strength x hold extension;
- strength x add-on;
- freshness x replacement;
- I/tier ranking x top-N breadth;
- ranked allocation x global G.

Stage C — only then consider 3-way combinations if two-way evidence supports
them, e.g.:
- I x tier x repeat ignition;
- strong pool x repeat ignition x add-on;
- relaxed Select x failure Exit x capital recycling;
- I-ranked allocation x global G x repeat ignition.

A 3-way candidate must have an interpretable mechanism. Do not mine arbitrary
combinations.

## 2019 / 2024 / 2025 mechanism targets

2019:
- prioritize capital deployment, repeat ignition, ranking, replacement,
  winner-extension, and G x allocation.

2024:
- prioritize upstream quality separation, I/tier interaction, weak-trade
  release, strength-aware allocation, and G timing.

2025:
- prioritize weak-pool suppression, strong-pool concentration, cross-lane
  confirmation, repeat ignition, capital replacement, I x tier, and
  relaxed-discovery x failure-exit interaction.

The same live rule must be applied unchanged in all years.

## Stop / continuation behavior

- Continue under the existing RUNNING Job3 lock.
- Do not wait for another user suggestion before generating the next evidence-
  backed hypothesis.
- Do not create a second Job3 task.
- Do not redo completed work unless required for an interaction.
- Do not read 2026.
- Stop only at the current Job3 terminal conditions.
