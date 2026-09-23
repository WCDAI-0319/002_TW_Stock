# Job3 Third Revision — Run One Historical Rescue Priors

status: USER_AUTHORIZED_RUNNING_SCOPE_EXPANSION
task_id: JOB3-THIRD-REVISION-COUNTERFACTUAL-IDENTIFICATION-20260922
mainline_job: JOB3
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

## Purpose

Use Run One's late-stage rescue history as a research prior for the current
Job3 third revision.

This is NOT authority to copy historical outcome-selected rules or accepted
trade paths directly. It is authority to mine the mechanisms that previously
repaired weak years, then reconstruct them with current PIT-safe, year-agnostic,
decision-time logic and the current stateful NAV engine.

Do not restart Job3. Do not redo completed T1-T4, I-only, H02, H04 or completed
H03 screening. Continue from the current H03 stateful add-on NAV checkpoint.

## Historical Run One rescue chain

Relevant Run One evolution:

1. D56 — coverage sensitivity
   - restoring selected Rapid20 exclusions recovered the 2019 5259 opportunity;
   - broad no-D36 relaxation weakened the model;
   - lesson: targeted coverage recovery can help, blanket relaxation does not.

2. D58 — wide + quick / Filler20
   - wider opportunity coverage alone produced only modest improvement;
   - wider coverage + quick-loss / no-ignite handling materially improved the
     historical equal-unit result;
   - weak/filler negative median holding was reduced from about 10bd to 5bd;
   - lesson: broaden discovery only if weak/no-follow-through trades are forced
     to prove themselves quickly.

3. D62 / D63 — no-follow-through / early failure
   - 2025 losers were largely no-follow-through failures;
   - broad early release improved 2025 but released winners and was not robust
     over the full period;
   - lesson: fast failure exit is promising, but should be conditioned by
     strength / confirmation rather than applied uniformly.

4. D69 — repeated weak/addon loss-loop permission
   - repeated weak/addon pressure was restricted;
   - strong ignition was explicitly excluded from the restriction;
   - historical diagnostic result blocked losers without blocking winners;
   - lesson: repeat ignition must be interpreted by strength. Repeated strong
     confirmation and repeated weak failure are opposite states.

5. D72 — weak-repeat proof tightening
   - entry remained allowed;
   - repeat weak pressure tightened proof from D5 toward D3;
   - strong entries were not targeted;
   - lesson: weak repeated no-follow-through should shorten the proof window,
     not necessarily be pre-blocked.

6. D73 / D74 — integrated late-stage rescue
   - the late research-v2 stack combined Crash permission, repeated weak/addon
     restriction, and weak-repeat exit logic;
   - the large historical gain came primarily from preserving winners while
     selectively blocking/releasing weak losers;
   - lesson: the final mechanism was lifecycle management, not a single
     Select/Entry threshold.

## Current Job3 interpretation

Use these historical priors to guide the current evidence-driven search:

### 2019 mechanism target

Current diagnosis: upstream alpha exists, but participation / capital capture is
insufficient.

Prioritize:
- I-confirmed repeat ignition add-on;
- second versus third+ ignition attribution;
- strong-confirmed add size;
- capital replacement from stale weak holdings into fresh strong/I-confirmed
  signals;
- renewed-confirmation winner extension;
- ranked allocation / global-G interaction only after the above are identified.

Interpretation:
2019 is primarily a "strong signals were not fully captured" problem.

### 2025 mechanism target

Current diagnosis: upstream quality is weak; simple Select relaxation failed.

Prioritize:
- weak-pool / no-follow-through fast failure exit;
- repeated weak ignition => tighter proof;
- I-unconfirmed / weak candidates => shorter proof or lower capital weight;
- strong/I-confirmed candidates => retain capital / avoid premature exit;
- Relax Select/Entry x conditional Tight Failure Exit factorial;
- capital recycling after weak-trade release.

Interpretation:
2025 is primarily a "weak signals consumed too much capital for too long"
problem.

### 2024 mechanism target

Treat 2024 as a mixed quality + participation problem.

Prioritize mechanisms that already show support in 2019 or 2025:
- I / strength-aware allocation;
- weak-trade release;
- strength-aware hold extension;
- capital replacement.

Do not invent a 2024-specific live rule.

