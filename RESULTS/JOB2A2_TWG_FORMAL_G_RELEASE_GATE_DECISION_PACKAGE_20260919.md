# JOB2A2 TW-G Formal G Release Gate Decision Package

Status: `JOB2A2_G_RELEASE_GATE_AWAITING_USER_DECISION`
Task ID: `JOB2A2-TWG-FORMAL-G-RELEASE-GATE-DECISION-PACKAGE-20260919`

## Decision requested

Select **one** candidate release contract below (or return one with precise
edits).  Selection is the required user authority to create a canonical formal
Job2 TW-G release predicate.  This package is not that predicate: it makes no
MODEL/DATA trust mutation, does not promote a source, and does not authorize
Job2 Blocks B-G.

**Recommended decision: Candidate B, Balanced Engine-Aligned.**  It preserves
the frozen engine's 40%/60% coverage semantics without treating the existing
research-MVP targets as a release rule, retains P5/P7 as mandatory long-run
breadth evidence, and fails closed until their historical source/PIT gap is
closed.  It deliberately does not choose the option with the most simulated
rows.

## Non-formal simulation boundary

Every number below is **AVAILABILITY-ONLY / NON-FORMAL /
NOT-PIT-CERTIFICATION / NOT-PERFORMANCE**.  It uses only the 2,194 decision
dates in the existing 2017-2025 research coverage panel, integrity valid
interval evidence, and the failure/NA evidence.  It uses no G state, alpha,
returns, PnL, future label, trade/NAV, or 2026 field.

The simulation asks: *if the exact already-present research observations later
became historically admissible, what is the shape of availability under a
candidate contract?*  It does not assert that this will happen.  Today, all
69/69 dependencies are `HISTORICAL_FAIL`; therefore **current formal readiness
is 0 rows for every candidate**.  No formal ledger was built.

Source evidence: the deterministic research ledger/replay and its
`date_pool_coverage.csv`, `coverage_summary_by_pool_year.csv`, and
`failure_na_ledger.csv` in
`DATA/derived/tw_g_job1/historical_daily_foundation_twg3_20260913/`; the
integrity manifest; JOB83R reconciliation; and the JOB2A 69-sensor snapshot.
The frozen ledger has 2,194 rows and a deterministic replay match.  JOB83R and
JOB2A reconcile 34 `COMPLETE`, 1 `PARTIAL`, and 34 `PENDING` research-integrity
records with 69 `HISTORICAL_FAIL` records and zero formal contributors.

### Shared pseudo-contract vocabulary

```text
ADMISSIBLE(sensor, date) := historical_status in
  {HISTORICAL_VERIFIED, HISTORICAL_VERIFIED_RECONSTRUCTION}
  AND the approved source/PIT evidence covers date

UNAVAILABLE(sensor, date) := NOT ADMISSIBLE(sensor, date)
  -> NA; never zero, a favourable fill, or a substitute.

COV(Pi, date) := valid original-weight coverage of the frozen pool after NA.
GLOBAL(date) := SUM_i(pool_budget_i * COV(Pi, date)) / 100
CORE(date) := (25*COV(P1,date)+15*COV(P2,date)+20*COV(P3,date)) / 60

Any failed predicate => row is NOT_RELEASED.  A later loss of admissible
coverage cannot make a row or interval more ready (monotonic fail-closed).
```

`HISTORICAL_FAIL`, every forward-only input, and any not-yet-admissible
reconstruction are always `UNAVAILABLE`.  The engine's frozen CoverageFactor
is not itself a release predicate; Candidate B is the only candidate that
deliberately mirrors its 40%/60% boundary as a policy choice.

## Candidate A — strict broad-pool gate

```text
ROW_A(date) := each P1..P7 has COV >= 60%
               AND GLOBAL(date) >= 60%
               AND each core P1/P2/P3 has COV >= 60%.

INTERVAL_A := every trading row in the requested 2017-2025 interval satisfies
              ROW_A.  40-59% in any pool is NOT_READY, not degraded-ready.

2017_A := no source-unavailability waiver.  Frozen mathematical warm-up rows
          are explicitly WARMUP_NA, but still mean that a complete-2017
          interval cannot be released under this option.

P5/P7_A := hard row blockers: each must be >=60% on every released row.

READY_FOR_USER_FREEZE_DECISION_A := all contributing inputs are ADMISSIBLE;
  every requested row satisfies ROW_A; all non-mathematical 2017 gaps are
  closed; every complete calendar year has 100% ROW_A; and the final
  source/PIT and deterministic replay audit passes.
```

This is a full-breadth certification philosophy.  It has the strongest
protection against sparse-data confidence, but its literal 2017 completeness
condition makes frozen warm-up an intentional hard historical obstacle.

## Candidate B — balanced engine-aligned gate (recommended)

