# JOB44 — TW-G3 All Actionable Recovery Sweep Contract

Task: `JOB44-TWG3-ALL-ACTIONABLE-RECOVERY-SWEEP-20260913`
Mainline: `JOB1`
Period: 2017-01-01 through 2025-12-31
Spend: `NT$0`

## Goal

Perform one comprehensive sweep over every unresolved or shortened-history TW-G3 dependency and execute **all work that is currently free, authorized, technically actionable, and compatible with the frozen original contracts**. Do not split follow-up by pool or stop at a provisional label. The task ends only when the actionable queue is empty: every unresolved item is either certified/materialized, precisely hard-blocked, or genuinely requires user authorization.

This task covers the whole 69-slot TW-G3 integrity surface, with substantive work focused on:

- all 25 original-semantics source/acquisition gaps;
- all 11 semantic fail-closed / repair-required slots;
- shortened valid intervals among already-materialized slots where a concrete free source/reconstruction path exists;
- source-family dependencies and shared raw panels that can legitimately fan out across multiple sensors.

## Core execution rule — empty the actionable queue

Create a machine-readable queue before substantive execution. Every unresolved slot/interval/dependency must be classified as exactly one of:

- `ACTIONABLE_NOW`: at least one concrete free authorized acquisition, archive, reconstruction, provenance, vintage, PIT, universe, semantic-specification, normalization, cross-check, or replay step remains;
- `HARD_BLOCKED`: no further free authorized technical step remains under the current frozen contract; record exact blocker and exact reopen condition;
- `NEED_USER`: continuation requires one of the explicit user gates below;
- `CERTIFIED`: exact original semantics and source/PIT/replay gates pass for the stated valid interval.

`PROVISIONAL_RESEARCH_ONLY` is evidence quality, **not a terminal work-state**. If a provisional candidate has any remaining `ACTIONABLE_NOW` step, continue it in this same task.

A terminal `COMPLETE` is allowed only when **zero `ACTIONABLE_NOW` items remain**.

## Starting authority and anti-repeat baseline

Start from JOB42/JOB43 registries and closures. Reuse their URLs, hashes, samples, failed routes, first-party exports, retained caches, audited listing/lifecycle/industry chains, and exact reopen conditions. Do not restart generic source discovery and do not repeat a route merely because a different sensor consumes it.

However, a precise missing proof from JOB42/JOB43 (for example publication timestamp, vintage history, universe membership, upstream independence, revision chain, original formula evidence, or companion series) is an authorized research target. Search specifically for that missing proof across eligible free Tier A/B/C evidence, including public archival evidence, institutional repositories, historical PDFs, archived official pages, and genuinely independent third-party chains where permitted by the source-acceptance policy.

## Source acceptance policy

Use `MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md` unchanged:

- Tier A official primary source: canonical when semantic, PIT, provenance, coverage and replay pass.
- Tier B independently auditable institutional/vendor/archive source: may be canonical without official overlap only with strong lineage, historical availability/versioning, revision and replay evidence.
- Tier C high-quality third party: requires at least two genuinely independent evidence chains. Common-upstream mirrors count as one.
- Tier D dumps/anonymous mirrors/unverifiable datasets: research-only, never canonical.

Official overlap is preferred but not required where no official historical overlap exists.

## Scope by execution domain

### Domain A — Taiwan market / microstructure / cross-market panels

Own all actionable work for P1, P2, P3 and P7 market-data dependencies, including:

- P1.7–P1.15 source gaps and any same-family shortened P1 intervals;
- P2.5 shortened history if a same-family certified margin path can extend it;
- P3.8 source gap, P3.9 exact-original foreign-TX positioning if recoverable, and any same-family shortened intervals;
- P7.1–P7.10, preserving P7.6's frozen formula/hedge-contamination note and P7.10 exact-original-only rule;
- full TWSE/TPEx historical date-grid construction where accessible;
- point-in-time shares, market cap, cross-market membership, listing/lifecycle/industry joins, foreign flow/holding, margin, valuation, IPO/speculation and concentration inputs;
- use the already-audited listing/lifecycle/industry chains rather than rebuilding them.

