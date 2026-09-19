# Job2 Block B — causal stacking / cross-lane confirmation

Status: `COMPLETE__RETAINED_EVIDENCE_ONLY__BLOCK_C_ACTIVE`

Problem: determine whether the strongest retained JOB82 causal configuration
can be connected to frozen economic returns without reopening a Job1 rule.
The tested configuration is
`M50_RADAR_X_RAPID_HIGH_PRECISION__M50_ANCHORED_RAPID_RECENT__W3`.

The replay joins only pre-outcome M50 anchor signal dates to the unchanged
frozen M50 Radar retained-policy trade ledger. It neither uses the later
confirmation date as an entry date nor recalculates a label, entry, exit,
allocation, or G-conditioned alpha rule. 2026 is excluded.

There are 289 causal stack candidates and 253 matching frozen M50 trades over
eight years. Their independent-trade profit sum is 32.6151 and mean return is
12.8913%. The support is materially uneven: 2020 contributes 28.8430, while
2018 and 2019 are negative. Therefore the configuration is retained as a
causal cross-lane confirmation Candidate/evidence layer only, not promoted to
a live rule or a clear robust performance winner. It may be evaluated by the
later integrated Job2 stack; frozen Job1 identities remain unchanged.

Reproducible overlay, annual metrics, and summary are under
`DATA/derived/job2_block_b/causal_stacking_20260919/`.
