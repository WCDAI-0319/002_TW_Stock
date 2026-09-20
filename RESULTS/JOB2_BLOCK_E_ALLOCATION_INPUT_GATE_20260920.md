# Job2 Block E — Allocation/M input gate

Status: `BLOCKED_FROZEN_SIGNAL_STATE_RECONSTRUCTION_REQUIRED`

The D79 formula is available, but its exact decision-time inputs are not in
the frozen Job1 retained ledger: `entry_tier`, `entry_strength`,
`prior_same_key_count_10d`, and `prior_closed_code_losses_60d` are absent.
The ledger contains lane/tier/selector identity and realized outcomes, but
those cannot be substituted: mapping them to Strong/Weak/Addon or deriving
loss pressure from later completed outcomes would silently change M semantics
or introduce look-ahead.

The legacy D73/D79 schedules are evidence-only and explicitly non-PIT. They
cannot be promoted as a replacement input panel. Therefore the exact evidence
needed to unblock is a frozen, date-level Job1 signal-state reconstruction
with those four fields and each field's available-at rule. Until it exists,
D79 allocation, Sizing, executable Portfolio/NAV, and final true YEARLY_RESET
evaluation are fail-closed.
