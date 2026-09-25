# Job3 T86 Information Expansion: forward-PIT gate

Task: `JOB3-INFORMATION-EXPANSION-T86-PIT-GATE-20260925`

Terminal dispatch status: `COMPLETE`

Terminal conclusion: `T86_FORWARD_GATE_BLOCKED`.

This bounded post-Rescue evidence task is complete. It does not reopen the
terminal Job3 Rescue conclusion, change the Job2 Freeze, promote a model, or
start Job4. The machine-readable evidence is
`DATA/derived/job3_t86_pit_gate_20260925/t86_forward_gate_20260925.json`.

## T0 forward-PIT evidence

The free official TWSE T86 route is exact and schema-valid:
`https://www.twse.com.tw/rwd/en/fund/T86?date={YYYYMMDD}&selectType=ALL&response=json`.
The official report page describes it as daily foreign and other investor
trading detail and states availability since 2012-05-02. One current-session
source observation at 2026-09-25 10:47 Asia/Taipei returned HTTP 200 but no
populated dated table (29-byte raw SHA-256
`945680159d49425284ce9b6d85a454af5d7b8ced686ca53d7265d3dc6fdd8932`). This
is retained as fail-closed availability evidence, not a missing-data fill.

One isolated 2026-09-24 source snapshot was retained only for source
certification: HTTP 200, a populated 18-column rectangular schema, 16,765
rows, and raw SHA-256
`bb2f2be1e68040b35c18c97851a91259bcda4c2da9967584f303635d3aee8f0e`. Its
group metadata identifies the three foreign-investor columns (buy, sell,
difference) separately from foreign dealers and records the total-difference
column. The raw data is isolated under `DATA/raw/forward_pit/SRC_TWG_P3_8/`.
No source-row values appear in the derived evidence or this report.

`CODE/research/capture_job3_t86_forward.py` retains raw payloads with
provenance and derives a value-free schema sidecar. Replaying the retained
payload produces the same canonical schema hash
`12c5c864a90097492d33f10418f43d8b37f26068122042128043abc65b3d0f42`.

## Exact blocker

The free endpoint supplied neither a source-native publication timestamp nor
an `ETag`/`Last-Modified` revision token on either retained observation. Its
public report page does not specify a free-endpoint release or available-at
schedule. The current-session observation confirms that HTTP availability is
not equivalent to a populated decision-time panel.

The publicly visible TWSE e-shop description of a related institutional
report lists production times, but it is not the free endpoint's publication
contract. No paid route or paid data was acquired, and that description is not
used as substitute timing evidence. Consequently the project trust policy
requires a fail-closed result: a historical retrieval made now cannot prove
when a historical T86 observation was available at decision time, and a
single after-the-fact source snapshot cannot establish overwrite/revision
semantics.

## Downstream disposition

T1 historical 2017-2025 reconstruction, T2 flow-feature construction, T3
incremental separability, and T4 pure-ranking YEARLY_RESET NAV ablation were
not run. They are policy-illegal until T0 has a complete forward-PIT chain;
therefore no performance or profit-sum candidate exists to evaluate.

No 2026 strategy trade, NAV, PnL, performance, price-return label,
future-winner label, MFE/MAE, or benchmark-relative outcome was inspected or
used. Job1/Job2 frozen history and Job3 Rescue terminal evidence are unchanged.

## Verification

Focused T86 capture/replay tests plus adjacent forward-capture regression tests
pass (16 tests). The terminal package also requires current-status token
validation, ownership/workspace audit, and successful remote governance CI
before dispatch ACK.

## Next safe gate

Only a separately authorized source-evidence capture at a documented,
source-native free-endpoint availability time can revisit this T0 blocker. It
must remain isolated from 2026 strategy outcomes and does not authorize Job4.
