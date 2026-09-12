# JOB42 — TW-G3 Evidence-Tier Dual-Track Recovery Contract

Task: `JOB42-TWG3-EVIDENCE-TIER-DUAL-TRACK-RECOVERY-20260913`
Mainline: `JOB1`
Period: 2017-01-01 through 2025-12-31
User decision: official data is preferred but no longer mandatory; this task remains **NT$0 / free-access only**.

## Goal

Recover as much legitimate TW-G3 historical coverage as possible without changing the already-tuned 69-slot architecture. Run two coordinated tracks:

- **Track A — source recovery:** recover the 25 original-semantics source-gap slots, and opportunistically fill missing date intervals of already-materialized slots when the same certified source family supplies them.
- **Track B — semantic recovery:** audit the 11 fail-closed semantic slots and restore only their exact original meaning when that meaning and its historical evidence are uniquely reproducible. No substitute sensor design is allowed.

The success metric is not raw row count. It is the number and date coverage of slots that become reproducibly PIT-safe under the frozen original contract.

## Source acceptance policy

Canonical source policy for this task is:

> `OFFICIAL_PREFERRED + VERIFIED_NON_OFFICIAL_FALLBACK`

Source tiers:

- **Tier A — official primary source.** Eligible for canonical use when semantic, PIT, provenance, coverage and replay checks pass.
- **Tier B — high-quality institutional/vendor/archive source** with documented lineage and historical timestamps/versioning. May be canonical without an official overlap only when its upstream identity, as-of timing, revision behavior, acquisition provenance and deterministic replay are independently auditable.
- **Tier C — high-quality aggregator/third-party source.** Canonical only when at least two genuinely independent evidence chains agree over a meaningful overlap and both pass PIT/provenance checks. Two sites sharing one upstream feed count as one source.
- **Tier D — dumps, anonymous mirrors, Kaggle/GitHub/forum datasets, or sources without defensible provenance.** Research-only; never canonical.

Cross-validation rule:

1. If an official overlap exists, compare candidate data against it.
2. If no official historical overlap exists, official comparison is **not required**.
3. Tier C must instead satisfy independent-evidence consensus.
4. Tier B may stand alone only under the stronger lineage/PIT audit above.
5. Any unresolved revision, survivorship, timestamp, universe, or upstream-independence ambiguity is fail-closed.

Source quality affects source certification only. **Do not change original slot weights because a source is Tier B/C.**

## Certification gate

Every candidate source/series must be scored on at least:

- semantic identity / formula-input compatibility;
- source identity and upstream independence;
- historical availability / decision-time PIT safety;
- release/revision policy and vintage contamination;
- 2017-2025 valid interval and missingness;
- listing/universe survivorship handling where applicable;
- schema stability and unit consistency;
- cross-source agreement when required;
- raw artifact hash + source URL/reference + acquisition timestamp;
- deterministic normalization/materialization/replay.

Terminal source status is exactly one of:

- `CERTIFIED`
- `PROVISIONAL_RESEARCH_ONLY`
- `REJECTED`

No "close enough" promotion.

## Track A — source-gap recovery

Primary 25 original-semantics source-gap slots:

- P1.7, P1.8, P1.9, P1.10, P1.11, P1.12, P1.13, P1.14, P1.15
- P3.8
- P5.1, P5.3, P5.5, P5.8
- P6.1, P6.3
- P7.1, P7.2, P7.3, P7.4, P7.5, P7.6, P7.7, P7.8, P7.9

Priority/source-family order:

1. Taiwan market/universe/price/market-cap family: P1.7-P1.15, P7.3, P7.4, P7.7.
2. Foreign/margin/crowding family: P3.8, P7.5, P7.9.
3. Corporate fundamentals PIT family: P5.1, P5.3, P5.8, P7.8.
4. Taiwan macro historical family: P5.5, P6.1, P6.3.
5. Valuation/derivatives family: P7.1, P7.2, P7.6.

For each family: discover/certify the source once, acquire/normalize once, then fan out to every legitimate consumer. Do not repeat source discovery or parsing sensor-by-sensor.

### Partial-interval blind spot

The current `33 PIT-certified materialized slots` count does **not** imply full 2017-2025 coverage for every slot. While a source family is already open, inspect shortened valid intervals of existing materialized slots and fill them when the same newly certified source legitimately supplies the missing dates. Do not create a separate unbounded discovery campaign solely for these tails, and do not relabel uncovered dates as structural ineligibility.

## Track B — 11 semantic-gap recoverability audit

The 11 slots are:

- P1.6 `hh_hl_breakout_failure`
- P3.9 `foreign_tx_futures_positioning`
- P4.4b `forward_policy_trajectory`
- P5.2 `eps_revision_breadth`
- P5.4 `guidance_orders`
- P5.6 `semiconductor_demand_utilization`
- P5.7 `capex_growth`
- P5.9 `customer_financing_quality`
- P6.6 `consumer_household_confidence`
- P6.8 `bankruptcy_sme_stress`
- P7.10 `funding_mismatch`

Treatment classes:

