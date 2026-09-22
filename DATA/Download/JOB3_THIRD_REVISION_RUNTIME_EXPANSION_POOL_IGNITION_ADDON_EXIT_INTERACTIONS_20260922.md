# Job3 Third Revision — Runtime Expansion: Pools, Ignition, Add-on, and Exit Interactions

status: USER_AUTHORIZED_RUNNING_SCOPE_EXPANSION
task_id: JOB3-THIRD-REVISION-COUNTERFACTUAL-IDENTIFICATION-20260922
mainline_job: JOB3
uses_2026_outcomes: false

## Why this expansion exists

The user explicitly asks to broaden Job3 beyond simple one-factor threshold
tuning, especially for the unresolved 2019 and 2025 deficits.

Existing repo evidence already contains useful lineage:

- Job78 has tiered discovery: Radar -> Core -> High-Precision where evidence
  exists. Rapid20 has Radar/Core/High-Precision; Monster50 has Radar/Core and no
  formal HP tier.
- Job78 cross-lane resonance showed large M50 native-label lift when Rapid20
  co-signals occur, preserved explicitly as a future stacking hook.
- Job79 retained simple Profit/Hold/Exit baselines but did not create dynamic
  add-on/pyramid behavior.
- Job2 Block F explicitly did not add/pyramid or reallocate reduced position
  sizing.
- Run One D62/D63 retain historical early-failure-exit mechanics that can be
  reconstructed using observable post-entry prices and next-open execution.
- Current Job3 evidence has already rejected simple M50 Select relaxation by
  itself and has supported I continuous weighting as a repair target.

Therefore the following interaction families are now authorized within the SAME
RUNNING Job3 lock.

## A. Strong / normal / weak pool construction

Do not invent future-looking labels. Construct only decision-time pools from
existing, observable evidence.

Candidate pool families to test:

### A1. Native-tier pool

Use the already frozen tier semantics:
- STRONG: Rapid20 High-Precision;
- NORMAL: Core tiers;
- WEAK: Radar-only identities not simultaneously in their Core/HP child tier.

Monster50 has no formal HP tier; do not fabricate one from future outcomes.

### A2. I-confirmed pool

After the supported I-only result:
- STRONG: decision-time I-confirmed candidates;
- NORMAL: missing-I candidates remain neutral;
- WEAK: I available but not confirmed.

This is an information-confirmation pool, not a future-return label.

### A3. Cross-lane resonance pool

Use only signal-time co-occurrence that is executable at the decision date:
- same-code exact-date M50 x Rapid20 co-signal;
- where justified by timestamp semantics, bounded +/- session resonance may be
  diagnostic, but any live rule may use only information already observed by
  that decision time.

Test exact-date first. Do not use symmetric future windows in a live rule.

For each pool family, report:
- identities/trades per year;
- independent return distribution;
- funded versus unfunded share;
- portfolio contribution;
- 2019/2024/2025 and 2020-2023 control behavior.

## B. Ignition definition

Define "ignition" as a new admissible decision-time signal for a code, not merely
an unchanged held position.

At minimum distinguish:

1. FIRST_IGNITION:
   first admissible signal that opens a new position.

2. REPEAT_SAME_LANE_IGNITION:
   a later valid signal for the same code while a position is already open,
   generated independently by the same lane/tier logic.

3. CROSS_LANE_IGNITION:
   an already-held code receives a newly observable valid signal from the other
   lane/tier family.

4. STRONG_IGNITION:
   an ignition that is simultaneously in a pre-defined STRONG pool from A1/A2/A3.

Avoid double counting duplicate rows describing the same economic signal.
Materialize a signal-event ledger with exact decision timestamp, lane/tier,
I-state, current holding state, current code exposure, and G state/cap.

## C. Repeated ignition / add-on tests

Existing Job2 sizing did NOT test add-on/pyramiding. Test it now as a separate
capital-deployment family.

Baseline:
- NO_ADD: current frozen behavior.

Bounded add-on candidates:
- ADD_25: add 25% of the original/base position notional on a valid repeat ignition;
- ADD_50;
- ADD_100.

All add-ons must:
- execute no earlier than the next observable open;
- remain inside current global G cap;
- remain long-only, no leverage;
- respect an explicit total per-code exposure ceiling;
- not add merely because price rose; a new admissible signal is required.

Test at least these variants:

C1. ANY_REPEAT_ADD:
- any valid repeat ignition can add.

C2. STRONG_ONLY_ADD:
- add only if the new ignition belongs to a STRONG pool.

C3. CROSS_LANE_CONFIRM_ADD:
- add only when an independent second lane confirms the already-held code.

C4. I_CONFIRM_REPEAT_ADD:
- add only when repeat ignition is I-confirmed.

C5. DIMINISHING_REPEAT_ADD:
- second ignition adds more than third+ ignition; e.g. bounded descending
  fractions, not escalating leverage.

For each, report:
- number of add events by year;
- incremental notional;
- incremental PnL attributable to add-on lots;
- effect on year-end wealth and formal 0050 excess;
- MDD, concentration, turnover, forced exits, locked exposure;
- whether benefit persists outside 2019/2025.

## D. Strong ignition gets larger add-on

The user explicitly asks whether stronger ignition deserves larger capital.

Test relative schedules, not a single hand-picked point. Example bounded
families:

