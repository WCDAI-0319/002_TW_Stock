status: COMPLETE
task_id: JOB40-TWSE-OFFICIAL-MINIMUM-BUNDLE-FEASIBILITY-20260913
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: c771548ea5e42cc2e4971abc1912268d0f142e24
dispatch_parent_commit: d1dd1bf966deeddbd6c4d2afdcfe3b0d5f6bba5a
mainline_job: JOB1
uses_2026_outcomes: false

use_skills: SKILLS/backup/SKILL.md, SKILLS/cleanup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/profit_sum/SKILL.md, SKILLS/release/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- RESULTS/JOB39_TWG3_SOURCE_FAMILY_EXHAUSTION_20260913.json
- MODEL/TW_G/TW_G3_INTEGRITY_REPAIR_CONTRACT.md
- MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv
- MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md
- DATA/Download/TWSE_OFFICIAL_MINIMUM_BUNDLE_FEASIBILITY_CONTRACT_20260913.md on gpt-dispatch (GPT-approved task delta)

target:
Resolve the JOB39 TWSE/TPEx reopen decision by mapping official TWSE/TPEx paid/bulk/open-data products to all affected TW-G3 consumers once, then identify the minimum-cost official product bundle that maximizes legitimate 2017-2025 source/PIT coverage without purchasing anything.

delta:
- Ingest the approved JOB40 feasibility contract from gpt-dispatch/DATA/Download and follow it as the task-specific execution contract.
- Treat TWSE/TPEx as one source family. Build one product -> raw field -> all legitimate TW-G3 consumer matrix before making any recommendation. Do not research or price products sensor-by-sensor.
- Reconcile all JOB39 TWSE/TPEx consumers, including P1.1-P1.16, P2.5, P3.1, P3.8, P7.1, P7.3, P7.4, P7.5, P7.7, P7.9, and any applicable TWSE/TPEx-side P7.6 input.
- Net out retained raw/cache and already-sufficient materialized intervals first. Distinguish formula warm-up, already-covered history, reconstructable gaps, and genuinely missing official-source gaps.
- Research official TWSE/TPEx Data E-Shop/bulk/open-data catalog and official product documentation. Capture product IDs/names, dates, fields, granularity, market scope, delivery format, historical-backfill ordering terms, list price basis, licensing/internal-use terms, and all supported TW-G3 consumers.
- Never invent historical cost. If list prices are monthly, do not multiply across 2017-2025 unless official ordering rules prove historical backfill is purchased that way. Mark quote-required/unknown pricing explicitly.
- Before recommending any expensive product, test PIT-safe reconstruction from cheaper official raw products plus existing audited listing/lifecycle/industry chains. High-cost constituent/concentration products are BUY candidates only if cheaper reconstruction cannot preserve frozen semantics/PIT timing.
- Produce at least three bundle comparisons: MIN_COST_MAX_COVERAGE, MIN_COST_CORE_GAPS, NO_EXPENSIVE_REDUNDANCY. For each show included products, direct/derived consumers closed, remaining gaps, incremental value, and verified-vs-quote-required cost.
- If historical pricing/ordering remains unclear, prepare one consolidated non-binding inquiry draft covering all unresolved products/questions. Do not send it.
- Publish durable RESULTS artifacts: human report, machine-readable product-field-sensor matrix, bundle/cost comparison, and inquiry draft if needed.
- End with a compact user decision table using only BUY_RECOMMENDED, QUOTE_FIRST, DO_NOT_BUY_RECONSTRUCTABLE, DO_NOT_BUY_NO_INCREMENTAL_VALUE, UNRESOLVED_NO_OFFICIAL_PRODUCT.

boundaries:
- Feasibility/research only. No purchase, checkout, subscription, payment, account creation, quote acceptance, or binding order.
- Do not bypass Anti-DDoS/anti-bot controls or use unauthorized scraping.
- Do not change TW-G3 formulas, weights, thresholds, semantic contracts, engine behavior, proxy rules, or valid-interval standards.
- Do not intentionally modify CODE/tw_g/engine.py, model code, or the canonical integrity manifest in this task.
- No 2026 outcomes or downstream PnL/performance may influence product/source recommendations.
- No Job2, Monster50/Rapid20 alpha changes, allocation, sizing, NAV, optimization, release, or performance work.
- Reuse JOB39 retained evidence; do not reopen unrelated source families.

acceptance:
- Every JOB39 TWSE/TPEx consumer is represented once in a unified product/raw-field coverage matrix.
- All product facts and prices are traceable to official TWSE/TPEx evidence; uncertain historical pricing is labeled quote-required rather than guessed.
- Retained cache/current coverage is netted out before purchase recommendations.
- Minimum bundles quantify exactly which gaps close, which only improve, and which remain unresolved.
- High-cost products are tested against cheaper PIT-safe reconstruction before recommendation.
- No purchase/binding action occurs and frozen G behavior shows zero intentional drift.
- RESULTS artifacts provide enough information for the user to decide whether to buy, request a quote, or avoid a product.
- Push terminal checkpoint to main and publish terminal dispatch ACK.

completion: JOB40_TWSE_OFFICIAL_MINIMUM_BUNDLE_FEASIBILITY_COMPLETE | JOB40_TWSE_OFFICIAL_MINIMUM_BUNDLE_FEASIBILITY_BLOCKED | JOB40_TWSE_OFFICIAL_MINIMUM_BUNDLE_FEASIBILITY_FAILED