The authentic JOB43 TWSE/TPEx samples must not remain merely sampled if the same public route supports bounded historical expansion. Expand as far as free authorized access permits, hash raw evidence, and determine the exact valid interval. If publication/vintage evidence is the remaining blocker, target that proof specifically rather than abandoning the whole family.

### Domain B — fundamentals / macro / releases

Own all actionable work for P4, P5 and P6 source/PIT dependencies, including:

- all P5.1–P5.9;
- P6.1, P6.3, P6.6, P6.8 and shortened materialized P6 intervals where concrete routes exist;
- shortened P4 intervals when a concrete public vintage/release route can extend them, plus P4.4b exact-original trajectory evidence;
- MOPS/TWSE OpenAPI/financial statements/monthly revenue first-publication and revision-aware reconstruction;
- MOEA/MOF/DGBAS/CBC/FSC and public historical release or attachment chains;
- NCU RCTED consumer confidence plus its exact frozen companion component;
- public archive / historical PDF / archived-page evidence when it can establish actual historical availability or versioning without weakening semantics.

Retrospectively corrected current tables are not PIT truth by themselves. Where current archives are corrected, actively seek contemporaneous publications, historical PDFs, archived official pages, institutionally preserved copies, or independent evidence chains before declaring the dependency hard-blocked.

### Domain C — exact semantic / specification recovery

Own all 11 semantic repair targets:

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

First search existing canonical/history/research evidence for the exact original construct or formula; do not choose among candidates using performance. If exact original meaning becomes uniquely reproducible, hand the required raw inputs to the appropriate source-family domain for PIT materialization. If exact meaning is not uniquely recoverable after targeted evidence review, record a `HARD_BLOCKED` formula/construct blocker with the exact evidence needed to reopen.

Existing sidecars remain sidecars unless exact original semantics are recovered. No new proxy inheritance.

## Partial-history sweep

The baseline `33 materialized` count hides shortened valid intervals. Build a 69-slot interval matrix from the canonical manifest and replay metadata. For every materialized slot whose valid interval does not cover its legitimate 2017–2025 availability window:

1. identify the exact missing interval and reason;
2. if an already-open source family or concrete free route can fill it, classify `ACTIONABLE_NOW` and execute;
3. if formula warmup or true decision-time nonexistence explains the interval, preserve that boundary;
4. never relabel an acquisition gap as structural ineligibility to inflate coverage.

Do not create unbounded discovery for otherwise complete slots; target only concrete interval gaps.

## Execution architecture

Use three isolated research domains plus one coordinator when supported; otherwise preserve the same separation sequentially.

- Agent A: Domain A market/microstructure/cross-market.
- Agent B: Domain B fundamentals/macro/releases.
- Agent C: Domain C exact semantic/specification recovery.
- Coordinator: owns the global actionable queue, duplicate-source/upstream checks, source-family deduplication, PIT/vintage gate, canonical promotion, interval accounting, deterministic replay, final manifest integration, and terminal proof that no `ACTIONABLE_NOW` item remains.

Research agents may produce task-scoped evidence but may not independently promote canonical state.

## Continuation behavior

Within this task, do **not** stop for:

- ordinary research uncertainty;
- one failed URL or one rejected source;
- one family being externally blocked while another actionable family remains;
- a provisional result that still has a concrete free validation step;
- a sensor failing when the same source family still has other legitimate consumers or intervals to process.

Record the closure, move to the next actionable item, and keep the queue draining.

## User gates — only these justify `NEED_USER`

Stop for user input only if continuation requires:

1. spending money, subscription, quote, paid trial, checkout, or paid account;
2. changing original sensor semantics, formula, weight, threshold, pool budget, proxy rule, or G-engine behavior;
3. opening Job2, 2026 outcomes, downstream performance, allocation, sizing, NAV, optimization, or release work;
4. bypassing anti-bot/anti-DDoS controls, using unauthorized credentials/access, or another security boundary;
5. resolving a genuine conflict between canonical authorities that cannot be decided by existing precedence rules.

A hard-blocked free-data dependency does not itself require user input; classify it and continue.

## Canonical promotion requirements

