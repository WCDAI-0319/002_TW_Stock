# Data Request - Job 1 Monster50 PIT Foundation

Status: `ACQUISITION_PLAN_READY_NOT_MATERIALIZED`

## Purpose

Materialize and certify the source chain needed to rebuild Monster50 from decision-time inputs. This request does not tune model parameters, generate a formal scanner, or make performance claims.

## Required Inputs

| ID | Dataset | Required fields | PIT requirement | Consumer |
| --- | --- | --- | --- | --- |
| `M50-MARKET-0050` | Historical stock OHLCV and 0050 prices | `date`, `code`, `open`, `high`, `low`, `close`, `volume`, `source_url`, `retrieved_at`, `source_sha256` | Full `2017-2025` coverage, decision-time availability, and immutable raw payload inventory; `PIT_CERTIFIED` before formal scanner use | D31/D36 technical features and benchmark-relative return |
| `M50-INDUSTRY` | Historical broad-industry membership | `exchange`, `code`, `industry_code`, `industry_name`, `valid_from`, `valid_to`, `source_url`, `source_published_at`, `source_sha256` | Complete dated seed plus event/listing/delisting interval chain; `PIT_CERTIFIED` before formal scanner use | Universe partition and industry aggregation |
| `M50-CORP-ACTION` | Corporate-action truth | `code`, `action_date`, `action_type`, `adjustment_ratio`, `source_url`, `source_sha256` | Event truth must reconcile with declared raw/adjusted price convention; `PIT_CERTIFIED` before formal price-derived features | Returns, volatility, and relative strength |
| `M50-GENERATOR` | Fresh D31/D36 Select/Entry generator specification and source | declared decision-time features, candidate-universe rule, fixed parameter-selection protocol, source hash, test evidence | Must exclude MFE, first-hit, future-return, PnL, and outcome-selected D30/D31 thresholds; `RESOLVED` before formal scanner use | Current Select/Entry implementation |
| `M50-REVENUE` | Monthly revenue publication/vintage record | `code`, `revenue_month`, `value`, `publication_time`, `available_at`, `revision_id`, `source_sha256` | Fixed conservative availability: M+1/10 close, next tradable open; revision risk recorded | Optional radar/research only; forbidden from current D31 Entry filters |

## Period and Boundaries

- Period: `2017-01-01` through `2025-12-31`.
- Exclude 2026 entirely from source materialization and validation output.
- Run One remains evidence-only and read-only.
- Missing or unreconciled input yields `NA` and blocks formal scanner use; no label- or outcome-derived imputation is allowed.

## Source Route

1. Use the TWSE OpenAPI registry and official historical data service for stock/0050 price coverage; preserve request URL, response bytes, retrieval time, SHA256, exchange, and any license/order identifier. The public current-day endpoint is not evidence of historical vintage by itself.
2. Capture dated TWSE/TPEx category payloads and an `ALL` payload for each seed date. Reconcile each category union to `ALL`; duplicate or missing memberships fail closed.
3. Construct an interval/event ledger from official classification, listing, delisting, and transfer announcements with effective dates. Do not backfill current membership.
4. Obtain corporate-action events from an official source with event-level effective dates; record whether the price series is raw or adjusted and test reconciliation around every event.
5. Write the fresh generator before data-driven selection. Its rule-selection protocol must be frozen against a pre-2026 training/validation plan and cannot use D31 diagnostic labels or D30 seeds as deployable thresholds.
6. Preserve raw payload, normalized rows, reconciliation report, request URL, retrieval timestamp, and SHA256 for every acquired source.

## Official Route Probe

On `2026-09-09`, the following small connectivity probes returned HTTP `200`. They establish reachable official routes only; their bodies were not materialized as source data and do not change any PIT status.

| Route | Purpose | Response SHA256 |
| --- | --- | --- |
| `https://openapi.twse.com.tw/` | TWSE OpenAPI registry | `BB9928AFD0EA8C12E124C42FEF58FB080F36770389684BADB2A4DCF548624EEB` |
| `https://openapi.twse.com.tw/v1/exchangeReport/STOCK_DAY_ALL` | Public listed-stock daily snapshot route | `41E8157E4EC008532569885C0D01E6E738A639960C13F2E06A5D25DEAEE55E60` |
| `https://eshop.twse.com.tw/en/product/detail/000000006e0bbe8d016f1842c12f0342` | TWSE corporate-action data product route | `71EC46DE2E965C58449E913A272E73FEA7FF22E6B3CF3D1BB3026624A73F4C1B` |

The public daily route is a current snapshot and cannot establish historical publication vintage. Any historical service order, licensing condition, retrieved payload, or equivalent official archive must be recorded separately before use.

## Expected Outputs

- `DATA/raw/monster50_pit/` local raw payload mirror, untracked by default.
- `DATA/cleaned/monster50_pit/` normalized source tables, untracked by default.
- `DATA/derived/JOB_1_MONSTER50_PIT/` validation tables, if generated.
- `RESULTS/JOB_1_MONSTER50_FIRST_SOURCE_PIT/` manifests and compact validation reports.
- Updates to `DATA/SOURCE_MANIFEST.md` and `DATA/DATA_CATALOG.md` only after actual sources are materialized. This plan itself is not source certification.
