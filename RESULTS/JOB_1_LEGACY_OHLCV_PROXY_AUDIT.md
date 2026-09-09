# Job 1 Legacy OHLCV Proxy Audit

Status: `PIT_PROXY_RESEARCH_ONLY`

The read-only 2017-2025 legacy packages were hashed and compared with the materialized official TWSE 2017-01-03 all-market payload. The date has 1,676 legacy rows, 982 official rows, and 951 overlapping codes. All 951 overlap rows match exactly on open, high, low, close, and volume. The 725 legacy-only and 31 official-only rows arise from universe-scope differences, not value mismatches.

This establishes a reproducible raw-price research proxy for the legacy packages. It does not prove historical response vintage, continuous full-period vendor provenance, dated industry membership, or corporate-action truth. Any price-derived research must quarantine corporate-action-like discontinuities, and no formal scanner certification follows from this audit.
