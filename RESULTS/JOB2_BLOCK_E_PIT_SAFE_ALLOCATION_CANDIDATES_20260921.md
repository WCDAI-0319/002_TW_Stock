# Job2 Block E — PIT-safe Allocation/M candidates

Status: `COMPLETE__EQUAL_SCORE_BASELINE_SELECTED__NOT_LIFECYCLE_FREEZE`

Basis: `YEARLY_RESET_DAILY_COHORT_NORMALIZED_ALLOCATION_PROXY__NOT_PORTFOLIO_NAV`

## Candidate boundary

This replaces the incorrect D79-as-prerequisite boundary.  D79 remains
`IMPLEMENTED_NON_CANONICAL_DIAGNOSTIC`; it is retained as a strong-prior
reference but is not required for Allocation/M Candidate research.

All candidates use frozen Job1 `lane`, `tier`, `selector_id`, and signal-time
identity. `COMPOSITION_027` is locked and `LIGHT_SWITCH_015` supplies only
the outer G cap. Crash and Recovery have no promoted Allocation modifier, so
they do not expand exposure or add a ranking field.  Job1 rules, G cap mapping,
source/PIT truth, and 2026 are unchanged.

Each signal-day cohort shares its already-valid G cap by positive M score.  A
calendar year starts at NT$1,000,000 and assigns one equal daily notional to
each signal day. This measures allocation distribution under the same daily
opportunity set; it does **not** model cash availability, overlapping holdings,
sizing, fills, fees, or executable NAV. Those are owned by Blocks F/G.

## Candidate sweep and PIT rule

The deterministic sweep evaluates 293 candidates:

- 1 `EQUAL_SCORE_BASELINE` with M=1 for every eligible frozen identity;
- 256 `FROZEN_TIER_PRIORITY` candidates with bounded positive relative scores
  for Monster50 Radar/Core and Rapid20 Radar/Core/High Precision;
- 36 `TIER_PLUS_CAUSAL_MEMORY` variants over the best tier parents, with
  penalties 0.10, 0.25, or 0.40.

The memory count is a new Job2 feature, never a reconstructed D79 field:
for a code and current signal date, it counts only negative frozen trades whose
`exit_date < signal_date` and whose exit was within 60 calendar days.  It is
strictly prior and has explicit `available_at` semantics.  175,694 frozen rows
had a non-zero count; no open or later exit was used.

## Selection

`EQUAL_SCORE_BASELINE` is the selected Allocation/M Candidate.  Its mean
YEARLY_RESET year-end value is NT$1,020,030.80, mean yearly return 2.0031%,
worst yearly return -3.2171%, and worst daily-cohort proxy MDD -3.8564%.

The initial broad sweep found four formally Pareto-dominant tier tilts, but the
best robust-rank candidate improved mean year-end value by only about NT$33.
That is not a material plateau.  The final deterministic selection therefore
requires at least NT$1,000 (0.1% of initial capital) mean year-end improvement
while not worsening worst annual return or MDD. No non-baseline candidate meets
that bar. The highest-return tier tilt (`FROZEN_TIER_PRIORITY_033`) increases
mean year-end value by about NT$894 but worsens MDD, so it is retained as a
rejected alternative rather than silently promoted. Causal-memory variants do
not produce a robust improvement.

The candidate definition is intentionally simple: neutral, equal positive M
inside each daily cohort, and G as the outer cap. It is a valid, PIT-safe
allocation baseline and does not infer legacy Strong/Weak labels.

## Evidence

`DATA/derived/job2_block_e/allocation_candidates_20260921_v3/` contains the
candidate controls, all yearly-reset rows, full metrics, selected signal ledger,
the regenerated `LIGHT_SWITCH_015` G replay, and source hashes. The evaluator
is `CODE/research/optimize_job2_block_e_allocation.py`; focused tests verify
strictly-prior closed-loss memory, G-cap cohort conservation, and rejection of
tiny Pareto improvements.

Next: Block F may test Sizing over this fixed equal-M Allocation Candidate;
Block G alone may turn it into an executable daily NAV.
