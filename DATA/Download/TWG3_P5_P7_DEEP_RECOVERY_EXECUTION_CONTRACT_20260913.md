# JOB43 — TW-G3 P5/P7 Deep Recovery Execution Contract

Task: `JOB43-TWG3-P5-P7-DEEP-RECOVERY-20260913`
Mainline: `JOB1`
Period: 2017-01-01 through 2025-12-31
Spend: `NT$0`

## Goal

Execute, rather than merely catalogue, the most actionable unresolved TW-G3 recovery paths after JOB42. Prioritize P5 and P7, with P6.6 as the one explicitly promoted adjacent recovery candidate. Convert every actionable provisional candidate into either a fully certified/materialized result or a precise blocker/closure. Do not terminate merely because a candidate is still `PROVISIONAL_RESEARCH_ONLY` when further free, authorized validation work remains available.

## Execution rule — actionable provisional is not terminal

For each source family or semantic candidate:

1. start from the JOB42 registry and exact reopen condition; do not restart broad discovery;
2. if a concrete candidate route already exists, actually acquire/export the allowed data where possible;
3. build the required date grid / filing or release manifest / universe mapping / publication-time evidence;
4. hash and record provenance;
5. test PIT/vintage/revision/survivorship/semantic compatibility;
6. cross-check under `OFFICIAL_PREFERRED + VERIFIED_NON_OFFICIAL_FALLBACK`;
7. normalize once per source family;
8. fan out to every legitimate consumer in scope;
9. deterministic replay every newly promoted slot/interval;
10. continue to the next actionable candidate if one route fails.

A family may terminate only when it is `CERTIFIED` and materialized, or when the remaining blocker is external/non-actionable under this task (for example paid access, missing historical publication evidence that cannot be recovered from available free sources, anti-bot restrictions, or exact-semantic ambiguity that requires a user-authorized contract change).

## Scope

### P5 — entire pool recovery focus

Original-source gaps:
- P5.1 `tw_monthly_revenue_breadth`
- P5.3 `margin_breadth`
- P5.5 `export_orders`
- P5.8 `fcf_capex_roi_mismatch`

Exact-semantic fail-closed slots:
- P5.2 `eps_revision_breadth`
- P5.4 `guidance_orders`
- P5.6 `semiconductor_demand_utilization`
- P5.7 `capex_growth`
- P5.9 `customer_financing_quality`

Priority execution routes from JOB42:
- MOPS / TWSE OpenAPI / monthly-revenue catalogue: build an as-filed, first-publication, revision-aware 2017–2025 revenue/financial-statement universe where the route supports it.
- MOEA historical release/attachment chain: recover complete release timestamps, immutable attachments/versioning and semantics for export-order / industrial demand inputs where exact original contracts allow.
- Free Tier B/C evidence may be used only under `MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md`.
- For P5.7, first resolve whether the frozen original `capex_growth` construct is uniquely specified by pre-existing authority. If yes, use PIT-safe filing data to materialize it; if not, close precisely as formula/construct-specification blocker. Do not infer from returns.

### P7 — entire pool recovery focus

Original-source gaps:
- P7.1 `market_valuation`
- P7.2 `equity_risk_premium`
- P7.3 `tsmc_top10_concentration`
- P7.4 `sector_concentration`
- P7.5 `margin_leverage_level`
- P7.6 `options_warrant_speculation`
- P7.7 `ipo_speculative_activity`
- P7.8 `unprofitable_stock_mania`
- P7.9 `foreign_crowding`

Exact-semantic fail-closed slot:
- P7.10 `funding_mismatch`

Priority execution routes from JOB42:
- TWSE/TPEx historical query/export routes: perform actual bounded exports/acquisition where authorized; build cross-market date-grid, listing/lifecycle/industry joins, point-in-time shares/market-cap/universe membership and release timing needed for P7.1/P7.3/P7.4/P7.5/P7.7/P7.9.
- Reuse already-audited listing/lifecycle/industry chains rather than reconstructing them.
- P7.2 requires a matched PIT earnings-yield panel plus Taiwan 10Y component; certify both legs and their decision-time availability or fail closed.
- P7.6 retains its frozen formula and recorded hedge-contamination limitation; recover data only if it matches the frozen contract. No redesign.
- P7.8 may use recovered PIT filing/revenue/fundamental universe only if the exact profitability definition and as-of timing remain intact.
- P7.10 may be recovered only if its original `funding_mismatch` construct is uniquely specified and exact-original historical evidence exists. Existing liquidity-gap sidecar remains sidecar.

### P6.6 — promoted adjacent candidate

- P6.6 `consumer_household_confidence`.
- Start from NCU RCTED CCI candidate identified in JOB42.
- Build the complete monthly report/date manifest, publication availability timing, methodology continuity and revision history.
- Recover the required companion household/consumption component only if it belongs to the frozen original construct.
- If complete exact-original evidence passes PIT/replay gates, promote; otherwise leave fail-closed with exact missing proof.

