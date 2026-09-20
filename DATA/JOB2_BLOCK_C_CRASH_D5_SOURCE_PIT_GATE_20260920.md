# Job2 Block C — Crash D5 source/PIT gate

Status: `PASS_HISTORICAL_VERIFIED_RECONSTRUCTION_WITH_FAIL_CLOSED_GAPS`

## Verdict

The official TWSE dated report route
`MI_INDEX?date=YYYYMMDD&response=html&type=ALLBUT0999` has been fully
materialized for all 2,194 Taiwan trading dates from 2017-01-03 through
2025-12-31.  This meets the project historical-reconstruction doctrine for
Crash D5: the report source is deterministic, same-source forward capability
is retained, all historical response bytes are retained locally, every output
row has a raw SHA-256 and URL, and its close-derived values are usable no
earlier than the next executable session.

The D5 source state is `HISTORICAL_VERIFIED_RECONSTRUCTION`, not retroactive
`PIT_CERTIFIED`.  The approval is for D5/D7 reconstruction and bounded Crash
research only; it neither alters Job1 research provenance nor promotes a
portfolio/NAV result.

## Evidence and contract

| Field | Record |
| --- | --- |
| Source | Official TWSE `MI_INDEX` dated HTML, `type=ALLBUT0999` |
| Raw path | `DATA/raw/job2_block_c_mi_index_full_2017_2025/` (ignored working raw; 2,194 response bytes) |
| Derived features | `DATA/derived/job2_block_c/d5_materialization_20260920/d5_features_2017_2025.csv` |
| Provenance | `d5_source_provenance.csv`; one requested/returned date, URL and raw SHA-256 per row |
| Feature SHA-256 | `787c8a9eaf13f1f0bb35e6fe6182dd9bd7937d137beb00100bfe8e587e9b6b02` |
| Provenance SHA-256 | `6ba3ba4f0c7448eb341e79be23c1a88ffba3db346e4097345a240b6f58ebad2f` |
| Frequency/schema | daily; 0050 OHLC, stock advance/decline/unchanged counts, and per-security volume plus direction |
| Available-at | market close on `T`; earliest D5/D7 decision use at `T+1` execution |
| Revision treatment | raw response hash is retained; a later different response is a revision event, never silently overwritten |
| Forward/source evidence | `DATA/JOB2_BLOCK_C_CRASH_D5_FORWARD_CAPTURE_20260919.md`; exact dated-route continuity and schema evidence in `RESULTS/JOB2_BLOCK_C_MI_INDEX_HTML_C1_ACCEPTANCE_20260920.md` |

## Explicit censoring and no-imputation rules

- The first 20 observations and every continuity break are marked
  `MATHEMATICAL_WARMUP_VOL20`; D7 grants no permission for those rows.
- 2025-06-11 through 2025-06-17 have complete market/breadth pages but no
  official 0050 row.  They are retained as `SOURCE_GAP_0050_UNAVAILABLE`; no
  old price, interpolation, split factor, or outcome-derived substitute is
  used.  The five-day gap restarts the required 20-observation volatility
  window, which resumes on 2025-07-16.
- Two official 0050 rows have `high == low`.  Their close location is `NA` and
  D7 applies the pre-existing source-missing fail-closed behavior rather than
  inventing a close-location convention.
- The 0050 resumption after the June gap is never treated as a cross-gap daily
  return.  This avoids silently converting an unverified corporate-action or
  trading-status event into a large synthetic return.

The D5 materialization summary records 2,147 fully usable rows, 40 warm-up
rows (including the five official 0050-gap rows), and two high-equals-low
rows.  It uses no 2026 strategy outcome, alpha/PnL/future label, or G formula.

## Consequence

`CRASH_D5_RAW`, generated `CRASH_D7_STAGE`, and dependent
`RECOVERY_D7_STATE` may proceed into their sequential Job2 validation work.
The source gate does not by itself select or release a Crash/Recovery/Allocation
candidate.
