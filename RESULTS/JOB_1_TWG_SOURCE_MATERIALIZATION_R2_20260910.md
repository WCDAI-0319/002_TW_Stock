# Job 1 TW-G Source Materialization Round 2

Status: `SUPERSEDED_BY_TW_G_ALL_POOLS_FINAL_SOURCE_CLOSURE_20260910`

Superseded by `RESULTS/JOB_1_TWG_ALL_POOLS_FINAL_SOURCE_CLOSURE_20260910.md`. This retained round-2 report is historical evidence, not current TW-G state.

## Result

The 2,194-date 2017-2025 TW-G foundation is now operational over a meaningful historical interval. P3 reaches 65% valid-weight coverage on 1,942 dates from 2018-01-10 through 2025-12-31. Formal G is no longer universally NA.

## Coverage

| Pool | Materialized sensors | Maximum coverage | Operational dates |
| --- | --- | ---: | ---: |
| P1 | none | 0% | 0 |
| P2 | P2.1, P2.2 | 30% | 0 |
| P3 | P3.1, P3.2, P3.4, P3.5, P3.6, P3.7 | 65% | 1,942 |
| P4 | P4.2, P4.3, P4.5 | 37.5% | 0 |
| P5 | none | 0% | 0 |
| P6 | none | 0% | 0 |
| P7 | none | 0% | 0 |

## State Counts

- Green: 976
- Yellow: 749
- Orange: 217
- Red: 0
- Warm-up NA: 252

P4.3 is exactly `0.70*LevelPct(DFII10)+0.30*V20Pct(DFII10)`. No G thresholds, caps, or state routes were tuned.

## Provenance And PIT

Accepted sources retain provider/series/path identity, raw and extract SHA-256, schema/units, valid interval, available-at rule, and revision/vintage notes in `source_manifest.json`. Taiwan and US EOD inputs are first eligible at the next Taiwan tradable open. Missing dates remain NA; no current-value backfill is used.

P3.7 uses a public final current-history DEXJPUS extract, not a preserved decision-time vintage. Its next-session timing is enforced, and this revision limitation remains explicit in lineage rather than being promoted to stronger provenance.

The exact remaining route outcomes and blockers are in `source_attempt_ledger.csv` and `failure_na_ledger.csv`. P1, P3.8, P7.1, and all unclosed Tier 2 paths remain fail-closed.

## Determinism

Two complete materializations match. Daily ledger hash: `954c89101dd17da9e53dac5ee6b216ac11165b5c9bb32a71cc7acc539548c60d`. Sensor-risk extract hash: `fb891109a81fc70bce7a9d284a3e206ad3e1c566be3901fb8780233dc0ba81b0`.

## Verification

- Full repository test suite: 132 passed.
- Python compile and operational-model YAML parse: PASS.
- Repository ownership audit: PASS, 0 violations.
- Input/state task ID and final input blob hash: matching.
- `DATA/Download/`: empty after ingress canonicalization.
- Rule audit: `PASS`, `Total Unresolved = 0`.

## Boundary

No Monster50 D23/Select tuning, Rapid20 research, Job 2, allocation/sizing/NAV, or 2026 strategy outcome work was performed. Run One remained read only. STOP for GPT review.
