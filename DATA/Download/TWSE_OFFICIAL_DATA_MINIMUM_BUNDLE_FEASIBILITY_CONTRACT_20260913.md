# JOB40 TWSE Official Data Minimum-Bundle Feasibility Contract v0.1

Status: GPT-approved dispatch input
Date: 2026-09-13
Scope: Job1 TW-G3 TWSE/TPEx official-source feasibility and cost optimization only

## Identity
This task follows blocked JOB39 and addresses only the `TWSE_TPEX` source-family reopen path. TW_G3 remains the frozen 69-slot tuned model. No model redesign, retuning, semantic substitution, source purchase, paid transaction, account creation, anti-bot bypass, or Job2 work is authorized.

Canonical authority on main:
- `MODEL/TW_G/TW_G3_INTEGRITY_REPAIR_CONTRACT.md`
- `MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv`
- `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md`
- `RESULTS/JOB39_TWG3_SOURCE_FAMILY_EXHAUSTION_20260913.json`
- `CENTRAL/CURRENT_STATUS.md`

## Goal
Determine the smallest defensible official TWSE/TPEx data-product bundle that can recover the maximum unresolved 2017-2025 TW_G3 source/PIT coverage for the entire TWSE/TPEx family, with exact cost/coverage trade-offs and no repeated sensor-by-sensor product research.

## Hard execution rule: family-level product mapping once
Before evaluating any product, derive the complete TWSE/TPEx consumer requirement table for every affected original slot and sidecar. For each consumer record the exact raw fields, frequency, PIT/release-time requirement, date range, universe/denominator dependency, and whether the sensor can be deterministically reconstructed from lower-level official data.

Then scan the official TWSE/TPEx product/catalog routes once and build a product-to-field-to-consumer matrix. Do not research Product A again separately for P1.7, P3.8, P7.3, etc. One product record must be reused across every consumer it can legitimately support.

At minimum include the TWSE/TPEx consumers already identified by JOB39:
- P1.1-P1.16 where TWSE/TPEx market/universe data are relevant
- P2.5
- P3.1, P3.8
- P7.1, P7.3, P7.4, P7.5, P7.7, P7.9
- the warrant-side input of P7.6 where applicable

Also inspect retained cache/provenance first so no paid product is proposed for fields already validly available in repo.

## Official-source routes to evaluate
Research current official TWSE/TPEx offerings only. Include, where applicable:
- TWSE Data E-Shop / historical-data products
- official downloadable bulk/history products
- official open-data datasets or static archives
- TPEx official data products/archives
- official inquiry/custom historical-data routes if product pages do not expose historical pricing/packaging

Do not use unofficial mirrors as a substitute in this feasibility task.

## Product record schema
For every official product/route considered, capture at least:
- provider and exact product name/id/url
- current availability status
- raw fields/columns
- date coverage and history granularity
- delivery format/API/file mechanism
- PIT/release-time characteristics and whether publication timestamps are available
- universe/denominator coverage
- licensing/use restrictions relevant to internal research
- current list price and pricing unit, with retrieval date
- whether historical 2017-2025 purchase is priced per month, per file, per package, by quotation, or unknown
- exact TW_G3 consumers supported
- whether support is direct or derived
- retained repo data that makes part/all of the purchase redundant
- evidence pointer

If pricing cannot be determined from an official page, mark `QUOTE_REQUIRED`; do not guess.

## Minimum-bundle optimization
Produce at least these scenarios using only current official evidence:
1. `MIN_COST_MAX_RECOVERY`: minimum-cost bundle that maximizes recoverable TW_G3 original slots under frozen semantics.
2. `NO_REDUNDANT_PURCHASE`: remove products whose required fields can be reconstructed PIT-safely from cheaper official lower-level products plus already-retained repo data.
3. `FULL_OFFICIAL_COVERAGE_CANDIDATE`: official bundle needed to close every TWSE/TPEx consumer that is technically recoverable from current official offerings.
4. `FREE_OR_EXISTING_ONLY_BASELINE`: coverage achievable without any new paid purchase.

