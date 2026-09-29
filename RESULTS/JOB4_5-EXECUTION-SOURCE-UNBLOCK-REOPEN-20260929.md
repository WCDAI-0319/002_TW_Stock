# JOB4.5 execution-source unblock reopen — terminal blocker package

task_id: `JOB4_5-EXECUTION-SOURCE-UNBLOCK-REOPEN-20260929`  
status: `BLOCKED`  
terminal_state: `JOB4_5_EXECUTION_SOURCE_UNBLOCK_BLOCKED__PAID_OR_CUSTOM_SOURCE_AND_ORDER_UNIT_GATE`  
terminal_status_sync_token: `JOB45SRC`  
jev_checkpoint_manifest: DATA/derived/job45_execution_source_unblock_20260929/jev_lifecycle_checkpoints.json

## Decision

The authorized source reopen is exhausted without acquiring a lawful source bundle. `JOB4_RESEARCH_BASELINE_V4` remains the fixed research target and the prior Job4.5 Track A/Track B evidence remains intact, but no execution finalist can be selected. The free/retained evidence does not provide historical execution-time price and liquidity for the actual cross-market orders; all currently identified official routes require paid/custom delivery or an already-owned qualifying entitlement that was not found. No payment, account action, vendor communication, architecture change, hard-G/RED change, Freeze, production promotion, Job5/6 entry, or 2026 outcome access occurred.

This task therefore stops at the reserved source/architecture user gate. It does not rerun the proxy replay because the ingress permits that only after a source passes.

## Fixed-V4 coverage and implementation finding

The exact `EXACT_COST10` event ledger contains 425,116 actions from 2018-01-10 through 2025-12-31, 1,844 codes and 95 event months. The 2017 replay year has no actions. The order-level source-join requirements are retained in `fixed_v4_source_join_requirements.csv.gz`; venue-as-of-date, auction/session, timestamp, units, revision and `available_at` remain unresolved source joins.

The existing notional-targeted engine carries continuous float-share positions without exchange-valid order-unit rounding. Dividing event notional by price gives 425,110 non-integer quantities outside tolerance, five positive sub-microshare numerical-dust actions and one positive integer action of 200 shares; none is an ordinary 1,000-share-lot multiple. This is a diagnostic, not a proposed rounding rule. Official market rules distinguish ordinary lots from odd lots, and intraday odd-lot availability/timing changed during the study period. Consequently the current ledger does not by itself define lawful next-open orders. Silently rounding it would alter target weights, cash, G and accounting, which is a material execution-architecture decision outside this reopen.

Evidence:

- `DATA/derived/job45_execution_source_unblock_20260929/fixed_v4_execution_unit_coverage.csv`
- `DATA/derived/job45_execution_source_unblock_20260929/fixed_v4_source_join_requirements.csv.gz`
- `DATA/derived/job45_execution_20260929/deterministic_guard_matrix.csv`
- `DATA/derived/job45_execution_20260929/liquidity_over_full_session_volume.csv`

## Source/provenance result

The official-source research and candidate matrix establish these bounded facts:

- Retained repository inputs contain the legacy daily OHLCV proxy, not event-time order-book/trade bytes. The bounded environment capability audit found no relevant available credential name and persisted no credential value.
- TWSE five-level disclosure history is published from 1992 with a two-month lag at NT$5,000 per month for internal use. It is a possible TWSE route, not acquired evidence.
- TWSE transaction/order histories start in 2006, cost NT$10,000 per month per product, and have a one-year availability restriction. Their exact needed scope and late-2025 availability must be confirmed before acquisition.
- Current TPEx disclosure/order/transaction listings begin 2022-11-01 at NT$5,000/NT$10,000/NT$10,000 per month. Exact 2017–2022-10 archival availability, custom price, format/revision history and licensed use are not published and require a dated custom confirmation.
- Official free daily prices, daily volume and corporate-action reference calculations are useful reconciliation inputs but cannot establish opening capacity, queue/fill feasibility or realized slippage.
- A five-level snapshot is not itself a guaranteed fill. Historical schema changes, auction flags, order/trade corrections, units, market transfers, corporate actions, fees/taxes and original-as-disseminated availability must be reconciled before `PIT_CERTIFIED` or executable status is claimed.

The list-price budget for all 108 TWSE depth months alone would be NT$540,000; this is not the recommended purchase quantity or a vendor quote. The minimum legal request must be derived from the actual order manifest and an official coverage/licence response. Payment alone would not close the early-TPEx, recent-log, unit or PIT gaps.

Primary evidence:

- `DATA/derived/job45_execution_source_unblock_20260929/source_research.md`
- `DATA/derived/job45_execution_source_unblock_20260929/source_candidate_matrix.csv`
- `DATA/derived/job45_execution_source_unblock_20260929/environment_capability.json`

## Prior replay evidence preserved

No prior research conclusion was overwritten. The previous matched screen remains research-only: the exact-target 10 bps sensitivity reported 25.4785% 2018–2025 geometric annual equivalent and no G shortfall, but nine orders exceeded even the same-day full-session proxy volume. The causal 5% prior-session-volume cap produced 76 G-shortfall sessions, and the inventory-cap variant produced 72. Those facts establish why a new source was needed; same-day final volume remains diagnostic and is not promoted into a decision-time rule. The assumed 10 bps cost remains uncalibrated.

