# Job4 pre-results declaration

Task: `JOB4-G-CONDITIONED-RECURSIVE-OPTIMIZATION-20260925`.

The frozen comparator is the Job2 `OBSERVABLE_10D` composition.  The initial
Round-1 allocation family tests the fixed ret20 percentile only as a
decision-time priority input, with shared-cash stateful execution unchanged.
It has one GLOBAL center and three G-conditioned powers: weak `0.5`, center
`1.0`, and strong `2.0`.  G-conditioned weighting is allowed only in GREEN;
Yellow, Orange and Red retain equal-M (and Red remains blocked by its frozen
zero cap).  It cannot increase G risk.

State support is measured by unique signal dates and unique codes.  A
state-specific rule needs at least 30 unique decision dates and 100 unique
codes in the 2017--2025 carrier.  Otherwise it falls back to the shared
equal-M rule.  These counts and this fallback are defined before candidate NAV
is read.  The same identity, entry, exit, G ledger, market source, first
tradable open, YEARLY_RESET and zero-cost fractional accounting are used for
all cells.

Candidate selection cannot use year identity, realized return, MFE/MAE,
post-exit information, benchmark leaders or 2026.  Annual outcomes are only
evaluated after construction.  A no-op must reproduce equal-M allocation
fractions and the known frozen replay within numerical tolerance.