For each scenario report:
- products/routes included
- one-time vs recurring/historical pricing assumptions
- 2017-2025 estimated total cost only where official pricing permits exact calculation
- sensors fully recovered
- sensors partially recovered
- sensors still blocked and exact reason
- cost per newly recovered original slot
- cost per newly recovered original sensor-weight point

Do not optimize using downstream PnL/performance.

## Reconstruction preference
Prefer cheaper lower-level official raw data plus deterministic PIT-safe reconstruction over expensive precomputed products when and only when the frozen semantic contract can be reproduced exactly enough. Examples to test rather than assume include market-cap/concentration/breadth reconstruction from official daily quotes, shares outstanding, listing/lifecycle and taxonomy chains.

Any proposed derivation must identify:
- required fields
- denominator/universe convention
- corporate-action/listing handling
- PIT timestamp availability
- validation route against an official aggregate where possible

If exact reconstruction cannot be certified, do not count it as recovered merely because it is cheaper.

## Existing blocker handling
Do not retry the challenged historical MI_INDEX/T86 web endpoint merely to reconfirm JOB39. Treat JOB39 Anti-DDoS evidence as established. JOB40 asks whether an alternate official paid/bulk/open-data route can replace that blocked acquisition path.

No anti-bot bypass, browser-challenge circumvention, rate-limit evasion, credential scraping, or unauthorized access is permitted.

## Commercial action boundary
This task is research-only.
- Do not buy any product.
- Do not create a paid account or accept commercial terms.
- Do not submit an order.
- Do not send a quotation request without explicit user authorization.

If a quote is required, prepare a concise quote-request specification listing all needed fields/date ranges/products in one request so the user can contact TWSE/TPEx once rather than product-by-product.

## Required outputs
Create durable main-branch results following repo conventions, including:
- machine-readable raw-field requirement matrix for the whole TWSE/TPEx family
- machine-readable official product-to-consumer coverage/cost matrix
- scenario optimization output
- concise human-readable recommendation
- quote-request draft/spec if needed
- explicit reopen recommendation for the JOB39 TWSE_TPEX family

The recommendation must distinguish:
- `BUY_NOT_NEEDED`
- `BUY_RECOMMENDED_PENDING_USER_APPROVAL`
- `QUOTE_REQUIRED`
- `OFFICIAL_ROUTE_STILL_UNRESOLVED`

## Boundaries
- Do not alter TW_G3 formulas, weights, pool budgets, semantic decisions, G engine, coverage rules or state logic.
- Do not modify `CODE/tw_g/engine.py`.
- No 2026 outcomes or downstream performance may influence product selection.
- No Job2, allocation, sizing, NAV, alpha optimization, release or portfolio-performance work.
- No paid action of any kind.
- Reuse JOB39 source-family closure evidence; do not redo already-closed non-TWSE provider families.

## Acceptance
- Complete family-level raw-field requirement inventory exists before product selection.
- Official TWSE/TPEx product/catalog research is performed once at product-family level and reused across all consumers.
- Every proposed product has exact field/date/license/price evidence or is marked `QUOTE_REQUIRED`.
- Minimum-bundle scenarios are reproducible and include overlap/redundancy elimination.
- Existing retained cache/data are credited before any purchase recommendation.
- Expensive precomputed products are not recommended when cheaper official raw data can reproducibly satisfy the same frozen semantics.
- No product is purchased and no quote is sent.
- Final output states exactly which unresolved TW_G3 slots can be closed, at what verified cost/assumption, and which remain unresolved.
- Workspace hygiene and applicable Rule Audit complete with no unresolved conflict introduced by the task.

completion: JOB40_TWSE_OFFICIAL_DATA_MINIMUM_BUNDLE_FEASIBILITY_COMPLETE | JOB40_TWSE_OFFICIAL_DATA_MINIMUM_BUNDLE_FEASIBILITY_BLOCKED | JOB40_TWSE_OFFICIAL_DATA_MINIMUM_BUNDLE_FEASIBILITY_FAILED
