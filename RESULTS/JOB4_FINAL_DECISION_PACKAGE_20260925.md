# Job4 Final Decision Package — G-conditioned recursive optimization

Task: `JOB4-G-CONDITIONED-RECURSIVE-OPTIMIZATION-20260925`
Terminal dispatch status: `COMPLETE`
Disposition: `JOB4_COMPLETE__NO_ROBUST_IMPROVEMENT__BASELINE_RETAINED`

## Decision

Retain the frozen Job2 `OBSERVABLE_10D` composition.  No Job4 Candidate is
recommended for Freeze or adoption.  This is a bounded, evidence-backed
negative decision, not an exhaustive impossibility claim.  No Freeze, Job5,
source-policy change, G-engine change, or 2026 strategy outcome access was
performed.

## Foundation and scope

The task used the frozen identities, G ledger, shared-cash stateful engine,
first-tradable-open treatment, `YEARLY_RESET` accounting and 2017--2025
interval.  `JOB4_NOOP` exactly reproduced the frozen replay.  State support
was predeclared as at least 30 unique decision dates and 100 unique codes;
all four states met it (GREEN 300/1,923; YELLOW 937/1,963; ORANGE 323/1,928;
RED 109/1,693).  RED remained zero-cap and no candidate expanded risk as G
deteriorated.  See `DATA/derived/job4_20260925/PREDECLARATION.md`,
`state_support.csv`, `artifact_manifest.csv`, and `ARCHITECTURE_REVIEW.md`.

Formal 0050 total-return parity is not available on the frozen strategy's
price/corporate-action/dividend basis.  Therefore this package makes no
formal 0050 outperformance claim; any legacy comparison is qualified and
diagnostic.

## Round 1 and Round 2 results

All candidate families used a no-op/frozen reference and matched GLOBAL use
where applicable.  Allocation's strongest conditional ret20 cell gained
2.251741pp versus frozen, but its GLOBAL control gained 4.136596pp
(conditioning premium -1.884855pp).  Conditional Select was +2.317344pp
versus frozen versus GLOBAL +7.649482pp (premium -5.332138pp).  Conditional
five-session lifecycle extension was +1.035693pp versus GLOBAL +2.157030pp
(premium -1.121337pp).  One- and two-session re-entry confirmation were
-2.487088pp and -3.754924pp.  Add/Reduce yielded no funded `ADD_ENTRY` under
shared-cash/cap constraints and a 0.0pp conditional NAV effect.

The only preliminary survivor was a simple Entry rule:
`JOB4_GCOND_ENTRY_DELAY1` delays Yellow-state entries one extra
code-observable open, while preserving original signal-time G cap and exit.
Its mean effect was +4.487988pp versus frozen; its matched GLOBAL delay was
-0.684094pp, for +5.172082pp matched conditioning premium.  The bounded
neighbour, delaying Yellow+Orange instead, had -0.379109pp premium and was
rejected.  Full entries are in `candidate_registry.csv`,
`rejection_ledger.csv`, `round1_entry_causal.csv`, and
`round1_entry_neighbourhood.csv`.

Round 2 was correctly not fabricated: there was no second independently
robust survivor and no predeclared interaction-only hypothesis.  The
four-cell interaction was therefore `SKIPPED_SINGLE_SURVIVOR`, documented in
`ROUND2_SKIPPED_SINGLE_SURVIVOR.md`.

## Round 3 validation of the sole survivor

The candidate was fixed before validation; validation did not create a new
alpha family.  Annual effect versus frozen was negative in 2018 (-4.5594pp),
2019 (-4.9194pp), 2022 (-1.5893pp), and 2024 (-2.3219pp), and positive in
2020 (+34.6103pp), 2021 (+5.6395pp), 2023 (+6.1285pp), and 2025 (+7.4037pp).
Thus it is positive in only four of eight invested years and its mean is
materially concentrated in 2020.  In its matched comparison, premium was
negative in 2019, 2021, 2022 and 2024.

Leave-one-year-out matched premium stays positive but is weak when 2020 is
removed (+0.4553pp).  Excluding each target year does not reverse the mean:
exclude 2019 +6.2985pp, 2024 +5.9009pp, 2025 +4.6920pp.  These are
reuse-aware diagnostics, not independent out-of-sample selection evidence.
The expanding chronology also contains negative validation premiums in 2021,
2022 and 2024.  The adjacent G-scope failure and these mixed yearly outcomes
mean this simple exact scope is not sufficiently stable for a Freeze
recommendation.

Execution remains realizable on the observed replay: all annual cap invariants
pass with zero cap-shortfall sessions.  Utilization is lower than frozen in
every invested year, while MDD is worse in 2021, 2022, 2024 and 2025 (notably
+4.3578pp in 2025).  Turnover can rise materially (2020 +NT$7.015m).
10/20bp turnover-cost proxies are retained only as labeled diagnostics, not a
source-backed brokerage model.  See `validation_yearly.csv`,
`validation_leave_one_year_out.csv`, `validation_expanding_chronology.csv`,
`validation_target_exclusion.csv`, `validation_risk_delta.csv`,
`validation_execution.csv`, and `validation_cost_sensitivity.csv`.

## Tested versus untested paths

Tested: foundation/no-op, G-state support, allocation/ranking, select,
one-extra-open entry timing, winner lifecycle, Add/Reduce, re-entry,
shared-cash/cap execution, the bounded Yellow+Orange neighbour, Round-2
eligibility, and reuse-aware Round-3 validation.

Not tested: a new Crash/Recovery permission rule (no new exact PIT-qualified
path was available and no proxy was allowed), parameter grids beyond the
predeclared local neighbourhood, interactions without two standalone
survivors, and any 2026 evaluation.  Leader-capital attribution was not a
selection input or a validated Job4 output; it is not represented as evidence
here.  These exclusions mean that this finite Job4 decision is not an
exhaustive proof about every conceivable downstream architecture.

## User decision boundary

The canonical frozen baseline remains current.  The user alone may authorize
a later Freeze, a new Job, changed source/trust policy, or use of 2026
outcomes.  This Job does not request or perform any of those actions.