```text
ROW_B(date) := COV(P1) >= 40%
               AND COV(P2), COV(P3), COV(P4) >= 60%
               AND COV(P6) >= 40%
               AND GLOBAL(date) >= 40%.

40-59% := admissible only for P1/P6 and GLOBAL, recorded as degraded
          information; >=60% is full coverage.  P2/P3/P4 remain >=60%.

P5/P7_B := NA is permitted for a row, but a complete calendar year is not
  interval-released unless EACH of P5 and P7 has COV >=40% on >=60% of that
  year's trading rows.  Thus neither pool silently disappears from the
  long-run architecture.

2017_B := mathematical warm-up is WARMUP_NA and is excluded only from the
  first 252-trading-row stabilization interval; source-unavailable rows are
  not waived.  A requested interval must begin after stabilization and retain
  every ROW_B predicate.

INTERVAL_B := at least 252 contiguous trading rows, every row satisfying
  ROW_B, followed by complete calendar years satisfying P5/P7_B.

READY_FOR_USER_FREEZE_DECISION_B := all row contributors are ADMISSIBLE;
  a 252-row INTERVAL_B exists; each included complete year satisfies P5/P7_B;
  2017 warm-up and every remaining 2017 source gap are separately documented;
  and deterministic replay plus final source/PIT audit pass.
```

Candidate B matches the frozen engine's distinction between 40-59% degraded
information and >=60% full coverage, while declining to infer a release rule
from it.  Its price is explicit: the current P5/P7 absence prevents a final
historical release even though the core/supporting row shape becomes usable in
late 2022.

## Candidate C — core-first, degraded-information gate

```text
ROW_C(date) := COV(P1), COV(P2), COV(P3) >= 40%
               AND CORE(date) >= 60%
               AND GLOBAL(date) >= 40%
               AND (COV(P4) >= 40% OR COV(P6) >= 40%).

40-59% := explicitly DEGRADED_INFORMATION, never a favourable substitute;
          >=60% is full information.  This label is external release metadata,
          not a new frozen G state, formula, threshold, cap, or weight.

P5/P7_C := both may be NA for an initial 252-row core certificate.  To extend
  that certificate beyond two complete calendar years, at least one of P5/P7
  must have COV >=40% on >=60% of rows in each extension year; the absent pool
  stays explicitly NA and is reported.  No P5/P7 evidence means no extension.

2017_C := same WARMUP_NA handling as Candidate B.  It cannot turn unavailable
  2017 data into a released row.

INTERVAL_C := at least 252 contiguous ROW_C rows.  A certificate expires after
  two complete calendar years unless the P5/P7_C extension condition holds.

READY_FOR_USER_FREEZE_DECISION_C := all row contributors are ADMISSIBLE;
  INTERVAL_C exists; 2017 warm-up/source gaps are documented; any interval
  longer than two full years satisfies P5/P7_C; and deterministic replay plus
  final source/PIT audit pass.
```

Candidate C minimizes immediate unavailability, but permits Job2 use on a
core-led information set.  Its greatest risk is false confidence: P5/P7 can
remain absent for the initial certificate, and P6 can be substituted by P4.
That is a material departure from the intended broad P1-P7 architecture,
although it does not alter the frozen engine.

## Availability-only results

The row predicates were evaluated strictly from `date_pool_coverage.csv`:
the formulas above, frozen budgets `25/15/20/12/12/8/8`, and no other field.
The accompanying CSV records every candidate/year count.

| Candidate | Structurally ready rows / 2,194 | First simulated row | Longest unavailable run | P1/P2/P3 predicate failures | P5/P7 consequence |
| --- | ---: | --- | --- | --- | --- |
| A strict broad | 0 / 2,194 (0.00%) | none | 2,194 rows (2017-01-03–2025-12-31) | 2,194 / 317 / 270 below 60% | both zero coverage; each hard-blocks every row |
| B balanced | 781 / 2,194 (35.60%) row-shape only | 2022-10-13 | 1,413 rows (2017-01-03–2022-10-12) | P1 <40%: 471; P2 <60%: 317; P3 <60%: 270 | 0 rows >=40% in either pool; no complete year can be interval-released |
| C core-first | 1,700 / 2,194 (77.48%) | 2019-01-03 | 494 rows (2017-01-03–2019-01-02) | P1 <40%: 471; P2 <40%: 249; P3 <40%: 252 | initial 252-row certificate is possible in shape only; every >2-year extension fails |

Per-year structural readiness is: A `0` every year; B `57/246` in 2022 then
`239/239`, `242/242`, `243/243` in 2023-2025; C `241/242` in 2019 then all
rows in 2020-2025.  Both B and C have zero rows in 2017-2018.  These are not
formal row counts: the historical trust condition makes each actual count zero.

