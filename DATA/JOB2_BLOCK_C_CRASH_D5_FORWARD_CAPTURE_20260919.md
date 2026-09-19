# Crash D5 forward source capture

Source: TWSE OpenAPI `exchangeReport/MI_INDEX`.

Capture: 2026-09-19 15:41:07 GMT, HTTP 200. The raw JSON and response headers
are held in `DATA/raw/job2_block_c_crash_d5/`; JSON SHA-256 is
`16331789A22711283156EBA2583BF75B5F0E99E694A4928DE3ADFE3A1466245D`.

Purpose: establish a retained forward source-continuity observation for the
Crash D5 recovery request. The payload is `RAW` / `PIT_UNVERIFIED` and has no
historical available-at or revision proof. It is not used in any 2017-2025
replay, feature, permission, performance result, or formal release claim.

Second observation: local 2026-09-20 capture, HTTP 200, server Date
2026-09-19 18:09:02 GMT, with the same JSON SHA-256. This is a no-revision
comparison observation, not a new trading-day or historical PIT observation.
