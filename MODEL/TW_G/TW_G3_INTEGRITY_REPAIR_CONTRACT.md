# TW-G3 Integrity Repair Contract

Status: `JOB38_ACTIVE_INTEGRITY_REPAIR`

Authority: this is the canonical promotion of the approved `JOB38-TWG3-INTEGRITY-REPAIR-20260912` delta. The frozen 69-slot architecture, weights, pool budgets, state engine, and missing-is-NA behavior remain owned by `TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md`.

## Integrity rule

Each original slot has independent `semantic_integrity` and `source_pit_integrity` in `TW_G3_SENSOR_INTEGRITY_MANIFEST.csv`. A source-complete series does not establish semantic compatibility, and semantic completeness does not establish PIT coverage.

Unlisted slots retain their original formula and weight. No 2026 outcome, PnL, allocation, NAV, Job2, threshold, weight, pool, or engine change is authorized.

## Required treatments

- `P3.9`, `P4.4b`, `P5.2`, `P5.4`, `P5.6`, and `P5.7` are fail-closed for the original slot until their specified original semantics are reproducibly PIT-safe. Their existing replacements are sidecar evidence only.
- `P2.3` and `P6.7` are explicitly allowed proxy inheritance; their source/PIT certification remains independent.
- `P5.9`, `P6.8`, and `P7.10` are sidecar-only near proxies unless the original construct is recovered.
- `P1.6` is fail-closed until exact swing/breakout semantics are uniquely reproducible. `P1.16` retains its frozen formula under the narrower label `Overnight Downside Gap Shock`.
- `P6.6` is fail-closed while its NMI component is nonconforming; recovery must target consumer/household confidence. `P7.6` retains its frozen formula only with recorded TXO/TX hedge-demand contamination and no redesign.

## Data boundary

`STRUCTURAL_NOT_ELIGIBLE` means an observation did not exist at the decision point. An otherwise required but unrecovered observation is an `ACQUISITION_OR_MATERIALIZATION_GAP`, remains `NA`, and stays in the coverage denominator.

## Provenance

Approved task delta: `origin/gpt-dispatch:DATA/Download/TW_G3_INTEGRITY_REPAIR_CONTRACT_20260912.md` at dispatch input blob `f4ea1bd818d35886f264b0dbc151a670915b5542`.