Relevant pool facts explain the result: P1 is >=40% on 1,723 rows but never
reaches 60%; P2 is >=60% on 1,877 rows; P3 is >=60% on 1,924; P4 is >=60% on
1,925; P6 is >=40% on 781; P5/P7 are >=40% on 0.  All-pool weighted `GLOBAL`
ranges from 10.60% to 60.10%; the apparent maximum must not be confused with
formal readiness.

### 2017 interpretation

The simulation separates three causes.  Frozen percentile mathematics impose
minimum history (daily 252, weekly 52, monthly 24, quarterly 16, with the
frozen expanding warm-up); those rows are WARMUP_NA and cannot be manufactured
by a release predicate.  Independent source-valid intervals also leave P1/P2/
P3/P4 below their candidate thresholds in 2017.  Finally, each candidate adds
its policy condition: A rejects every 40-59% row; B waits for P6 and requires
P5/P7 yearly breadth; C permits a core-led interval only after 2019.

No candidate calls 2017 formally usable.  A makes complete 2017 an intentional
hard release requirement; B/C require a documented warm-up boundary but do not
waive non-mathematical source gaps.

## Source/PIT priorities if selected

All listed dependencies remain `HISTORICAL_FAIL` today; the lists are
priorities for a later authorized source/PIT closure, not acquisition work in
this task.

| Candidate | Highest-priority blocker set | Why it is first |
| --- | --- | --- |
| A | all 69: P1 (16), P2 (7), P3 (10), P4 (9), P5 (9), P6 (8), P7 (10) | every pool must be >=60% on every row; P5/P7 alone make current availability zero, while P1 never reaches 60% even in research coverage |
| B | P5.1-P5.9 (9) and P7.1-P7.10 (10); then the 34 research-complete row contributors: P1.1-P1.6/P1.16 (7), P2.1-P2.7 (7), P3.1-P3.7/P3.10 (8), P4.1-P4.4a/P4.5-P4.8 (8), P6.2/P6.4/P6.5/P6.7 (4) | P5/P7 annual breadth is the final interval blocker; the 34 contributors must also cross historical trust before the simulated 781-row shape can be formal |
| C | the 30 immediate core/support contributors: P1.1-P1.6/P1.16 (7), P2.1-P2.7 (7), P3.1-P3.7/P3.10 (8), P4.1-P4.4a/P4.5-P4.8 (8); then P5.1-P5.9 and P7.1-P7.10 for any extension | these establish the simulated initial 252-row core interval; P5/P7 remain the explicit long-run breadth expiry condition |

For B and C, P1's research coverage tops out at 56%, so moving to full 60%
core coverage would additionally require later authorized source/PIT closure of
at least 1.0 pool-weight beyond the currently observed P1 panel.  For A, P6's
research maximum is 50%, so it also needs at least 0.8 pool-weight beyond the
observed panel, aside from the zero-covered P5/P7 pools.  These are coverage
arithmetic observations, not a proposed sensor substitution or source plan.

## Trade-offs and unresolved risks

| Dimension | A strict broad | B balanced | C core-first |
| --- | --- | --- | --- |
| Fidelity to P1-P7 architecture | highest | high; P5/P7 govern long-run release | lower during initial certificate |
| Missing-data robustness | lowest availability, strongest exclusion | bounded degradation with explicit breadth closure | highest availability, greatest sparse-information risk |
| Auditability | simple but impractically absolute | explicit row/year/interval predicates | explicit but expiry/extension adds operational burden |
| Current historical feasibility shape | none | post-2022 row shape only; zero final release | post-2019 core shape only; zero actual formal release |
| Hard-to-source dependence | all pools on every row | P5/P7 are the decisive annual closure | P5/P7 deferred, creating governance risk |
| Risk of unusably strict gate | very high | controlled | low |
| Risk of false confidence | lowest | controlled by core and P5/P7 checks | highest |

Unresolved user choices that this package makes explicit rather than silently
settling are: whether 2017 must be fully released or may begin after documented
mathematical warm-up; whether P5/P7 are annual hard requirements or a
time-limited extension condition; and whether P1's 40-59% coverage can ever be
an admissible degraded core state.  Candidate B is recommended only if the
project objective is to preserve broad systemic-risk coverage while allowing a
principled, auditable warm-up boundary.

## Verification and invariant result

The simulation was deterministic from the frozen coverage rows; rerunning the
same predicates yields the counts in
`DATA/derived/job2_g_gate/job2a2_gate_decision_20260919/gate_feasibility_comparison.csv`.
It contains no 2026, alpha, PnL, return, trade, or future-derived column.

No G formula, threshold, weight, cap, sensor semantic, state taxonomy,
percentile window, Recovery rule, Module Version, or DATA trust state changed.
The current project gate remains `JOB2_G_GATE_BLOCKED`.  This task ends at
`JOB2A2_G_RELEASE_GATE_AWAITING_USER_DECISION`.
