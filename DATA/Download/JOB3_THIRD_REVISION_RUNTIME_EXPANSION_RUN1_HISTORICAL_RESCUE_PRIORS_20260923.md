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