### B1 — contract-recoverable
- P1.6: recover the exact historical swing/breakout semantics only if prior design/research evidence makes the definition unique. Existing TAIEX OHLC may then be used. No outcome-based choice among candidate formulas.

### B2 — original-data recoverable
- P3.9, P5.7, P6.6, P6.8: seek data matching the already-frozen original meaning. Existing sidecars may be evidence but may not occupy the original slot.

### B3 — hard semantic/PIT
- P4.4b, P5.2, P5.4, P5.6, P5.9, P7.10: search only for contemporaneous evidence that truly reconstructs the original construct. If exact meaning or PIT history cannot be established, remain fail-closed.

Track B may recover original semantics; it may **not redesign** sensors, invent new formulas, choose proxies based on downstream performance, or retune weights/thresholds.

## Parallel execution design

Use three isolated research domains plus one coordinator where the executor supports parallel agents; otherwise preserve the same domain separation sequentially.

- **Agent A — market/microstructure:** Track A market/universe, foreign/margin/crowding, valuation/derivatives families.
- **Agent B — fundamentals/macro:** Track A corporate fundamentals + Taiwan macro families.
- **Agent C — semantic recovery:** all 11 Track B slots, with exact-original-semantics evidence only.
- **Coordinator — integration/certification:** owns source-independence checks, PIT gate, duplicate-source detection, manifest integration, replay, coverage accounting and final Rule Audit. Research agents must not independently promote canonical status.

Agents may write scoped task artifacts/TEMPORARY evidence, but only coordinator-integrated results may update canonical TW-G3 source/semantic state.

## Required outputs

Publish durable results including:

1. `TW_G3_SOURCE_ACCEPTANCE_POLICY` — canonical policy documenting Tier A/B/C/D and promotion gates.
2. Source-family certification registry: source identity, upstream, tier, independence evidence, URLs/references, hashes, acquisition/as-of timestamps, revision policy, valid intervals and status.
3. Track A recovery matrix for all 25 primary source gaps plus any same-family partial-interval fills.
4. Track B 11-slot recoverability matrix showing `RECOVERED_EXACT_ORIGINAL`, `PROVISIONAL_RESEARCH_ONLY`, or `FAIL_CLOSED_SEMANTIC` with evidence.
5. Updated 69-slot integrity manifest only for changes fully justified by this contract.
6. Deterministic replay artifacts for every newly promoted slot/interval.
7. Before/after coverage accounting at both:
   - slot level; and
   - decision-date/valid-interval level.
8. Final unresolved dependency/closure registry with precise reopen conditions, so future jobs do not re-search exhausted source families.

## Hard boundaries

- Total spend `NT$0`; no paid purchase, subscription, quote, paid trial, checkout or payment.
- Non-official is allowed only under the Tier B/C certification rules above.
- Do not bypass Anti-DDoS/anti-bot controls or use unauthorized access methods.
- Preserve all 69 slots, original weights, pool budgets, PoolRisk, CoverageFactor, velocity/acceleration, Yellow/Orange/Red rules, Pressure, P1×P3 coupling and Recovery behavior.
- Existing approved proxy inheritances P2.3/P6.7 remain unchanged unless separately proven invalid; do not add new proxy inheritance in this task.
- Existing sidecars remain sidecars unless exact original semantics are recovered.
- No downstream return/PnL/performance/2026 outcomes may select sources, formulas or semantics.
- No Job2, allocation, sizing, NAV, optimization, alpha tuning, Monster50/Rapid20 redesign, or release/performance research.
- Missing required observations remain `NA`; do not convert acquisition/materialization gaps into `STRUCTURAL_NOT_ELIGIBLE` to inflate coverage.
- Do not intentionally change G engine behavior. If engine changes appear necessary for source integration, stop and report before changing it.
- Create the required scoped Backup before canonical mutation; finish with Temporary Sweep / workspace hygiene.

## Acceptance

- Official-only is no longer treated as a canonical hard gate; the Tier A/B/C/D evidence policy is explicit and auditable.
- All 25 source-gap slots are assessed once under source-family-first recovery, with no per-sensor duplicate discovery.
- All 11 semantic-gap slots are audited against exact original meaning; none is promoted by "similar" proxy substitution.
- Tier C promotions demonstrate two truly independent evidence chains; common-upstream duplicates are rejected as one chain.
- Tier B single-source promotion, if any, has strong auditable lineage, PIT timing, revision and replay evidence.
- Newly recovered data has hashes, provenance, valid intervals and deterministic replay.
- Before/after slot counts and date-level coverage are both reported; partial historical intervals are not hidden by slot-level counts.
- Frozen architecture/weights/thresholds/engine show zero intentional drift.
- Focused tests/replays, workspace hygiene and Rule Audit pass, or terminal state names only precise blockers.
- Push terminal checkpoint to main and publish terminal dispatch ACK.

## Completion enum

`JOB42_TWG3_EVIDENCE_TIER_DUAL_TRACK_RECOVERY_COMPLETE | JOB42_TWG3_EVIDENCE_TIER_DUAL_TRACK_RECOVERY_BLOCKED | JOB42_TWG3_EVIDENCE_TIER_DUAL_TRACK_RECOVERY_FAILED`