## Source-family behavior

- Source family first, not sensor first.
- One acquisition/normalization pass must fan out to all in-scope legitimate consumers.
- Do not repeat exhausted JOB39–JOB42 discovery unless the exact reopen condition is satisfied.
- Reuse retained cache and previously certified rows/intervals before acquiring anything new.
- Fill same-family shortened historical intervals of already-materialized slots when the newly certified source legitimately supplies them.

## Source acceptance

Follow `MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md` exactly:

- Tier A official primary: eligible when semantic/PIT/provenance/replay pass.
- Tier B independently auditable institutional/vendor/archive: may stand alone only with strong lineage, historical availability/versioning, revision and replay evidence.
- Tier C third-party: requires two genuinely independent evidence chains; common-upstream mirrors count as one.
- Tier D: research-only.

Official overlap is preferred but not required when no official historical overlap exists.

## Parallel execution

Use three independent domains plus coordinator if supported:

- Agent A: P7 market/universe/valuation/crowding/leverage/IPO families.
- Agent B: P5 filings/revenue/margins/export-orders/capex/fundamentals.
- Agent C: semantic/PIT recovery for P5 hard-semantic slots, P7.10, and P6.6 NCU CCI.
- Coordinator: source independence, exact-semantic gate, PIT/vintage certification, canonical promotion, replay, coverage accounting and final closure. Agents do not independently promote canonical state.

## Stop conditions requiring user input

Do not stop for ordinary research uncertainty while another free authorized validation step exists. Stop and ask the user only if continuation requires one of:

- spend, subscription, paid trial, quote, checkout or paid account;
- changing original sensor semantics/formulas/weights/thresholds/G engine;
- Job2, 2026 outcomes, downstream performance, allocation, sizing, NAV or optimization;
- anti-bot bypass, unauthorized access, credentials not already available/authorized;
- irreconcilable canonical-authority conflict.

## Required outputs

1. Human result `RESULTS/JOB43_TWG3_P5_P7_DEEP_RECOVERY_EXECUTION_20260913.md`.
2. Machine-readable source-family/action registry with every candidate attempted, actual acquisition/export status, hashes/provenance, valid intervals, PIT/vintage outcome, consumers and terminal closure.
3. P5 slot matrix (9 slots) with before/after source/semantic status and date coverage.
4. P7 slot matrix (10 slots) with before/after source/semantic status and date coverage.
5. P6.6 recovery record.
6. Updated source manifest / integrity manifest only for fully justified promotions.
7. Deterministic normalized/replay artifacts for every promotion.
8. Before/after slot count and decision-date coverage by pool, especially P5/P7.
9. Precise unresolved reopen conditions; no generic `PROVISIONAL` terminal without explaining what concrete validation was attempted and why the remaining step is non-actionable in this task.

## Boundaries

- Total spend `NT$0`.
- No anti-bot bypass or unauthorized access.
- Preserve all 69 slots, original weights, pool budgets, formulas, thresholds, PoolRisk, CoverageFactor, velocity/acceleration, Yellow/Orange/Red, Pressure, P1×P3 and Recovery behavior.
- No new proxy inheritance.
- No source/formula/semantic choice based on returns, PnL, 2026 outcomes or Job2.
- No Job2, allocation, sizing, NAV, optimization, release/performance work, Monster50/Rapid20 redesign.
- Missing required observations remain `NA`; do not convert acquisition gaps into structural ineligibility to inflate coverage.
- Do not intentionally modify G engine behavior. If required, stop for user authorization.
- Use managed TEMPORARY only when intermediate evidence has recovery value; perform Temporary Sweep/workspace hygiene before terminal checkpoint.

## Acceptance

- Every JOB42 actionable provisional route in P5/P7/P6.6 is either actually worked through the available free validation steps to certification/materialization or closed with a precise non-actionable blocker.
- No task terminates merely because a candidate is provisional when acquisition/export/date-grid/PIT/revision/universe/replay work is still available.
- Source-family reuse prevents per-sensor duplicate discovery/acquisition/parsing.
- Any promotion has exact semantics, provenance, hashes, valid interval, PIT/vintage proof and deterministic replay.
- P5 and P7 before/after decision-date coverage is reported even if delta is zero.
- Frozen G architecture/weights/thresholds/engine show zero intentional drift.
- Focused verification and workspace hygiene pass or report precise blockers.
- Push terminal checkpoint to main and publish terminal dispatch ACK.

## Completion enum

`JOB43_TWG3_P5_P7_DEEP_RECOVERY_EXECUTION_COMPLETE | JOB43_TWG3_P5_P7_DEEP_RECOVERY_EXECUTION_BLOCKED | JOB43_TWG3_P5_P7_DEEP_RECOVERY_EXECUTION_FAILED`
