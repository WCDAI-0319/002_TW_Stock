# Job2 Block C Crash D5 PIT request

Purpose: unblock formal Crash D5/D7 validation for Job2 Block C.

Required fields: 0050 OHLC; 1D/2D/3D returns; rolling 20D volatility; close
location; PIT advancer/decliner ratios; PIT up/down-volume ratios; source
observation date; source publication/availability timestamp; revision identity.

Frequency and period: Taiwan trading daily, 2017-01-01 through 2025-12-31.

Consumers: Crash D5 feature layer, derived Crash D7 permission/regime, and
dependent Recovery state. Required PIT standard: decision-time evidence usable
for T+1 execution, with high==low convention explicitly resolved. Sources:
official TWSE/0050 and dated-universe routes only; mutable current endpoints
require retained first-seen snapshots and revision comparison. Expected outputs:
`DATA/raw/job2_block_c_crash_d5/` working captures, a derived provenance table,
and a formal DATA gate result before any model candidate is evaluated.

Known limitation: the existing route is `RESOLVED_CAPTURE_PENDING`; no current
history or static membership may be represented as historical PIT certification.
