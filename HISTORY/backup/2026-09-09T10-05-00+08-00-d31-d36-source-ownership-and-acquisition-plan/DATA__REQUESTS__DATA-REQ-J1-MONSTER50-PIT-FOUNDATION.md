# Data Request - Job 1 Monster50 PIT Foundation

Status: `REQUEST_OPEN`

## Purpose

Materialize and certify the source chain needed to rebuild Monster50 from decision-time inputs. This request does not tune model parameters, generate a formal scanner, or make performance claims.

## Required Inputs

| ID | Dataset | Required fields | PIT requirement | Consumer |
| --- | --- | --- | --- | --- |
| `M50-INDUSTRY` | Historical broad-industry membership | `exchange`, `code`, `industry_code`, `industry_name`, `valid_from`, `valid_to`, `source_url`, `source_published_at`, `source_sha256` | Complete dated seed plus event chain; `PIT_CERTIFIED` before formal scanner use | Universe partition and industry aggregation |
| `M50-TYPE1` | Semiconductor Type1 dated taxonomy | `code`, `type1_key`, `valid_from`, `valid_to`, `source_url`, `source_published_at`, `source_sha256` | `PIT_CERTIFIED`; static/current backfill prohibited | Semiconductor ranking and multiplier group |
| `M50-MULTIPLIER` | Industry multiplier ledger | `partition`, `rank`, `coefficient`, `valid_from`, `valid_to`, `approval_reference` | Source-backed immutable ledger or later explicit user-approved replacement | Final score |
| `M50-REVENUE` | Monthly revenue publication/vintage record | `code`, `revenue_month`, `value`, `publication_time`, `available_at`, `revision_id`, `source_sha256` | Fixed conservative availability: M+1/10 close, next tradable open; revision risk recorded | Fundamental features |
| `M50-CORP-ACTION` | Corporate-action truth | `code`, `action_date`, `action_type`, `adjustment_ratio`, `source_url`, `source_sha256` | `PIT_CERTIFIED` before formal price-derived features | Adjusted prices and relative strength |

## Period and Boundaries

- Period: `2017-01-01` through `2025-12-31`.
- Exclude 2026 entirely from source materialization and validation output.
- Run One remains evidence-only and read-only.
- Missing or unreconciled input yields `NA` and blocks formal scanner use; no label- or outcome-derived imputation is allowed.

## Official Source Route

1. Capture dated TWSE/TPEx category payloads and an `ALL` payload for each seed date.
2. Reconcile each category union to `ALL`; duplicate or missing memberships fail closed.
3. Preserve raw payload, normalized seed rows, reconciliation report, request URL, retrieval timestamp, and SHA256.
4. Construct an interval/event ledger from official classification announcements and effective dates.
5. Do not promote a seed snapshot beyond `PIT_AMBER` until the interval chain, listing/delisting handling, taxonomy, revenue-vintage, and corporate-action gates have passed.

## Expected Outputs

- `DATA/raw/monster50_pit/` local raw payload mirror, untracked by default.
- `DATA/cleaned/monster50_pit/` normalized source tables, untracked by default.
- `DATA/derived/JOB_1_MONSTER50_PIT/` validation tables, if generated.
- `RESULTS/JOB_1_MONSTER50_FIRST_SOURCE_PIT/` manifests and compact validation reports.
- Updates to `DATA/SOURCE_MANIFEST.md` and `DATA/DATA_CATALOG.md` only after actual sources are materialized.