Any recovered slot or interval must have:

- exact original semantic/formula-input compatibility;
- source identity and upstream lineage;
- acquisition/reference URL and acquisition timestamp;
- raw hash/provenance record;
- historical available-at / publication / vintage evidence sufficient for PIT use;
- revision/survivorship/universe treatment where applicable;
- exact valid interval and missingness explanation;
- required independent cross-check under Tier rules;
- deterministic normalization/materialization and replay evidence.

If any required proof remains unresolved, do not promote.

## Required outputs

Publish durable outputs sufficient to prevent another fragmented recovery cycle:

1. `RESULTS/JOB44_TWG3_ALL_ACTIONABLE_RECOVERY_SWEEP_20260913.md` — one human report.
2. `RESULTS/JOB44_TWG3_ACTIONABLE_QUEUE_20260913.json` — every unresolved slot/interval/dependency, initial classification, actions taken, final state, blocker and reopen condition.
3. Source-family certification/action registry with upstream independence, URLs, hashes, valid intervals, PIT/vintage result and all consumers.
4. 69-slot before/after integrity + interval matrix, including the 25 source gaps, 11 semantic gaps and partial-history gaps.
5. Updated source/integrity manifests only for fully justified promotions.
6. Raw/normalized/replay artifacts for every promotion with deterministic hashes.
7. Before/after coverage at both slot level and decision-date/valid-interval level for P1–P7.
8. Final closure summary grouped only as `CERTIFIED`, `HARD_BLOCKED`, or `NEED_USER`, with **zero `ACTIONABLE_NOW`** at `COMPLETE`.

## Hard boundaries

- Total spend `NT$0`.
- No anti-bot bypass or unauthorized access.
- Preserve all 69 slots, original weights, pool budgets, PoolRisk, CoverageFactor, velocity/acceleration, Yellow/Orange/Red, Pressure, P1×P3 coupling and Recovery behavior.
- No new proxy inheritance.
- No source/formula/semantic choice based on downstream returns, PnL, 2026 outcomes or Job2 results.
- No Job2, allocation, sizing, NAV, optimization, alpha tuning, release/performance work, Monster50/Rapid20 redesign.
- Missing required observations remain `NA` unless actually recovered; never convert acquisition gaps into structural ineligibility merely to improve coverage.
- Do not intentionally change G engine behavior. If required, classify `NEED_USER` and continue all other actionable work first.
- Backup is required only where `CENTRAL/WORKSPACE_POLICY.md` and the Backup Skill actually require it; do not broaden backup/cleanup scope for ordinary data/research work.
- Use managed TEMPORARY only when intermediate evidence has recovery value; perform required Temporary Sweep/workspace hygiene before terminal checkpoint.

## Acceptance

- All 25 source gaps, all 11 semantic gaps, and all concrete shortened-history gaps are present in the global queue and receive a terminal classification.
- Every initial or newly discovered `ACTIONABLE_NOW` item is executed through all available free authorized steps before terminal state.
- No generic `PROVISIONAL_RESEARCH_ONLY` remains as a work-state at completion; it must resolve to certified evidence or a precise hard/user blocker while preserving its evidence-quality label if useful.
- Source-family-first processing prevents duplicate discovery/acquisition/parsing per sensor.
- Any canonical promotion satisfies exact semantics, PIT/vintage, provenance/hash, independence and deterministic replay gates.
- All seven pools report before/after slot and date-level coverage, including partial intervals.
- Frozen G architecture/weights/thresholds/engine show zero intentional drift.
- Focused verification and workspace hygiene pass or terminal state reports only precise unresolved execution blockers.
- `COMPLETE` requires the machine-readable queue to contain zero `ACTIONABLE_NOW` rows.
- Push the terminal checkpoint to main and publish matching terminal dispatch ACK.

## Completion enum

`JOB44_TWG3_ALL_ACTIONABLE_RECOVERY_SWEEP_COMPLETE | JOB44_TWG3_ALL_ACTIONABLE_RECOVERY_SWEEP_BLOCKED | JOB44_TWG3_ALL_ACTIONABLE_RECOVERY_SWEEP_FAILED`
