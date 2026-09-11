# Current Status

Status: `TW_G_FROZEN_FOR_JOB1_RESEARCH`

## Rapid20 source certification

`JOB1-RAPID20-PIT-SOURCE-CERTIFICATION-20260911-25` ended `RAPID20_PIT_SOURCE_CERTIFICATION_BLOCKED`. Tested fail-closed source primitives exist, but the repository lacks the complete official 2017-2025 TWSE/TPEx raw cache, independent lifecycle/transfer chain, complete discontinuity-event coverage, and full 0050 continuity inputs required for certification. Rapid20 remains `PIT_PROXY_RESEARCH_ONLY`; see `RESULTS/JOB1_RAPID20_PIT_SOURCE_CERTIFICATION_BLOCKED_20260911.md`.

## Job 1 TW-G Closure

`JOB1-TWG-FINAL-G-CLOSURE-20260911-24` is complete. The deterministic 2017-2025 TW-G ledger covers 2,194 Taiwan decision dates and replays identically.

- 69 conceptual sensors: 23 `PIT_CERTIFIED_MATERIALIZED`, 33 `EXECUTABLE_ORIGINAL_CONTRACT_PENDING_ACQUISITION`, and 13 `REPLACEMENT_V1_CONTRACT_PENDING_ACQUISITION`.
- Permanent conceptual blanks: `0`. Pending contracts remain date-level `NA` and contribute no coverage until an exact PIT panel is certified.
- State counts: Green 683, Yellow 850, Orange 408, Red 1, and NA 252. The sole Red row is 2024-07-19 with P1xP3 coupling; it was mechanically inspected without threshold or cap tuning.
- No 2026 outcomes, Monster50/Rapid20 tuning, Job 2, allocation, sizing, or NAV work occurred.

## Next Gate

TW-G is frozen for Job 1 research only. Any downstream use still requires the next explicit user-approved Job gate and must preserve the frozen engine, caps, coverage rules, and unmaterialized date-level NA treatment.
