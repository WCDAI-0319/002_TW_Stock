# JOB71R — Project-Wide Isolated First Capture

Task ID: `JOB71R-PROJECT-WIDE-ISOLATED-FIRST-CAPTURE-20260914`

Status: `PROJECT_WIDE_ISOLATED_FIRST_CAPTURE_PARTIAL`

Dispatch terminal state: `COMPLETE` — the bounded JOB71R work is finished, with retained source-level failures reported rather than silently retried.

The frozen JOB70R baseline contained exactly 23 resolved free-route records. Each was attempted in deterministic `source_id` order by an independent transaction: retained raw payload and metadata first, then an atomically replaced per-source matrix row. The completed matrix is `DATA/derived/project_data_audit/isolated_first_capture_20260914.csv`.

| Measure | Count |
| --- | ---: |
| Baseline source IDs | 23 |
| Attempted in JOB71R | 23 |
| Skipped as already complete on resume | 0 |
| `CAPTURED_FIRST_OBSERVATION_PENDING_REPEAT` | 13 |
| `CAPTURE_FAILED_TRANSIENT_NETWORK` | 10 |
| Other failure categories | 0 |

All 13 successful rows have retained raw payload, metadata sidecar, SHA256, offset-aware retrieval timestamp, exact route, and the frozen publication/available-at contract. They remain `FORWARD_PIT_CAPABLE_PENDING_EVIDENCE`; no source is certified. The registry advances only these 13 rows to `CAPTURED_PENDING_REPEAT`; the schedule advances only their repeat-evidence requirements. The 10 timeout rows retain their exact JOB70R route contracts, and all 43 JOB70R blocker rows remain unchanged.

## Successful first observations and next evidence

| Source ID | Cadence | Exact next repeated-evidence requirement |
| --- | --- | --- |
| `SRC_TWG_CBC_BOUNCED_CHECK_STRESS` | MONTHLY | Capture distinct actual monthly publication cycles or source-native immutable versions. |
| `SRC_TWG_CBC_DISCOUNT_RATE` | EVENT | Capture multiple actual events, or retain an exact official publication/version contract plus live event observations; otherwise remain pending. |
| `SRC_TWG_NFCI` | WEEKLY | Capture distinct actual weekly publication cycles or source-native immutable versions. |
| `SRC_TWG_OFR_FSI_FUNDING` | DAILY | Capture multiple distinct trading/publication sessions and retain at least one prior-observation re-fetch/revision check where meaningful. |
| `SRC_TWG_PMI_ORDERS_OUTLOOK_STRESS` | MONTHLY | Capture distinct actual monthly publication cycles or source-native immutable versions. |
| `SRC_TWG_TAIEX` | DAILY | Capture multiple distinct trading/publication sessions and retain at least one prior-observation re-fetch/revision check where meaningful. |
| `SRC_TWG_TAIEX_OHLC` | DAILY | Capture multiple distinct trading/publication sessions and retain at least one prior-observation re-fetch/revision check where meaningful. |
| `SRC_TWG_TWSE_MARGIN_FINANCING_AMOUNT_KTWD` | DAILY | Capture multiple distinct trading/publication sessions and retain at least one prior-observation re-fetch/revision check where meaningful. |
| `SRC_TWG_TXO_PUT_CALL_OPEN_INTEREST_RATIO` | DAILY | Capture multiple distinct trading/publication sessions and retain at least one prior-observation re-fetch/revision check where meaningful. |
| `SRC_TWG_VIX` | DAILY | Capture multiple distinct trading/publication sessions and retain at least one prior-observation re-fetch/revision check where meaningful. |
| `SRC_TWG_VIX_OVER_VIX3M` | DAILY | Capture multiple distinct trading/publication sessions and retain at least one prior-observation re-fetch/revision check where meaningful. |
| `SRC_TWSE_DATED_UNIVERSE` | DAILY | Capture multiple distinct trading/publication sessions and retain at least one prior-observation re-fetch/revision check where meaningful. |
| `SRC_TWSE_MONTHLY_REVENUE` | MONTHLY | Capture distinct actual monthly publication cycles or source-native immutable versions. |

## Retained failure evidence

The following 10 exact free routes timed out during their one bounded source attempt and are recorded as `CAPTURE_FAILED_TRANSIENT_NETWORK` with no partial local artifact: `SRC_TWG_BAA10Y`, `SRC_TWG_BAMLH0A0HYM2`, `SRC_TWG_COMP`, `SRC_TWG_DEXJPUS`, `SRC_TWG_DFEDTARU`, `SRC_TWG_DFII10`, `SRC_TWG_DGS2`, `SRC_TWG_MEAN_DRTSCILM_DRTSCIS`, `SRC_TWG_SOX`, and `SRC_TWG_T10Y2Y`. Their safe next action is a later source publication/session retry; a same-session retry cannot count as another observation.

## Verification

The focused capture and data-audit tests pass (10 tests); `project_data_audit.py` validation and `repository_ownership_audit.py .` both pass. A full 234-test run has two pre-existing, out-of-scope dispatch-tool test failures: one test omits the now-required `PENDING` yield reason, and one exposes that an empty `TEMPORARY/MANIFEST.csv` is accepted as managed. JOB71R does not modify those dispatch tools.

## Recommendation

`PROJECT_WIDE_ISOLATED_FIRST_CAPTURE_PARTIAL`

Later work may retry only the recorded transient failures and collect cadence-appropriate distinct observations for the 13 successful routes. It must not treat any JOB71R result as historical reconstruction, a certified source, or 2026 strategy-outcome evidence.