- WEAK/NORMAL/STRONG = 0 / 0.25 / 0.50 base-position add;
- 0 / 0.50 / 1.00;
- 0.25 / 0.50 / 1.00.

Where the STRONG label comes from A1/A2/A3 only.

Also test:
- same add fraction for all strengths as control;
- strong-only add as the simplest control.

Reject if performance is driven by one year or one code cluster.

## E. Relaxed Select/Entry x tighter failure Exit factorial

This interaction MUST be tested even if Select relaxation alone loses.

Use a 2x2 factorial where feasible:

1. frozen Select + frozen Exit;
2. relaxed Select/Entry + frozen Exit;
3. frozen Select + tighter failure Exit;
4. relaxed Select/Entry + tighter failure Exit.

This directly identifies whether broad discovery only works when weak
follow-through is cut faster.

### E1. Select/Entry relax candidates

Use existing adjacent/frontier lineage first:
- M50 B_RELAX_W0.5_S3.50;
- Rapid20 historical admissible R7/R8 restoration or other exact adjacent
  decision-time frontier only if reconstructable without outcome leakage.

Do not use no-D36 or other historical outcome-selected composite rules unless
their mechanics can be re-established as clean PIT-safe candidates.

### E2. Tight failure Exit candidates

Use observable, next-open executable versions of historical D62/D63-style
failure logic first:

- D1 close below entry open -> exit next open;
- D3 MFE / close / MAE failure tests where the required observation is available;
- small bounded variants around these mechanics.

No same-day-close fictional execution.

The purpose is not "always exit sooner"; it is to test whether low-quality,
non-follow-through trades can be released while preserving true winners.

### E3. Strong/weak pool x Exit

Also test pool-conditioned Exit that is conditioned on candidate strength,
NOT on G state:

- WEAK pool: tighter failure exit;
- NORMAL: baseline or medium;
- STRONG: baseline/longer hold where justified.

This is Job3-owned candidate-strength specialization. It is not Job4's
G-conditioned Alpha specialization.

## F. Re-ignition after exit

Separate from add-on while still holding.

Test whether a code that was exited for failure can re-enter on a genuinely new
later ignition:

- baseline re-entry semantics;
- short cool-down versus no arbitrary cool-down;
- require new independent signal;
- optionally require I-confirmation / strong-pool status.

Do not reuse the previously rejected G-cap delayed re-risk mechanism; this is
code/signal re-entry, not G re-entry.

## G. Factorial / causal accounting

Do not treat "component must win alone" as a universal prerequisite for
interaction testing.

For specifically motivated interactions, use factorial attribution:

- Relaxed Select x tighter Exit;
- I x M/Allocation;
- Strong pool x Add-on;
- Repeat ignition x Add-on size;
- Cross-lane confirmation x Add-on;
- Pool strength x Exit.

A component may be neutral alone but valuable in interaction. Require the
factorial to show the interaction term clearly.

Avoid shotgun combinatorial search:
- use small mechanism-based grids;
- keep parameter neighborhoods;
- record rejected branches;
- no year-specific tuning.

## H. 2019 / 2025 priority diagnostics

### 2019
Specifically test whether the large participation deficit is recoverable through:
- repeated ignition/add-on;
- cross-lane confirmation add;
- I x M allocation;
- strong-pool larger add;
- relaxed entry + failure-exit interaction.

Quantify how much of the formal benchmark gap each mechanism can directly recover.

### 2025
Specifically test whether weak upstream quality is better handled by:
- strong/weak pools;
- I-confirmed weighting;
- tighter weak-pool failure exit;
- strong-only repeat ignition add;
- cross-lane confirmation;
- relax-select + tight-exit factorial.

Do not assume "more trades" is the answer; B_RELAX alone is already rejected.

### 2024
Carry the same mechanisms through 2024 as a third losing-year control, especially:
- I / strong pool;
- pool-conditioned exit;
- capital concentration into higher-quality candidates.

## I. Validation / promotion standard

Every serious candidate or combined path must report:
- 2017-2025 YEARLY_RESET;
- formal 0050 Total Return annual excess;
- 2019 / 2024 / 2025 delta;
- 2020 / 2021 / 2022 / 2023 controls;
- mean year-end value / profit_sum;
- mean and worst MDD;
- utilization / idle cash;
- turnover;
- per-code concentration;
- add-on event count / repeat ignition count;
- lane/tier/pool contribution;
- PIT status;
- parameter-neighborhood stability;
- focal-year exclusion / leave-one-year-out robustness;
- complexity-adjusted benefit.

Do not promote an interaction merely because it rescues one losing year.

## J. Required outputs

Add durable evidence under:
- DATA/derived/job3_third_revision/pool_ignition_addon_20260922/
- DATA/derived/job3_third_revision/relax_tightexit_factorial_20260922/

Add reports:
- RESULTS/JOB3_THIRD_REVISION_POOL_STRENGTH_COUNTERFACTUAL_20260922.md
- RESULTS/JOB3_THIRD_REVISION_REPEAT_IGNITION_ADDON_20260922.md
- RESULTS/JOB3_THIRD_REVISION_RELAX_TIGHT_EXIT_FACTORIAL_20260922.md

These should feed the existing final causal identification matrix and final
decision package.

## Runtime behavior

- Continue under the existing RUNNING Job3 lock.
- Do not create a second task.
- Do not invalidate completed T1-T4 or I-only work.
- Integrate at the next safe checkpoint.
- Do not read 2026.
