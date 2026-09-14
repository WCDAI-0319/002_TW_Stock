# TW-G3 semantic-equivalence policy

Owner: `MODEL/TW_G/`
Effective task: `JOB45-TWG3-FREE-ONLY-SEMANTIC-EQUIVALENT-RECOVERY-20260913`
Scope: this policy reopens frozen original slots only for an evidence-backed measurement implementation that is semantically equivalent. It does not change a slot's economic or market construct, identity, risk direction, pool role, weight, pool budget, G thresholds, or G-engine behavior.

## Classification

| Class | Meaning | Canonical treatment |
| --- | --- | --- |
| `EXACT_ORIGINAL` | The original construct, measurement definition, source lineage, and required timing are recovered. | Eligible when all source/PIT/provenance/replay gates pass. |
| `SEMANTIC_EQUIVALENT` | A different free source, provider, archive, measurement implementation, or deterministic transformation measures the same underlying construct with the same risk direction, compatible population and decision-time meaning. | Eligible only when the complete equivalence and source gates below pass. |
| `NEAR_PROXY_OR_DIFFERENT_CONSTRUCT` | A related, correlated, broader/narrower, differently timed, differently populated, or otherwise non-identical construct. | Research-only sidecar; never inherits the slot identity or weight. |

## Equivalence gate

Before a substitute is canonical, record its target slot, original construct, substitute definition, source identity/lineage, and an explicit mapping that proves all of the following:

1. The substitute measures the same economic or market construct, not merely a correlated condition.
2. Its stress/risk direction matches the original slot.
3. Its population or universe is compatible, or a deterministic documented mapping preserves the original population meaning without survivorship or taxonomy look-ahead.
4. Observation frequency, release/publication lag, revision/vintage treatment, and eligible decision time are compatible with the frozen slot role.
5. Any unit conversion, rebasing, standardization, aggregation, denominator alignment, or publication-lag alignment is deterministic and meaning-preserving.
6. The promoted interval has defensible 2017–2025 coverage, source provenance, raw hash/reference, schema/units, available-at rule, and revision treatment.
7. Normalization and full deterministic replay pass without changing the frozen G engine.
8. The definition and candidate selection use no 2026 outcome, return, PnL, Job2, allocation, sizing, NAV, optimization, or downstream performance information.

Failure of any item fails closed to `NA` for the affected interval. A public current table, a similar narrative series, a current-membership universe, or a revised historical panel alone is insufficient.

A semantic equivalent maps every defined original component, population, sign, cadence, and decision-time rule one-to-one. It may change only source, unit, documented aggregate, standardization, or publication alignment. An undefined component, threshold, risk direction, or horizon cannot be invented by this policy. A candidate that substitutes a different participant population, instrument, event taxonomy, outcome-versus-expectation state, or omits/adds a material component is `NEAR_PROXY_OR_DIFFERENT_CONSTRUCT`.

## Allowed implementation changes

When the equivalence gate passes, a slot may use an equivalent published series, compatible numerator/denominator aggregation, source/provider replacement, deterministic unit/scale conversion, rebasing, standardization, or conservative publication-lag alignment. Each change must be documented in the equivalence registry before materialization.

No substitute may alter the underlying construct, risk direction, slot identity, pool role, slot weight, pool budget, or G state/engine logic. A candidate needing any such change is `NEAR_PROXY_OR_DIFFERENT_CONSTRUCT`.

## Source and replay controls

`MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md` remains controlling for Tier A/B/C/D source quality, upstream independence, provenance, historical availability, versioning, revisions, and canonical promotion. This policy adds the semantic gate; it does not relax any source/PIT requirement.

Every promotion must record its classification, semantic mapping, source tier, URLs/references, acquisition time, raw hash, valid interval, available-at/vintage rule, revision treatment, source/universe mapping, deterministic normalization result, and replay evidence. Near proxies remain sidecars and must not change canonical coverage.

`DATA/PROJECT_DATA_TRUST_POLICY.md` adds a project-wide forward-PIT classification only; this semantic continuity policy remains an independent, non-relaxed promotion gate.
