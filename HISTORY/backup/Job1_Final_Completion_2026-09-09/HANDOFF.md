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
- An official TWSE 2017-01-03 industry seed and 2017-2025 corporate-action event mirror were materialized with provenance; neither certifies Monster50's required industry intervals.
- Rapid20 D46 Fast/Max/Balanced and D62 D1/D3 follow-through formulas were recovered from Run One. Next-open Run Two replays select Max as the proxy candidate; no D62 overlay passed incrementally.
- The final Run One component authority map is attached. Monster50 D50-QUALITY/BALANCED are preserved coverage alternatives; D69 is Monster50 Weak/Addon-only and D72 C6 is Monster50 Weak-only. D73/D74 is non-PIT regression/freeze evidence, not a current source input.

## Final Tradeoff

Do not promote D31/D36 or D32/D36 historical thresholds: both were outcome-selected. Rapid20 is not rejected: its strongest reconstructed proxy is prior-year D32-style plus D46 Max, but it remains non-freezeable due to source status and deeper loss tails. Monster50 requires dated industry intervals for its controlling inputs; the user must supply/authorize that source or an explicit industry-free challenger. No core freeze or Job 2 has started.

## State Reconciliation

`RESULTS/JOB_1_MONSTER50_CONCLUSION_PACKAGE.md` remains a superseded lane-level checkpoint. The final Job 1 state is recorded in `RESULTS/JOB_1_CORE_TRADE_MODEL_FREEZE_CANDIDATE.md`.
