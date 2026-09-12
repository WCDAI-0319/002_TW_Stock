# TWSE Official Data Minimum-Bundle Feasibility Contract v0.1

Status: GPT-approved dispatch input
Date: 2026-09-13
Scope: Job1 TW-G3 TWSE/TPEx official paid-source feasibility only

## Identity
This task follows blocked JOB39 and addresses only the `TWSE_TPEX` source-family reopen condition. It is a feasibility/cost/coverage study, not a purchase task and not TW-G3 model development.

Canonical authorities on main:
- `RESULTS/JOB39_TWG3_SOURCE_FAMILY_EXHAUSTION_20260913.json`
- `MODEL/TW_G/TW_G3_INTEGRITY_REPAIR_CONTRACT.md`
- `MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv`
- `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md`

## Objective
Determine the minimum-cost official TWSE/TPEx data-product bundle, if any, that can legally and reproducibly close the maximum number of currently unresolved TW-G3 TWSE/TPEx historical source/PIT gaps for 2017-2025.

The study must prefer one reusable official product/bulk source serving many sensors over repeated sensor-specific purchases or searches.

## Hard boundaries
- No purchase, checkout, subscription, payment, account creation, quote acceptance, or binding order.
- Do not bypass Anti-DDoS/anti-bot controls.
- Do not use downstream PnL/performance or 2026 outcomes.
- Do not change any TW-G3 formula, weight, threshold, semantic contract, engine behavior, proxy boundary, or valid-interval rule.
- Do not intentionally modify `CODE/tw_g/engine.py`, model code, or canonical sensor manifests in this feasibility task.
- Job2 remains unauthorized; no allocation, sizing, NAV, optimization, release, or performance work.

## Source-family-first feasibility rule
Treat TWSE/TPEx as one provider family. Before recommending any product, enumerate every unresolved or short-history TW-G3 consumer that could legitimately use TWSE/TPEx official data. Then map raw fields/products to all consumers in one pass.

At minimum reconcile the JOB39 TWSE/TPEx consumer set:
`P1.1-P1.16, P2.5, P3.1, P3.8, P7.1, P7.3, P7.4, P7.5, P7.7, P7.9`, plus the TWSE/TPEx-side input of `P7.6` if applicable.

Do not assume every listed consumer needs a paid product: distinguish already-sufficient retained history, formula warm-up, reconstructable-from-other-official-fields, and truly missing paid-source requirements.

## Required product catalog research
Research official TWSE/TPEx Data E-Shop/bulk/open-data products and official documentation only for authoritative product facts. For each candidate product capture at least:
- provider/product ID and exact product name
- official URL/document pointer
- historical availability start/end
- frequency/granularity
- included raw fields
- market scope (TWSE/TPEx/both)
- delivery format and whether historical bulk/backfill is supported
- price basis as officially stated (per month/file/year/history/quote/etc.)
- whether 2017-2025 history can be ordered as a bulk request or requires month-by-month purchase
- license/use constraints relevant to internal research/reproducibility
- all TW-G3 sensors/sidecars it can legitimately support
- whether each support path is direct or derived/reconstructed
- retained-data overlap so already-owned data is not repurchased unnecessarily

## Minimum-bundle optimization
Construct a machine-readable coverage matrix and solve/report at least these bundles:
1. `MIN_COST_MAX_COVERAGE`: lowest verified cost achieving the maximum reachable TW-G3 TWSE/TPEx coverage under official products.
2. `MIN_COST_CORE_GAPS`: lowest verified cost closing the highest-priority original-semantic gaps without buying fields reconstructable from cheaper official products.
3. `NO_EXPENSIVE_REDUNDANCY`: bundle excluding any high-cost product whose needed outputs can be PIT-safely reconstructed from cheaper official raw fields plus existing canonical listing/taxonomy data.

For each bundle report:
- included products
- exact consumers closed / partially improved / still unresolved
- direct vs derived coverage
- one-time or recurring cost model
- verified 2017-2025 total cost where official pricing permits calculation
- unknown/quote-required components separately; never invent a price
- incremental value of each product and what becomes redundant if removed

If product prices are monthly, do not mechanically multiply 108 months unless official ordering terms prove historical backfill is purchased that way. Distinguish list price from historical/bulk quote uncertainty.

## Expensive-product reconstruction test
Before recommending any high-cost constituent/concentration/index product, test whether its required TW-G3 outputs can be reconstructed from cheaper official products plus existing audited listing/lifecycle/industry chains. Examples include using daily quotes/basic stock information/shares outstanding/market value to reconstruct PIT market-cap weights, concentration, equal-vs-cap, leadership, sector concentration, and IPO/turnover features where contract semantics allow.

A reconstruction recommendation is valid only if it preserves the frozen original semantics and PIT timing; otherwise mark the expensive product as genuinely required or the sensor unresolved.

## Inquiry package
If pricing/ordering terms for historical 2017-2025 data cannot be determined from official public documentation, prepare one consolidated non-binding inquiry package covering every unresolved product/question at once. Do not send it. The inquiry draft must ask for:
- historical 2017-2025 availability
- bulk vs monthly ordering
- complete price quote
- delivery format/field dictionary
- license/internal research terms
- whether one order can cover all required years/markets

## Deliverables
Produce durable outputs on main under `RESULTS/`:
- human-readable feasibility report
- machine-readable product-to-field-to-sensor coverage matrix
- machine-readable bundle/cost comparison
- consolidated quote/inquiry draft if needed

The report must include a final user-decision table with only:
- `BUY_RECOMMENDED`
- `QUOTE_FIRST`
- `DO_NOT_BUY_RECONSTRUCTABLE`
- `DO_NOT_BUY_NO_INCREMENTAL_VALUE`
- `UNRESOLVED_NO_OFFICIAL_PRODUCT`

## Acceptance
- All JOB39 TWSE/TPEx consumers are considered once in a single product-family map.
- Official product facts/pricing are traceable to official evidence; unknown pricing remains unknown.
- Existing retained cache and already-materialized intervals are netted out before cost recommendations.
- Minimum bundles show exactly which TW-G3 gaps each purchase would close and what remains unresolved.
- High-cost products are challenged against cheaper PIT-safe reconstruction before recommendation.
- No purchase or binding action occurs.
- No model/engine drift occurs.
- The study ends with a compact user decision: minimum bundle, expected coverage gain, verified/quoted cost status, and any unresolved source gaps.

Completion:
`JOB40_TWSE_OFFICIAL_MINIMUM_BUNDLE_FEASIBILITY_COMPLETE | JOB40_TWSE_OFFICIAL_MINIMUM_BUNDLE_FEASIBILITY_BLOCKED | JOB40_TWSE_OFFICIAL_MINIMUM_BUNDLE_FEASIBILITY_FAILED`
