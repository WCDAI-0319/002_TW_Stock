# Round 1 reentry decision

The existing downstream reentry capability was evaluated without changing the
frozen G engine: all cap cuts remain immediate; only cap increases wait for
one or two observable sessions.  The replay writes a published-versus-applied
cap schedule and found zero applied-cap-over-published-cap violations.

`JOB4_REENTRY_CONFIRM_1D` has mean annual delta -2.487088pp versus frozen;
`JOB4_REENTRY_CONFIRM_2D` has -3.754924pp.  The one-day rule helps 2025 but
harms six other invested years, and the two-day rule is worse.  Neither is a
Round-2 survivor.  Exact yearly deltas are preserved in
`round1_reentry_yearly.csv`; detailed schedules remain local durable replay
evidence recorded in `artifact_manifest.csv`.
