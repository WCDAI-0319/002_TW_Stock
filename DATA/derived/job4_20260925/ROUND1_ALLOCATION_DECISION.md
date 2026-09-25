# Round 1 allocation decision

The frozen/no-op replay is exact.  The predeclared conditional ret20
allocation family used the frozen OBS10 identities, G ledger, shared-cash
engine, caps, entries and exits.  Weak/center/strong refer to ret20 percentile
powers `0.5/1.0/2.0` in GREEN only; all other states fall back to equal-M.

The strongest conditional neighbour was `JOB4_GCOND_RET20_STRONG`, with mean
annual return increment +2.251741pp over frozen.  Its matched GLOBAL strong
control was +4.136596pp over frozen.  The conditional premium is therefore
-1.884855pp, including negative premiums in 2018, 2020, 2021, 2022, 2023,
2024 and 2025.  It does not survive as a G-conditioned allocation component.

This rejects conditioning, not the separate global ret20-ranking hypothesis.
No model state is changed and no candidate is promoted.  Exact annual causal
values are in `allocation_causal_decomposition.csv`; nearby conditional cells
are in `round1_allocation_yearly.csv`.
