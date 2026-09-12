# JOB38 TW-G3 Integrity Repair

Status: `JOB38_TWG3_INTEGRITY_REPAIR_COMPLETE`
Task ID: `JOB38-TWG3-INTEGRITY-REPAIR-20260912`

## Scope outcome

TW-G3 preserves the existing tuned 69-slot architecture, original weights, pool budgets, and frozen engine. It repairs integrity classification rather than retuning or reducing the model.

- Canonical authority: `MODEL/TW_G/TW_G3_INTEGRITY_REPAIR_CONTRACT.md`.
- Machine-readable 69-slot authority: `MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv` (SHA256 `2d890242c7b87ed09e298b09e04e545acce3848a05caf5f1e7258ca8cf5fa623`).
- TW-G3 deterministic replay: `DATA/derived/tw_g_job1/historical_daily_foundation_twg3_20260913/`.

## Semantic integrity

- 56 `ORIGINAL_OK`, 2 `PROXY_ALLOWED`, 1 `FORMULA_SPEC_GAP`, 1 `REPAIR_REQUIRED`, and 9 `SEMANTIC_BREAK` slots.
- `P1.6`, `P3.9`, `P4.4b`, `P5.2`, `P5.4`, `P5.6`, `P5.7`, `P5.9`, `P6.6`, `P6.8`, and `P7.10` are fail-closed in materialization. Retained current series are sidecar evidence only and cannot occupy the original tuned slots.
- `P2.3` and `P6.7` are explicitly traceable allowed proxies. `P7.6` retains its frozen original slot/formula with its TXO/TX hedge-demand contamination limitation recorded; it remains data-pending.
- `P1.16` is relabeled `Overnight Downside Gap Shock`; its formula is unchanged.

## Source/PIT integrity and replay

The deterministic 2,194-decision-date replay reports 33 `PIT_CERTIFIED_MATERIALIZED` slots, 11 `SEMANTIC_FAIL_CLOSED_NA` slots, and 25 `EXECUTABLE_ORIGINAL_CONTRACT_PENDING_ACQUISITION` slots.

All 36 unresolved/fail-closed slots are classified `ACQUISITION_OR_MATERIALIZATION_GAP`; there are zero `STRUCTURAL_NOT_ELIGIBLE` reclassifications. Each remains date-level `NA` and remains visible in the denominator. The replay matrix SHA256 is `3eb96cb6cb462f7b14c8661b00f641a04cbc37c1ff9f2b43185c20e6faa48d4f`; deterministic replay evidence is SHA256 `3d26d69748c412ff7c83a87889fb1aed26ca1f375acba05cda4ef87a0ae8c0ca`.

This is a semantic/source/PIT integrity completion, not data-completeness closure and not a performance or production promotion.

## Frozen-engine proof

`CODE/tw_g/engine.py` hash matches the RUNNING base `177baec`: `405126a0d84a8ee33458b5953b0c6b4abeb1225a`. No intentional engine drift occurred.

## Verification

- 86 focused TW-G source/materialization/engine/PIT/integrity tests: PASS.
- Full 2,194-date deterministic replay: PASS.
- Repository ownership audit: PASS, no violations.
- Scoped Rule Audit: PASS, `Total Unresolved = 0`.

## Boundaries preserved

No 2026 outcomes, PnL, performance selection, weights, thresholds, pool budgets, state transitions, allocation, NAV, release logic, Monster50, Rapid20 alpha, or Job2 were changed. Job2 remains unauthorized and 2026 remains sealed.
