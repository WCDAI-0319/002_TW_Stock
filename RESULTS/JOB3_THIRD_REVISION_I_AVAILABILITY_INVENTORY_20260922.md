# Job3 Runtime Expansion I — Availability Inventory

Status: `AVAILABILITY_ONLY / NON-FORMAL / NOT-PIT-CERTIFICATION / NOT-PERFORMANCE`.

This records the runtime-expansion I-layer availability review inside the
existing Job3 lock. It does not alter G, any frozen module, DATA trust states,
or model authority. All dates and candidate identities are limited to
2017–2025; 2026 is sealed.

## Inventory matrix

| Source / field | Available from and PIT timestamp semantics | Frozen-identity coverage / missingness | Leakage risk | I admissible? |
| --- | --- | --- | --- | --- |
| Official MOPS archived issuer monthly revenue: `revenue_yoy_pct`, prior YoY, positive/accelerating flags | 2017-01 raw archive; reporting month M is available only at **M+1/10 after close, then next TW open** | 515,088 pre-liquidity frozen identities. 2018–2025 coverage: 93.91%, 95.65%, 95.40%, 97.49%, 97.89%, 98.70%, 99.01%, 99.40%. Missing records remain explicit missing (no imputation). December 2025 reports first available in January 2026 are excluded. | Archive time is a fixed availability convention rather than a per-issuer filing timestamp; therefore `PIT_PROXY_RESEARCH_ONLY`. No future row can join a prior decision date. | **Yes, research-only**: independent issuer information, subject to missingness-aware I-only tests and no formal/PIT claim. |
| M50 dated industry intervals: `industry_code` | Existing historical interval reconstruction, already attached to M50 selection inputs at the signal date | M50-only; no candidate-wide issuer coverage claim | `PIT_PROXY_RESEARCH_ONLY`; it is already a Select input, so would duplicate the upstream selector. | **No** — not independent I confirmation. |
| P5 monthly-revenue breadth | Same M+1/10 next-open convention, aggregate market breadth | Aggregate market series, not issuer quality information | It belongs to G's sensor family and reusing it would be G duplication. | **No** — not candidate-level independent I. |
| Corporate-action / ex-right events | Event-date quarantine inputs | Event-specific rather than candidate-quality coverage | Source/PIT proxy event handling; does not describe information quality. | **No** — safety filter, not I. |
| Earnings, guidance, theme, and business-event fields | No complete canonical issuer-level decision-time ledger exists in this repository | Not measurable without source acquisition, which this runtime expansion does not authorize | Would require unverified timing assumptions | **No** — unavailable/fail closed. |

## Reproducible MOPS panel

`CODE/research/build_job3_i_revenue_inventory.py` parsed 432 existing official
responses into 194,254 issuer records whose availability lies inside the
sealed 2017–2025 session window. It writes:

- `DATA/derived/job3_third_revision/i_revenue_inventory_20260922/i_mops_revenue_issuer_panel_2017_2025.csv.gz`
- `DATA/derived/job3_third_revision/i_revenue_inventory_20260922/i_mops_revenue_coverage_by_year.csv`
- `DATA/derived/job3_third_revision/i_revenue_inventory_20260922/i_mops_revenue_inventory_audit.json`

The builder uses a strictly backward as-of join by issuer code and asserts that
`revenue_available_at <= signal_date`. It changes no trust state. The panel is
therefore sufficient to test bounded I-only confirmation/filter/continuous
weight hypotheses, but not to certify live PIT performance.

## Next implication

The only admissible new I branch is MOPS issuer revenue with explicit missing
records. First tests must hold the frozen G/downstream baseline fixed and use
only decision-time fields; I × M, I × Allocation, and I × G interactions are
subsequent attribution work, not an implicit promotion.
