# JOB65R Monster50 Source Route Decision Gate

Task: `JOB65R-MONSTER50-SOURCE-ROUTE-DECISION-GATE-20260914`

Terminal status: `COMPLETE`

Recommendation: `PAID_OR_USER_AUTH_REQUIRED`

## Decision

The smallest credible path is a bounded, user-authorized official TWSE historical sample order, not a free-source campaign or immediate full-period purchase:

1. one historic month of **A05E Daily Quotes**; and
2. one historic year of **A24E Common Stock EX-Right** containing a known residual event.

The current public internal-use list-price reference is NT$1,000/month for A05E and NT$5,000/year for A24E, so the bounded sample reference is NT$6,000. This is not a purchase authorization and is not a confirmed historical-order total. It requires the user to authorize account/terms acceptance and purchase. The sample must first establish native historical delivery, file-format/version history, hash/provenance, 0050 coverage, event-term schema, and decision-time/vintage evidence. It remains `PIT_UNVERIFIED` until those checks pass.

If the sample passes, a separate full-order decision is required. The current arithmetic list-price reference for 108 A05E months plus nine A24E years is NT$153,000, subject to historical-order/cart confirmation and license review. No purchase, inquiry, account setup, quote request, or data ingestion occurred in JOB65R.

## Route findings

| Source unit | Free route | Selected paid/user route | Why |
|---|---|---|---|
| Market / 0050 | `NO_CREDIBLE_ROUTE` | `PAID_OR_USER_AUTH_REQUIRED`: [TWSE A05E Daily Quotes](https://eshop.twse.com.tw/en/product/detail/ef7b7785e2cb4793baca3644c8a74d4e) | A05E documents daily OHLCV, index summary, a 1992-01-04 start, same-day production times, historical ordering, and internal-use price. The retained public route is only one market day plus one 0050 month and cannot establish full historical decision-time/vintage provenance. |
| CA entitlement | `NO_CREDIBLE_ROUTE` | `PAID_OR_USER_AUTH_REQUIRED`: [TWSE A24E Common Stock EX-Right](https://eshop.twse.com.tw/en/product/detail/41e3dd4d39364aac948a666a0557cbde) | A24E documents the required cash dividend, stock dividend, paid-rights ratio, and subscription-price fields; it starts 2005-03-01 and is daily. The public TWT49U route lacks these terms for all 111 residual events. |

MOPS public navigation exposes dividend/ex-right categories, but this bounded verification did not establish a standardized event-level 2017-2025 bulk route with all required terms, original publication/vintage evidence, and durable provenance for every residual row. It therefore is not a `FREE_ROUTE_AVAILABLE` path. TPEx paid routes are not selected because all 111 residual events are TWSE-listed; the TPEx stock-statistics product is a future only-if-needed complement.

Vendor/aggregator options (including TEJ and FinMind-class routes) are not credible replacements under current Monster50 authority: no policy permits a normalized non-official series to substitute for the required original source/vintage and CA-term chain. A separately approved acceptance policy plus complete field, license, snapshot, and reconciliation evidence would be required.

## Required proof before any promotion

- A05E: a native historic file covering a chosen month, including 0050; source hash; delivery and format/version metadata; documented available-at timing; complete field mapping; and reconciliation against the frozen corporate-action convention.
- A24E: a native historic file containing a known one of the 111 residual events; all four required entitlement terms; source hash; delivery and format/version metadata; event-date availability evidence; and reference-price reconciliation with complex/conflicting events still fail-closed.
- Both: internal-use license compatibility with this private repository; no redistributable raw export; no promotion until a complete 2017-2025 coverage/hash inventory passes the data contract.

## Preserved state

JOB64R counts remain unchanged: 111 `CA_SOURCE_MISSING_FAIL_CLOSED` events, 70 strict trade paths, and 250 strict label paths remain fail-closed. D31/D36 formula ownership was not considered and remains deferred until both source foundations close. No 2026 access, tuning, G/F1 work, Rapid20 work, allocation/NAV/PnL work, or Job 2+ work occurred.

The complete per-route field/coverage/PIT/access/license matrix is in `RESULTS/JOB65R_MONSTER50_SOURCE_ROUTE_DECISION_GATE_20260914.json`.

## Verification

- Official product identity, fields, period start, production times, historical ordering range, internal-use restriction, and current list-price references were checked on the TWSE Data E-Shop product pages on 2026-09-14.
- Official free MOPS and TWSE OpenAPI surfaces were checked only as route evidence; no data was downloaded or promoted.
- Current official TPEx product documentation was checked only to rule out a mismatch with the all-TWSE 111-event residual.
- Workspace hygiene found only the intended JOB65R result/status changes before terminal checkpoint; runtime control copies remain ignored.