## Required strength-aware lifecycle family

The current registry must explicitly consider a lifecycle family built from:

1. candidate strength at decision time
   - native tier where formally available;
   - I-confirmation;
   - repeat ignition ordinal;
   - exact-date cross-lane confirmation only if it survives current quality
     evidence.

2. lifecycle action
   - initial size;
   - add-on;
   - hold extension;
   - proof window;
   - early failure exit;
   - capital replacement / recycling.

Minimum interpretable tests:

A. Strong / I-confirmed repeat
- NO_ADD baseline
- ADD_25
- ADD_50
- ADD_100
- diminishing add
- second-only versus second+third+ attribution

B. Weak repeated no-follow-through
- baseline proof window
- tighter D3-style proof after repeat weak pressure
- no pre-block unless justified by decision-time evidence

C. Strength x exit
- weak/unconfirmed -> tighter failure proof
- normal -> baseline
- strong/I-confirmed -> baseline or conditional winner extension

D. Strength x capital routing
- fresh strong/I-confirmed candidate versus stale weak held position
- test partial/full replacement with deterministic decision-time ranking

E. Relax discovery x conditional failure exit
- frozen Select + frozen Exit
- relaxed Select + frozen Exit
- frozen Select + conditional tight Exit
- relaxed Select + conditional tight Exit

Do not require both main effects to win independently before testing this
mechanism-motivated interaction.

## H03 immediate continuation

H03 has already screened to one surviving repeat candidate:
I-confirmed repeat ignition.

Therefore:
- do not reopen plain repeat candidates;
- do not reopen cross-lane add-on unless new evidence reverses its negative
  problem-year quality result;
- implement the stateful add-on NAV path for I-confirmed repeat only;
- enforce next-observable-open execution;
- enforce global G cap;
- enforce explicit per-code exposure ceiling;
- track add lots separately;
- reconcile forced exits / G=0 / locked exposure;
- no leverage.

Problem-year screen first, especially 2019.

Only candidates with meaningful 2019 recovery should advance to full
2017-2025 side-effect and robustness validation.

## Guardrails

- Same live logic across 2017-2025.
- No calendar-year flags.
- No future winner / future return / benchmark-leader inputs.
- No MFE/perfect-exit live decisions.
- Historical D58 accepted-path replacement logic remains non-promotable because
  it used realized outcomes.
- Historical D62/D63 same-day-close exits must be reconstructed using observable
  D1/D3 states and next-open execution.
- 2026 remains sealed.
- Job4 remains unauthorized.
- Do not stop after a rejected branch; continue autonomously through the
  remaining evidence-backed registry until the existing Job3 terminal condition
  or a genuine all-paths-exhausted blocker.


## Continuous execution mandate

The user has explicitly instructed that this RUNNING Job3 must not pause for
manual "Continue" messages at internal checkpoints.

From the current checkpoint onward:

- continue executing all currently authorized and technically possible work in
  this same RUNNING Job3 lock;
- do not return control merely because one substep, one hypothesis, one
  implementation milestone, one screen, one replay, or one report has
  completed;
- do not stop after saying "next step";
- do not require the user to re-authorize already-authorized work;
- use Run One historical rescue evidence proactively to generate and prioritize
  the next valid research path;
- if a candidate is rejected, persist the rejection and immediately continue to
  the next evidence-backed candidate;
- if a candidate passes a problem-year screen, immediately continue through the
  required stateful NAV, side-effect, and robustness gates as already
  authorized;
- continue until the existing Job3 terminal condition is reached.

A pause is allowed only for a genuine blocker that cannot be resolved from the
repo, current authorities, available data, or existing implementation paths.
Internal uncertainty, candidate rejection, implementation work, test failures
with a diagnosable cause, or the end of a single Codex turn are not user-owned
decision gates.

Current execution checkpoint:
- H02 I×tier rejected;
- H04 cross-lane add rejected;
- H03 I-confirmed repeat is the sole surviving repeat candidate;
- ignition ledger complete with second/third+ ordinal;
- per-code ceiling guard implemented and tested;
- ADD_25 second-only generated 826 add orders;
- independent add-lot accounting is the immediate unfinished implementation.

