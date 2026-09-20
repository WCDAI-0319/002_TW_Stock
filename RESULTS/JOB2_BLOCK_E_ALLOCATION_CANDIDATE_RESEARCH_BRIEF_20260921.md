# Job2 Block E — PIT-safe Allocation/M candidate research brief

Status: `AUTHORIZED_RESEARCH_IN_PROGRESS`

## Problem

The former Block E stop condition incorrectly treated the archived D79
diagnostic input set as a canonical Allocation/M prerequisite.  The Allocation
Module Version identifies D79 as `IMPLEMENTED_NON_CANONICAL_DIAGNOSTIC`; the
active dispatch therefore authorizes a new allocation-candidate path.

## Attribution and scope

- Primary: the frozen Job1 ledger has decision-time `lane`, `tier`,
  `selector_id`, `signal_date`, and entry/exit identity, but does not carry the
  legacy D79 semantic/memory inputs.
- Secondary: valid G is an outer exposure cap, not a candidate-ranking input.
- Interaction: a causal memory feature may read only losses from trades whose
  frozen exit was strictly before the current signal decision.
- Frozen: Job1 Select/Entry/Profit/Exit, `COMPOSITION_027`,
  `LIGHT_SWITCH_015`, G cap mapping, Crash/Recovery promotion state, source
  truth, and 2026.

## Hypothesis and success criteria

Compare equal scoring, frozen-tier-only scoring, and frozen-tier plus strict
closed-loss memory.  Evaluate only a daily-cohort normalized, G-capped
YEARLY_RESET allocation proxy: each date's eligible candidates share that
date's already-valid G cap by M score.  This is Allocation evidence, not
Sizing, cash, overlap, or executable portfolio NAV.

Advance a Candidate only if it is a clear robust YEARLY_RESET winner over the
equal-score baseline, with retained parameter neighborhood and downside,
utilization, idle-capital, turnover, and causal-feature diagnostics.  The
subsequent Sizing and Portfolio blocks own executable capital and NAV.

## PIT limits

All candidate tier identities are frozen Job1 signal-time fields.  Memory is
strictly `(prior negative realized return, prior exit_date < current
signal_date, and exit_date within 60 calendar days)`.  No open trade, future
exit, 2026 row, D79 inferred label, alpha change, or G input is permitted.
