# Job3 revision — 0050 Total Return reconciliation

Status: `FORMAL_SOURCE_BACKED_0050_TOTAL_RETURN_RECONSTRUCTION_COMPLETE`.

For every 2017--2025 month, the reconstruction retains official TWSE `STOCK_DAY`
0050 close responses. Each of the 18 official distribution rows is independently
reconciled to same-date official TWT49U reference-price events. Cash is reinvested
at the ex-date close. The official 2025-06-18 announcement establishes the 1:4
split; it changes units but contributes no return.

The reproducible daily, yearly-reset, reconciliation, raw-source, and SHA256
evidence is under `DATA/derived/job3_revision/0050_total_return_20260921/`.
This establishes formal source-backed benchmark parity, but remains
`PIT_PROXY_RESEARCH_ONLY` for the frozen strategy and is not a live-performance
certification. 2026 was not read.