Required immediate continuation:
1. finish independent add-lot accounting;
2. integrate add lots into the stateful NAV engine;
3. verify NO_ADD exact baseline;
4. run ADD_25, ADD_50, ADD_100, DIMINISHING, and second-vs-third+ attribution
   where technically valid;
5. evaluate 2019 problem-year recovery first;
6. advance only meaningful survivors to full 2017-2025 side-effect and
   robustness validation;
7. continue into Run One-inspired strength-aware lifecycle:
   - strong / I-confirmed repeat -> add and/or conditional hold extension;
   - repeated weak / no-follow-through -> tighter proof / faster failure exit;
   - stale weak holding -> fresh strong/I-confirmed capital replacement;
   - relaxed discovery x conditional tight failure exit;
8. continue autonomous evidence mining / hypothesis generation from Run One and
   current Job3 diagnostics;
9. produce the causal matrix, integrated repair comparison, adversarial review,
   and final Job3 decision package;
10. stop only at Job3 terminal or a genuine external/all-paths-exhausted
    blocker.

Do not read 2026. Do not create a new Job. Do not restart completed work.


## Mandatory Run One transfer-validation block

This block is REQUIRED in the current Job3. It is not optional follow-up and it
must not be skipped merely because H03 repeat add-on is weak.

Purpose:
validate, on the CURRENT Job1+Job2 frozen baseline and CURRENT stateful NAV
engine, the mechanisms that Run One previously showed as effective rescue paths.

The historical Run One result is a prior, not deployable truth. Each mechanism
must be rebuilt outcome-safely with current decision-time data and next-open
execution.

### Required sequence

R1. Targeted coverage recovery
- Re-test the D56 lesson:
  targeted relaxation/restoration only, not blanket no-D36/no-filter expansion.
- Use current adjacent selectors / exact reconstructable Rapid frontier.
- Goal: determine whether selective recovery adds useful 2019 opportunities
  without broad quality dilution.

R2. Wide + conditional quick-failure
- Re-test the D58 mechanism on current model:
  broader discovery is only allowed together with quick proof/failure handling.
- Mandatory 2x2:
  frozen Select + frozen Exit
  relaxed Select + frozen Exit
  frozen Select + conditional tight failure Exit
  relaxed Select + conditional tight failure Exit.
- This is mandatory even though relaxed Select alone already failed.

R3. No-follow-through failure logic
- Rebuild D62/D63 concepts outcome-safely:
  observable D1/D3 post-entry states;
  next-open execution;
  no same-day-close fiction.
- Start with weak / unconfirmed pools rather than blanket application.
- Primary target: 2025 weak-quality / no-follow-through losses.

R4. Repeated weak / addon pressure
- Re-test D69 lesson:
  repeated weak/addon behavior is a negative permission signal;
  strong ignition must be treated separately.
- Do not copy old thresholds blindly; test bounded current equivalents.

R5. Weak-repeat proof tightening
- Re-test D72 lesson:
  allow entry, but tighten proof window after repeated weak pressure.
- Compare baseline proof window versus D3-style tightening after repeat weak
  evidence.
- Strong/I-confirmed paths are controls and must not inherit weak tightening.

R6. Integrated strength-aware lifecycle
- Combine only mechanisms that survive R1-R5:
  strong/I-confirmed -> retain/add/extend where supported;
  weak/repeated no-follow-through -> tighter proof / faster exit;
  stale weak -> fresh strong/I-confirmed capital replacement;
  current Crash/G permission remains outer risk control.
- This is the current-model analogue of the D73/D74 integrated rescue.

### Execution policy

- H03 ADD_25 weakness does NOT terminate or defer this Run One block.
- H03 may be concluded/rejected and then R1-R6 must continue automatically.
- Problem-year-first screening still applies:
  2019 for capture/participation mechanisms;
  2025 for weak/no-follow-through mechanisms;
  2024 as mixed-control.
- Only survivors advance to full 2017-2025 side-effect/robustness validation.
- Do not stop between R1-R6 unless a genuine external/all-paths-exhausted
  blocker exists.
- Persist each rejection/advance and continue immediately.
- Produce a final transfer matrix:
  historical Run One mechanism -> current reconstruction -> problem-year result
  -> full-period side effect -> disposition.

Required report:
RESULTS/JOB3_THIRD_REVISION_RUN1_TRANSFER_VALIDATION_20260923.md
