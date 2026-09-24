# Job3 Rescue — repeat-signal stacking / strong-signal add delta

status: USER_AUTHORIZED_IN_SCOPE_DELTA
task_id: JOB3-RESCUE-ENVELOPE-ARCHITECTURE-20260924
mainline_job: JOB3
execution_scope: SAME_EXISTING_ROADMAP_JOB_RUNNING_LOCK
uses_2026_outcomes: false

## User clarification

The user explicitly authorizes same-code overlapping/repeat signals to be treated
as additional strength evidence and, when capital/capacity permits, as add-lot
opportunities.

Therefore R0 reachable-envelope and subsequent rescue research MUST NOT reject
all overlapping identities merely because they overlap in calendar time.

The correct distinction is:

1. PROHIBITED accounting shortcut:
   treating each overlapping identity as if it owns an independent full
   NT$1,000,000 portfolio / duplicate capital base.

2. AUTHORIZED stateful stacking:
   repeated/overlapping signals on the SAME code may create additional lots or
   increase target weight when:
   - the repeat signal is observable at decision time;
   - the code is already held or becomes held;
   - the next add executes no earlier than the next observable tradable open;
   - actual cash and published global G cap remain binding;
   - per-code concentration ceiling remains binding;
   - every add lot is separately auditable;
   - no leverage is introduced.

## R0 reachable-envelope correction

The stateful capital-constrained oracle ladder must include BOTH:

A. non-stacking control:
- first/active identity only per code while held;
- no duplicate capital;
- normal cash/G/per-code constraints.

B. same-code stacking oracle:
- repeated/overlapping same-code identities may add capital at observable signal
  boundaries;
- hindsight may choose whether/which authorized repeat signals receive adds,
  but only as an oracle diagnostic;
- capital is debited from the same portfolio cash balance;
- total code exposure cannot exceed the declared per-code ceiling;
- total portfolio exposure cannot exceed G cap;
- all lots retain independent entry timestamps and lifecycle accounting.

Report the delta between A and B separately for 2019, 2024, 2025.

This answers:
- how much of the reachable envelope comes from leader identification alone;
- how much comes from pyramiding/stacking repeated strong signals;
- whether the current architecture underutilizes repeated confirmation.

## Promotable research implication

Develop PIT-safe repeat-strength / add-lot candidates using decision-time-only
signals. Candidate features may include:
- repeat ignition count within bounded session windows;
- cross-lane confirmation count;
- persistence of RS / breakout / volume / revenue confirmation;
- rising AlphaScore / ConvictionScore;
- renewed signal after pullback/re-entry;
- same-code signal density.

Do NOT use future MFE, future return, eventual winner status, or hindsight labels
inside a live candidate.

At minimum test:
- ADD_ON_SECOND_CONFIRMATION;
- ADD_ON_NTH_REPEAT within bounded window;
- ADD_PROPORTIONAL_TO_CONVICTION_DELTA;
- ADD_ONLY_WHEN_NEW_SIGNAL_STRENGTH_EXCEEDS_EXISTING_POSITION_STRENGTH;
- add + replacement interaction under fixed global G cap.

## Capital/accounting invariants

Every stacking test must preserve:
- one shared portfolio cash balance;
- no leverage;
- global G cap;
- per-code cap;
- stateful NAV;
- lot-level entry/exit;
- next-observable-open execution;
- no double counting of the same capital.

## Continue behavior

This is an in-scope delta for the existing RUNNING Job3 Rescue lock.
Do not preflight a new task.
Resume from current checkpoint and incorporate this stacking branch into R0,
the 2025 leader-capture funnel, and subsequent rescue-candidate development.

Do not stop after computing the oracle delta; continue to executable PIT-safe
stacking candidates and full-stack validation.
