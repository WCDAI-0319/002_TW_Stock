# TW_G3 Integrity Repair Contract v0.1

Status: GPT-approved dispatch input
Date: 2026-09-12
Scope: Job1 TW-G integrity repair only

## Identity
TW_G3 is NOT a new model. It is the existing tuned 69-slot TW-G architecture with semantic/source/PIT integrity repaired.

Frozen architecture must remain unchanged unless a later task explicitly authorizes retuning:
- 69 sensor slots and original sensor weights
- pool budgets P1-P7 = 25/15/20/12/12/8/8
- PoolRisk = 0.70 * WeightedMean + 0.30 * Top2Tail
- coverage/confidence/state rules
- percentile, velocity, acceleration semantics
- Yellow/Orange/Red/Pressure logic
- Single-Pool Collapse / Cross-Pool Fast Red
- P1 x P3 coupling
- Recovery Wave 2
- missing=NA, never zero/favorable fill

Primary canonical authority remains MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md. This file supplies only the GPT-approved integrity-repair delta.

## Integrity model
Every sensor must have two independent statuses:
1. semantic_integrity: ORIGINAL_OK | PROXY_ALLOWED | REPAIR_REQUIRED | SEMANTIC_BREAK | FORMULA_SPEC_GAP
2. source_pit_integrity: COMPLETE | PARTIAL | PENDING | IRREDUCIBLE

Semantic OK does not imply source completeness. Source completeness does not imply semantic correctness.

Default rule: sensors not listed in the exception registry retain original semantics/formula/weight and require only PIT/source completion as applicable.

## Exception registry

### Restore original semantics / do not let current replacement inherit original tuned slot
- P3.9 Foreign TX futures positioning: current Put/Call OI replacement is a semantic break. Restore foreign institutional TX futures positioning/OI. If no reproducible PIT source is available, fail-closed NA. Put/Call OI may remain sidecar evidence only.
- P4.4b Forward policy trajectory: current US2Y-minus-Fed-target replacement is a semantic break and reuses P4.2/P4.4a ingredients. Restore historical SEP/dot forward-policy PIT. If unavailable, fail-closed NA.
- P5.2 EPS revision breadth: actual EPS momentum is not analyst revision breadth. Restore contemporaneous analyst revision/consensus snapshots. If unavailable, fail-closed NA.
- P5.4 Guidance/orders: PMI new-orders/outlook is not company guidance/orders. Restore original construct or fail-closed NA. PMI panel may be retained as sidecar evidence, not P5.4 slot materialization.
- P5.6 Semiconductor demand/utilization: electronic export orders are not utilization/demand. Restore original construct or fail-closed NA. Electronic export-orders panel may remain sidecar only.
- P5.7 Capex growth: capex-growth-minus-revenue-growth is overbuild intensity, not original capex growth. Restore pure original capex-growth semantics. Existing overbuild series may remain sidecar only.

### Proxy inheritance explicitly allowed
- P2.3 Global funding stress: OFR funding-stress component is allowed because the original contract permits a certified funding-stress proxy/splice. Preserve slot/weight subject to PIT/source certification.
- P6.7 Household delinquency: credit-card delinquency is allowed within the original banking/credit-delinquency definition. Preserve slot/weight; repair historical coverage separately.

### Near proxies that may be retained as sidecar but must not silently occupy original tuned slot
- P5.9 Customer/financing quality: AR/DSO stress is narrower; keep sidecar unless original semantics can be reproduced.
- P6.8 Bankruptcy/SME stress: bounced-check stress is related but not equivalent to bankruptcy/business closure; keep sidecar unless original semantics can be reproduced.
- P7.10 Funding mismatch: corporate-liquidity-gap replacement is related but not proven equivalent; keep sidecar unless original semantics can be reproduced.

### Formula/spec treatment without retuning
- P1.6 HH/HL breakout failure: recover/freeze exact swing and breakout-failure semantics. If unique reproducible semantics cannot be established from authority/evidence, fail-closed NA; do not invent/tune a new formula.
- P1.16 Gap/liquidity disorder: do not change current tuned formula. Narrow canonical semantic label/description to Overnight Downside Gap Shock so the name matches what the formula actually measures.
- P6.6 Consumer: card-spend component may remain, but NMI outlook is not consumer confidence. Repair toward the original consumer/household-confidence contract; otherwise fail-closed NA for the nonconforming component/slot according to existing validity rules. Do not retune weights.
- P7.6 Options/warrant speculation: do not redesign/tune formula in this task. Record hedge-demand contamination of TXO/TX as a known limitation; source/materialization may proceed under existing frozen formula only if current contract permits it.

## Source/PIT repair rule
For all other sensors, preserve original formula and weight. Repair missing 2017-2025 PIT history without using downstream performance.

Distinguish:
- STRUCTURAL_NOT_ELIGIBLE: the observation truly did not exist / was not eligible at that historical decision point.
- ACQUISITION_OR_MATERIALIZATION_GAP: the observation should exist under the contract but the project has not recovered/materialized it.

Do not shrink coverage denominators merely because the current materialized panel starts late. Missing acquisition is NA and must remain visible.

## Hard prohibitions
- no 2026 outcome use
- no PnL/downstream-performance-based sensor or replacement selection
- no weight/threshold/pool-budget retuning
- no new Stage Engine
- no reduction from 69 original slots to a Core-only model
- no Job2, NAV, allocation, Monster50/Rapid20 alpha changes
- no silent replacement inheritance without semantic approval

## Required deliverables
1. Canonical TW_G3 integrity-repair contract promoted under MODEL/TW_G/ (exact filename may follow repo convention).
2. Machine-readable 69-slot integrity manifest with at least: pool, sensor_id, original_semantics, original_weight, current_series_id, lineage_kind, semantic_integrity, source_pit_integrity, valid_from, valid_to, repair_action, evidence/source pointer.
3. Focused regression tests proving semantic-break replacements cannot occupy original slots without approval and frozen engine invariants remain unchanged.
4. Repaired source/materialization implementation for approved Phase B exceptions.
5. Historical PIT completion by bounded dependency/source-family units, with focused verification between units.
6. Final audit reporting semantic-clean count, source/PIT interval coverage, structural-vs-acquisition gaps, sidecar proxies, unresolved fail-closed slots, and explicit proof of zero frozen-engine drift.

## Acceptance
- all 69 original slots remain represented
- every slot has both semantic and source/PIT status
- no unapproved replacement occupies an original tuned slot
- semantic-break cases are restored or fail-closed NA
- approved proxies are explicitly marked and traceable
- source gaps are not disguised as structural ineligibility
- engine.py and frozen G behavior have zero intentional change
- focused TW-G tests and applicable governance/rule-audit gates pass
- terminal result clearly separates semantic completeness from data completeness
