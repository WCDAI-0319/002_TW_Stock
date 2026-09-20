# Job2 Block E — D63 / D65 / D72 exact reconstruction

Status: `COMPLETE_RECONSTRUCTION__FROZEN_IDENTITY_INPUT_STILL_BLOCKED`

Basis: `RUN_ONE_D63_RECOVERY__D65_G2_EXACT_RECONSTRUCTION__D72_MEMORY_REGENERATION__NON_FORMAL__NOT_PIT_CERTIFICATION__NOT_ALLOCATION_OR_PORTFOLIO_NAV`

## Executed recovery

The exact D63 source was recovered from the Run One backup at
`HISTORY/backup/2026-09-03-d78-current-state-cleanup/DATA/derived/D63_CONDITIONAL_FOLLOW_THROUGH/conditional_follow_through_trades_D63.csv`.
Its SHA-256 is `973f3d6d464841a2037d7090cad48e29171b8a3bedb9ca6caa6e6ce6abb2d046`,
the same D63 input hash recorded by the archived D72 report.

Using that source, the original D65-G2 path (`d65_crash_stack_d66.py`), D71
base preparation, and D72 memory generator were actually re-executed against
the original 2017--2025 raw-market packs.  The regenerated 221-row base route
is retained at
`DATA/derived/job2_block_e/d63_d65_d72_reconstruction_20260920/d65_g2_base_route_with_d72_memory.csv.gz`.
The summary and all source hashes are retained beside it.

| verification | result |
|---|---:|
| recovered D63 rows | 1,105 |
| regenerated D65-G2/D72 base rows | 221 |
| regenerated non-zero closed-loss-memory rows | 0 |
| archived D72 route rows | 1,547 |
| reconstructed ↔ archived D72 identity joins | 1,547 |
| matching effective exit dates | 1,547 / 1,547 |
| matching D72 closed-loss memory | 1,547 / 1,547 |
| matching non-null base returns | 1,540 / 1,540 |
| exact frozen Job1 identity joins | **0 / 515,088** |

The 1,547 archived rows are seven D72 route variants over the same 221 D65-G2
base identities.  The seven archived null base-return cells are the only
non-value comparison cases; all finite base returns match exactly.

## Why Block E cannot advance

The recovery proved the D63 → D65-G2 → D72 formula and historical
materialization, rather than assuming the prior D72 output.  But D65 is an
exit overlay over accepted D63 trades; it does not generate new entries.  Its
reconstructed base contains no exact `(signal_date, entry_date, code, lane)`
identity from the frozen Job1 ledger.  Therefore it cannot supply
`prior_closed_code_losses_60d` for those identities.

Using frozen Job79 `realized_return`, injecting zero, or applying D63/D65 rows
by code alone would change D79's defined input lineage and is forbidden.  The
remaining dependency is a provenance-preserving D63 accepted-path generation
for the exact frozen Job1 identities (or a fully equivalent exact D65-G2 base
route).  Only then can the fourth D79 input be generated without look-ahead.

This blocks only a future exact legacy-D79 diagnostic reconstruction. It does
not block the PIT-safe new Allocation/M Candidate path authorized on
2026-09-20. No G composition, light-switch, frozen Job1 identity, source/PIT
state, or 2026 outcome changed.
