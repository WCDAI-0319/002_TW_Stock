# Round 1 Add/Reduce decision

The existing second-confirmation add capability was replayed with same cash,
next-observable-open timing, frozen G caps and a 10% per-code ceiling.  The
GLOBAL control had 283 requested orders and the Green-only conditional version
had 12; neither produced an executed `ADD_ENTRY` or add notional.  Both are
therefore capital-routing no-ops under actual shared-cash constraints.

The conditional NAV delta is exactly 0.0pp.  The tiny GLOBAL numerical changes
are not a funded add mechanism.  No Add/Reduce candidate survives.  See
`round1_add_causal.csv` and `round1_add_execution.csv`.
