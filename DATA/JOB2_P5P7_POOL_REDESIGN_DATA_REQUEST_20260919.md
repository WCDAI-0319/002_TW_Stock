# Job2 P5/P7 pool redesign — data request

Purpose: build availability-only candidate evidence for the authorized P5/P7
pool-composition redesign and test deterministic reconstruction. Consumer:
Job2 Block A / Candidate-B formal-release evaluation only.

| Pool | Candidate family | Frequency / period | Required source properties | Decision-time standard |
| --- | --- | --- | --- | --- |
| P5 | Listed/OTC revenue deterioration breadth | monthly, 2017-2025 plus forward observations | cross-market universe, reporting month, release or filing timestamp, raw payload hash | conservative first next Taiwan tradable open after publication |
| P5 | Corporate profit/cash-return deterioration breadth | quarterly or annual, 2017-2025 plus forward observations | filing/version identity, field mapping, issuer universe, revision treatment | actual filing/publication time; otherwise fail closed |
| P5 | External demand distinct from P6 | monthly, 2017-2025 plus forward observations | official release series, units, release calendar, non-duplication proof | first Taiwan tradable session after release |
| P7 | Cross-market valuation / earnings yield | daily or monthly, 2017-2025 plus forward observations | TWSE+TPEx scope, universe/denominator, revision and timestamp rule | conservative next Taiwan tradable open |
| P7 | Leverage / speculative participation | daily or monthly, 2017-2025 plus forward observations | official balance/turnover/listing scope, units and date identity | conservative next Taiwan tradable open |
| P7 | Concentration / crowding | daily or monthly, 2017-2025 plus forward observations | market-cap or holding denominator, lifecycle/industry mapping if used | conservative next Taiwan tradable open |

Excluded: strategy outcomes, alpha/PnL/NAV fields, future labels, unidentified
bulk downloads, favourable fills for gaps, and sources without deterministic
lineage or timing documentation.

