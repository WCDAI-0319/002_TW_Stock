# Handoff

## Latest Checkpoint

Status: `JOB_1_FINAL_TRADEOFF_AWAITING_USER_DECISION`

## Completed Work

- Run One remained read only.
- D21b through D36 were traced; the exact D31 Strong/Weak clauses and three Monster50 D36 exclusions are documented in `MODEL/Monster50/MONSTER50_CURRENT_INCUMBENT_SPEC.md`.
- `CODE/monster50/incumbent_reconstruction.py` reproduces the archival D31/D36 layer, rejects future outcomes and 2026 rows, and marks all output non-deployable.
- An archived D24 replay reproduces D36's 59 post-exclusion Monster50 entries across 26 active months.
- Nested legacy 2017-2025 OHLCV packages were inventory-checked and hashed without copying or mutating Run One. They are `PENDING_PROVENANCE`.
- `M50-R2-D31STYLE-V1` provides an unvalidated outcome-safe Monster50 incumbent-style candidate.
- An official TWSE 2017-01-03 all-market snapshot was materialized as `PIT_AMBER` with raw bytes/hash; it is not a full source certification.
- Current-definition inheritance is recorded for Monster50 and Rapid20.

## Final Tradeoff

Do not promote D31/D36 or D32/D36 historical thresholds: both were outcome-selected. Rapid20 has completed a quarantined research proxy plus D46 Fast replay and is rejected. Monster50 requires dated industry intervals for its controlling inputs; the user must supply/authorize that source or an explicit industry-free challenger. No core freeze or Job 2 has started.

## State Reconciliation

`RESULTS/JOB_1_MONSTER50_CONCLUSION_PACKAGE.md` remains a superseded lane-level checkpoint. The final Job 1 state is recorded in `RESULTS/JOB_1_CORE_TRADE_MODEL_FREEZE_CANDIDATE.md`.
