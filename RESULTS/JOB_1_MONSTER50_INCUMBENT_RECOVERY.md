# Job 1 Monster50 Incumbent Recovery

Status: `COMPLETE_RECOVERY__INCUMBENT_NON_DEPLOYABLE`

## What Was Recovered

Run One was read only. The full `D21b -> D23 -> D30 -> D31 -> D36` chain is now traceable, including exact D31 ignition clauses and all three Monster50 D36 exclusions. Archived D35/D36 records confirm that the accepted Monster50 layer was Strong-first de-duplication followed by D36 exclusions, reducing the diagnostic entry universe from 64 to 59.

The new Run Two reconstruction was executed against the archived D24 candidate table with all label columns excluded from its input. It produced 59 entries across 26 active months, matching the archived D36 post-exclusion count. Tier breakdown: D23-0001 Strong 11, Weak 8; D23-0006 Strong 15, Weak 25. Year counts: 2018 10, 2020 4, 2021 9, 2022 9, 2023 4, 2024 7, 2025 16. These are reproduction checks, not performance results.

## Contamination Finding

The incumbent is recoverable, but non-deployable by semantics:

- D21b labels use next tradable open and future highs.
- D23 uses future hit-rate ranking and a fundamental-front candidate score to choose pools.
- D30 searches and ranks clauses using future hit rates and returns.
- D31 retains D30 seeds and dynamically selects the Weak rule using future metrics.
- D36 exclusion discovery/acceptance uses future MFE and hit labels.

Removing outcome columns at execution time does not remove this historical selection leakage. The recovered formula cannot therefore be selected as the live Monster50 Entry policy.

## Source Recovery

Two immutable, read-only Run One outer packages were inspected without copying or mutation:

| Package | SHA256 | Nested years | Schema |
| --- | --- | --- | --- |
| `01_Raw_Market_2017_2021.zip` | `1711DFF8EED15FCC9493343D7CD0792AC856A3065D235746943BB57F020079CA` | 2017-2021 | `date,code,name,volume,open,high,low,close` |
| `02_Raw_Market_2022_2025.zip` | `B4AAA9258BC351569C023F6EE896802C6000718CEC7B79EF618116474F58277A` | 2022-2025 | `date,code,name,volume,open,high,low,close` |

They recover the raw-OHLCV shape but do not establish historical availability, revisions, corporate-action treatment, 0050 coverage, or dated industry membership. They remain unusable for formal PIT validation.

## Phase B/C Decision

Stage A/B/C performance and downstream Profit/Failure replay cannot be honestly run as deployable evaluation: the incumbent is outcome-selected and all viable source routes remain non-certified. The fresh Run Two generator is a challenger framework only; it has no certified 2017-2025 input stream or user-approved fixed challenger rule, so no `CLEAR_ROBUST_WIN` comparison exists.

See `MODEL/Monster50/MONSTER50_CURRENT_INCUMBENT_SPEC.md` for the executable formula contract.
