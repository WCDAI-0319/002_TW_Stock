# TW-G Execution Feasibility Scan — 2026-09-11

Status: `FEASIBLE_CONDITIONAL_ACQUISITION_FIRST`

## Verdict

The current TW-G architecture is **not feasible as a materialization-only job** for the remaining 46 contracts. `CODE/tw_g/run_historical_foundation.py` is an offline materializer: it requires pre-acquired files under `DATA/raw/tw_g/**` with expected hashes and raises on missing files. `CODE/tw_g/sources.py` contains parsers/builders for the currently integrated source set but no acquisition layer for the remaining Job24 source families such as MOPS/XBRL, ALFRED vintages, TAIFEX replacement data, TWSE/TPEx breadth/mcap history, FSC/Banking Bureau, MOEA/MOF archives, or the remaining CBC/NDC routes.

Therefore the correct architecture is:

`FEASIBILITY -> ACQUISITION -> PARSE/PIT CERTIFY -> MATERIALIZE -> LEDGER/REPLAY`

Do not dispatch bulk materialization before the feasibility gate passes.

## Frozen research authority

- Job24 zero-conceptual-NA contract remains authoritative.
- Preserve 23 already materialized sensors.
- 33 ORIGINAL contracts and 13 named `REPLACEMENT_V1` contracts are already research-frozen.
- No new G research, formula/weight/threshold/cap/engine changes, replacement redesign, downstream-performance inference, 2026, or Job2.
- Date-level NA outside evidence-certified valid intervals is allowed; permanent conceptual NA is not.

## Capability classes

### A — Existing/local evidence must be inventoried first
Known Job24 notes indicate some data may already exist locally or partially cached (for example TAIEX OHLC used by P1.6, partial MI_MARGN cache, cached MOF release pages, acquired DGBAS earnings releases). Remote GitHub cannot prove gitignored local `DATA/raw/**`; the executor must inventory exact local paths, counts and hashes before network work.

### B — Direct official machine-readable acquisition is structurally feasible
Representative official routes verified as publicly queryable/downloadable include:
- TWSE MI_INDEX historical daily market data / CSV (history since 2004-02-11).
- TPEx daily stock quotes / CSV (history since 2007).
- TWSE BWIBBU daily P/E/P/B / CSV (since 2005-09).
- TWSE MI_QFIIS foreign shareholding / CSV (since 2004-02-11).
- TAIFEX TXO Put/Call Ratio query/download.
- OFR Financial Stress Index with `Download all data` and Funding category.
- FRED DGS2 / DFEDTARU direct series.
These need acquisition adapters plus schema/hash/available_at checks; they are not yet integrated acquisition paths in `CODE/tw_g/`.

### C — Official attachment/archive acquisition is structurally feasible but needs crawlers
- FSC/Banking Bureau Financial Indicators PDFs expose historical Domestic Banks NPL ratios.
- MOEA export orders and industrial/retail statistics expose historical release pages and attachments.
- MOF export releases, DGBAS earnings releases, CBC/NDC statistical archives similarly require release-page/attachment traversal and PIT publication-date capture.
These are not safe to treat as simple current-series downloads because PIT release timing must be preserved.

### D — PIT vintage / company-filing acquisition is feasible only with dedicated adapters
- ALFRED explicitly supports vintage dates and `Initial Release Only`; use this for SLOOS/Core PCE/Core CPI/NFCI rather than current revised FRED history.
- MOPS/XBRL / TWSE/TPEx financial-statement and monthly-revenue data need historical filing/release-time handling for P5/P7 company-level breadth and mismatch sensors.
- Current open-data snapshots are useful for schema/content discovery but do not by themselves prove historical filing-time PIT availability.

## Mandatory pre-dispatch feasibility gate

Before any bulk source acquisition or 46-sensor materialization, the executor must produce `TWG_FEASIBILITY_MATRIX.csv` covering every shared source family and mapped sensors with:

`source_family,sensors,required_period,local_input_present,local_path_or_none,acquisition_adapter_present,network_smoke_test,representative_payload_saved,parser_smoke_test,available_at_rule_proven,expected_output_schema,hard_blocker,verdict`

Gate rules:
1. Inventory local `DATA/raw/tw_g/**` first; do not reacquire what already exists and hashes correctly.
2. For every missing source family, confirm an acquisition mechanism exists or implement the minimal adapter before bulk download.
3. Run one representative official-source request/download for every source family.
4. Save and hash that representative payload; parse it into the expected schema.
5. Prove `available_at`/vintage semantics on the sample.
6. Confirm each of the 46 contracts maps to at least one FEASIBLE source-family path.
7. Confirm completion criteria are reachable under current boundaries.
8. Only if all required source families are `FEASIBLE` may the job proceed to bulk acquisition/materialization. Any `HARD_BLOCKED` family stops before bulk work and returns one consolidated blocker package.

## Architecture finding

The previous Job30/Job31 failures were dispatch-architecture failures, not evidence that Job24 G research must be reopened. They asked an offline materializer to close source acquisition without first proving input presence and acquisition capability. The next dispatch must make this feasibility gate Phase 0 and may not enter bulk execution if it fails.
