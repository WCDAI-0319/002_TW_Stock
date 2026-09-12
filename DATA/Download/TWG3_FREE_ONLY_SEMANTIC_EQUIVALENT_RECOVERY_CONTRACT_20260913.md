# JOB45 — TW-G3 free-only semantic-equivalent recovery contract

Task: `JOB45-TWG3-FREE-ONLY-SEMANTIC-EQUIVALENT-RECOVERY-20260913`
Mainline: `JOB1`
Period: `2017-01-01` through `2025-12-31`
Spend: `NT$0`

## Goal

Reopen all 39 `HARD_BLOCKED` entries from JOB44 and recover as many as possible using free **semantically equivalent substitutes**. Preserve each original slot's economic/market meaning, pool role and risk direction. A different free source, provider, archive, measurement implementation or deterministic unit/scale mapping is allowed when it measures the same underlying construct.

Do not redesign TW-G into a different model. Do not stop merely because the exact original source/formula is unavailable if a legitimate equivalent route remains.

## Semantic-equivalence gate

A substitute is canonical-eligible only when all are documented before any downstream performance comparison:

1. same underlying economic/market construct;
2. same risk direction;
3. compatible population/universe or an explicit construct-preserving mapping;
4. compatible observation frequency, publication lag and decision-time availability;
5. deterministic unit/scale/aggregation transformations preserve meaning;
6. defensible 2017–2025 PIT/vintage/revision treatment for the promoted interval;
7. reproducible provenance, normalization and deterministic replay;
8. no material construct drift.

Registry classes:
- `EXACT_ORIGINAL`
- `SEMANTIC_EQUIVALENT`
- `NEAR_PROXY_OR_DIFFERENT_CONSTRUCT`

Near proxies remain research-only/sidecar and cannot inherit canonical slot identity or weight.

When several equivalent candidates qualify, choose by semantic fit, PIT/provenance quality, coverage and replay quality — never by returns or PnL.

## Scope

Start from:
- `RESULTS/JOB44_TWG3_ACTIONABLE_QUEUE_20260913.json`
- `RESULTS/JOB44_TWG3_69_SLOT_INTERVAL_MATRIX_20260913.json`
- `RESULTS/JOB44_TWG3_SOURCE_FAMILY_ACTION_REGISTRY_20260913.json`

Reopen every JOB44 row with `terminal_state = HARD_BLOCKED`, including source gaps, formula/specification gaps and blocked historical extensions.

The 30 fully certified rows remain incumbents, except a newly accepted shared family may extend a shortened certified interval without weakening existing evidence.

## Execution

Build a 39-row queue with final states:
- `ACTIONABLE_NOW`
- `CERTIFIED_EXACT`
- `CERTIFIED_EQUIVALENT`
- `HARD_BLOCKED_FREE_ONLY`
- `ACCESS_BLOCKED`

The semantic-equivalence authorization itself is a reopen condition. Targeted new discovery is allowed because the acceptance rule changed.

Process source-family-first: acquire/normalize once, then fan out to every legitimate consumer. Reuse JOB39–JOB44 evidence and retained caches first.

Eligible free evidence may include official/public archives, academic or university datasets, central-bank/statistical releases, exchange/regulator/company filings, auditable institutional free data, and high-quality third-party sources that satisfy the existing source-acceptance policy.

Use public/authorized access only.

## Parallel domains

Use three isolated domains plus one coordinator when supported:

- Agent A: P1/P2/P3/P7 market, microstructure, valuation, breadth, concentration, foreign/margin/crowding, derivatives, IPO/speculation.
- Agent B: P4/P5/P6 fundamentals, filings, revenue, margins, capex, macro, consumer/household, rates and SME/corporate stress.
- Agent C: semantic-equivalence adjudication for formula/construct gaps, including P1.6, P3.9, P4.4b, P5.2/P5.4/P5.6/P5.7/P5.9, P6.6/P6.8 and P7.10.
- Coordinator: owns semantic acceptance, source independence, PIT/vintage/universe gates, canonical promotion, interval accounting, replay and final closure.

Agents propose; coordinator promotes.

## Formula / implementation authority

Within a slot, the executor may replace or reconstruct the measurement implementation if semantic equivalence passes. Allowed examples include:
- equivalent published series;
- equivalent numerator/denominator definitions;
- equivalent market-segment aggregation;
- deterministic unit conversion, rebasing or standardization;
- publication-lag alignment;
- PIT-safe rolling/statistical implementation needed to express the same construct.

The executor may update slot documentation, code, source/integrity manifests and replay artifacts for certified equivalents.

JOB45 must not silently change:
- underlying slot construct;
- slot identity or pool role;
- slot weight or pool budget;
- G state thresholds or engine logic.

If a candidate requires those changes, classify it `NEAR_PROXY_OR_DIFFERENT_CONSTRUCT` rather than promote it.

## Research-integrity controls

- Do not use 2026 outcomes, returns, PnL or Job2 results to choose substitute definitions/sources/formulas.
- Keep 2026 sealed as holdout during substitution design/certification.
- No survivorship, revision or taxonomy look-ahead.
- Missing observations remain `NA` unless genuinely recovered.
- Use public/authorized access only.

## Source acceptance and canonical policy

Continue `MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md` for source quality, independence, provenance and PIT. JOB45 changes only the semantic gate from exact-original-only to exact-original **or certified semantic-equivalent**.

Create/update canonical policy:
- `MODEL/TW_G/TW_G3_SEMANTIC_EQUIVALENCE_POLICY.md`

It must define exact vs equivalent vs near-proxy, evidence requirements, outcome-selection prohibition and allowed deterministic transformations.

## Required outputs

1. `RESULTS/JOB45_TWG3_FREE_ONLY_SEMANTIC_EQUIVALENT_RECOVERY_20260913.md`
2. Machine-readable 39-row reopened queue.
3. Candidate/equivalence registry with target construct, substitute definition, semantic mapping, source tier, PIT/vintage/provenance, interval and outcome.
4. Source-family registry with acquisition/reference evidence and consumers.
5. Updated 69-slot integrity/interval matrix showing exact vs equivalent canonical status.
6. Canonical semantic-equivalence policy and justified manifest/source changes.
7. Raw/normalized/replay artifacts for every newly certified substitute/interval.
8. Before/after materialized-slot count and P1–P7 date-level coverage.
9. Exact remaining free-only blockers/reopen conditions.
10. Proof of zero intentional weight/pool-budget/G-engine drift.

## Completion

`COMPLETE` requires:
- all 39 reopened rows adjudicated under the new rule;
- every currently actionable free exact/equivalent route executed through certification or rejection;
- zero `ACTIONABLE_NOW` rows;
- every promotion labeled `EXACT_ORIGINAL` or `SEMANTIC_EQUIVALENT` with semantic/PIT/provenance/replay proof;
- near proxies remain non-canonical;
- deterministic replay passes for canonical changes;
- before/after coverage reported;
- focused rule audit/workspace hygiene completed;
- terminal checkpoint pushed to `main` and matching dispatch ACK published.

If a row has no qualifying free equivalent route after bounded exhaustive work, classify it `HARD_BLOCKED_FREE_ONLY` and continue the remaining queue.

## Completion enum

`JOB45_TWG3_FREE_ONLY_SEMANTIC_EQUIVALENT_RECOVERY_COMPLETE | JOB45_TWG3_FREE_ONLY_SEMANTIC_EQUIVALENT_RECOVERY_BLOCKED | JOB45_TWG3_FREE_ONLY_SEMANTIC_EQUIVALENT_RECOVERY_FAILED`
