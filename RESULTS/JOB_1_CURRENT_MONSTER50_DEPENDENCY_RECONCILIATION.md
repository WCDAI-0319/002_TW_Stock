# Job 1 Current Monster50 Dependency Reconciliation

Status: `FORMAL_GATE_BLOCKED__RESEARCH_PROXY_EXECUTED`

## Current Generation

The current rebuilt Monster50 generation is `D31/D36 + D42/D43 + D44 + D69 + D72`. Its only direct-dependency authority is `MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json` (`MONSTER50-CURRENT-REBUILT-DEPENDENCIES-V1`, version `1.2.0`).

## Removed False Blockers

The D20 Type1 taxonomy, semiconductor split, industry multiplier ledger, and static taxonomy reconstruction path are `LEGACY_ONLY`. They remain traceability evidence but cannot become a hard gate requirement. The manifest loader rejects non-current gate requirements.

## Current Gate Result

The manifest-driven gate is `BLOCKED` only on these direct D31/D36 requirements:

1. `raw_market_and_benchmark`: the Run One OHLCV package is a complete research proxy, but original vendor/vintage, full 0050 history, and a certified benchmark convention remain external.
2. `dated_industry_membership`: the versioned reconstruction now covers all 3,766,335 protected presence rows in 2,276 intervals; its approved reconstruction status is not `PIT_CERTIFIED`.
3. `corporate_action_price_convention`: 9,002 official event rows support a 60-session raw-price quarantine, but do not establish an adjusted-price ledger or original publication vintage.

`fresh_select_entry_generator` is `RESOLVED`: `M50-R2-D31STYLE-V1` has a fixed, strictly-prior 252-session protocol, a five-candidate daily execution cap, and guards against future labels and 2026. It was exercised end-to-end in the research proxy replay without D23/D30 pools or accepted-trade inputs.

`monthly_revenue_asof` is `CURRENT_OPTIONAL` radar/research input, not an Entry-gate input: D31 explicitly strips `legacy_fundamental_signal` and `candidate_fundamental_raw_score` from Entry filter features. No D20 field appears in the blocker list. The gate remains fail-closed because current D31/D36 technical inputs and fresh generator are not certified/resolved.

## Formula Ownership Result

`RESULTS/JOB_1_D31_D36_FORMULA_SOURCE_OWNERSHIP.md` records the targeted ownership review. Existing D31 is useful diagnostic evidence only: it selects `strong` and `weak` candidates using 40-business-day hit-rate and return labels, and its D30 seeded thresholds were selected from that process. Those thresholds cannot be copied into a live scanner. A fresh generator must be specified and selected without future-derived labels before it can receive `RESOLVED`.

## Downstream Overlays

D42/D43 and D44 use decision-time position/observed-price state and are `CURRENT_OPTIONAL`. D69 and D72 require a stateful decision-time trade/company-memory ledger and remain `UNRESOLVED` downstream overlays, not Select/Entry predicates. Accepted paths, replay results, PnL/NAV/MFE/MAE, and first-hit labels are `DIAGNOSTIC_ONLY` and forbidden upstream.

## Verification And Next Gate

`tests.test_monster50_prerequisite_gate`: 5 passed. The tests prove a satisfied current manifest is eligible without D20 fields or monthly-revenue status, and only direct current gaps are returned.

The source plan remains in `DATA/REQUESTS/DATA-REQ-J1-MONSTER50-PIT-FOUNDATION.md`. The research proxy ledger is `DATA/derived/monster50_job1/research_proxy_replay_20260910/`; it is not a source promotion. Job 2 remains unauthorized.