## Blocked prerequisite

A complete, licensed, acquired and hashed TWSE+TPEx 2017–2025 execution-time source bundle for the actual fixed-V4 actions is absent. The bundle must establish applicable venue/date, opening or intended intraday executable price/liquidity, historical units and auction/odd-lot semantics, corporate-action/share reconciliation, fee/tax/slippage evidence, revision history, `available_at` and permitted processing use. It must also cover the TPEx pre-2022-11 requirement and any needed 2025 tail.

## Attempted in-envelope paths

1. Reused the exact fixed-V4 action ledger and prior matched guard matrix; no closed alpha research was reopened.
2. Searched the bounded retained catalogue/source manifests and repository filenames for a qualifying intraday, order, trade or order-book source. Only daily proxy evidence was present.
3. Performed a capability-only environment check for already-available TWSE/TPEx/vendor credentials. No relevant credential name was found; no credential value was read or recorded.
4. Evaluated free official TWSE/TPEx daily, rules and corporate-action sources. They cannot certify event-time opening liquidity/fills or calibrated slippage.
5. Evaluated first-party TWSE depth/order/trade and TPEx disclosure/order/trade products, including published coverage, units, access, price, licence restrictions and historical gaps.
6. Materialized all 425,116 exact source-join requirements and audited executable unit semantics. The engine's fractional inferred quantities prove that source acquisition alone does not yet define actual orders.
7. Retained the prior causal liquidity alternatives and their 76/72 G-shortfall results. No same-source parameter tuning can turn those failed cells into source-certified execution.

## Unattempted paths and disposition

- **Purchase/subscription/custom fulfilment:** not attempted because the ingress explicitly withholds payment authority. Published product pages are acquisition leads, not source bytes.
- **Account creation, checkout or new user credential:** not attempted because user action/new credential authority is withheld.
- **Vendor/exchange communication:** not attempted because no authorized external communication channel was supplied. A nonbinding exact coverage/licence quote is the next minimum action before any purchase.
- **Replay on the new source:** not attempted because no candidate source passed acquisition, coverage, licence, PIT and unit acceptance. Running the old proxy again cannot close this blocker.
- **Fractional-share rounding, odd-lot routing, timing change, V4/G/RED/lifecycle redesign:** not attempted because these change execution architecture or hard guards and require a separate user gate.
- **Broader unofficial/vendor scrape:** non-actionable without provenance, licence, historical revision/PIT proof and an authorized credential or purchase; it is not superior to the identified official route.
- **Freeze/production, Job5/6, 2026 outcomes or deletion:** prohibited and unnecessary for this decision.

## Exact evidence needed to unblock

1. A user-authorized acquisition/account route or proof of an already-owned qualifying entitlement, plus an official dated response listing exact TWSE and TPEx deliverable code-dates/windows, formats, price and licence for the source-join manifest.
2. Raw source bytes with immutable SHA256, acquisition timestamp, version/revision provenance, historical schemas and permitted processing scope.
3. Exact order-to-source joins for every required action: venue as of trade date, session/auction, timestamp, side, executable price/depth/trade quantity, share/lot units, correction status and `available_at`.
4. Corporate-action and market-transfer reconciliation with share inventory and cash payment dates; no adjusted-close substitution for executable cash or shares.
5. Dated historical fee/tax evidence and a source-grounded slippage bound; broker-specific commissions/minimums must be sourced or remain explicitly conservative assumptions.
6. A separately authorized execution-unit decision if integer lots/odd lots cannot reproduce V4 target weights while preserving cash, G, RED, no leverage and exact accounting.
7. Only after items 1–6 pass: the minimal matched fixed-V4 Track A/Track B replay, deterministic guard matrix, independent review, terminal Jev and exact-SHA CI.

## No other productive in-envelope path

Every remaining path either needs payment/account/credential or external coverage confirmation, lacks the required historical bytes/PIT/licence, or changes protected execution architecture/hard guards. Repeating the legacy daily-volume replay cannot add execution-time evidence; tuning around source failure is prohibited; free daily and corporate-action sources cannot prove fills; and an official product catalogue cannot substitute for delivered records. Therefore no authorized productive path remains inside this ROADMAP_JOB lock. The lawful terminal disposition is `BLOCKED` at `JOB45SRC`, with V4 preserved as `PIT_PROXY_RESEARCH_ONLY` and no execution finalist adopted.

## Independent semantic review

`PASS`. The independent read-only review recomputed the 425,116-row coverage and join integrity, verified the corrected classification (425,110 fractional, five numerical-dust, one 200-share action and zero ordinary-lot multiples), confirmed the float-share engine description, and found the source-blocked disposition, path exhaustion, no-rerun decision and 2026 seal supported. No unresolved semantic/spec finding remains.

## Scope seals

- `JOB4_RESEARCH_BASELINE_V4` preserved; Job3/Job4 alpha research not reopened.
- `no_execution_finalist_adopted: true`
- `freeze_authorized: false`
- `production_promotion_authorized: false`
- `job5_authorized: false`; `job6_authorized: false`
- `uses_2026_outcomes: false`
- no quarantine/archive deletion
