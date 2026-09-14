# Project-wide Exact Free Route Resolution

Task ID: `JOB70R-PROJECT-WIDE-EXACT-FREE-ROUTE-RESOLUTION-20260914`

Status: COMPLETE

Recommendation: `PROJECT_WIDE_EXACT_ROUTE_RESOLUTION_PARTIAL`

## Result

Starting from the JOB69R baseline of 66 exact-route-unresolved source records, the JOB70R resolution matrix represents each baseline source exactly once. Twenty-three now have a defensible free provider/product/endpoint contract and remain capture-pending; forty-three terminate with a source-specific semantic, field, or stable-route blocker. No project forward-status was promoted and no 2026 strategy outcome was accessed.

| Resolution outcome | Count |
| --- | ---: |
| Exact free route resolved, first capture pending | 23 |
| Composite semantics not frozen | 5 |
| Derived semantics not frozen | 20 |
| Exact route or source semantics unverified | 15 |
| Exact stable series/download route unverified | 3 |

Resolved routes include official TWSE/CBC/TAIFEX/NDC endpoints plus public Cboe, FRED, OFR, and Chicago Fed series. The matrix records exact URLs, required fields/units, cadence, conservative prospective available-at treatment, revision/schema evidence, and the dependent source lineage.

## Capture boundary

A newly extended batch attempt reached a remote disconnect before it could atomically publish a per-source result matrix. This is recorded explicitly for the 23 resolved routes as `NOT_ATTEMPTED_PER_SOURCE_AFTER_BATCH_NETWORK_INTERRUPTION`; no unreported success, repeated observation, or certification is claimed. The existing JOB69R first captures remain unchanged.

The next run must execute resolved routes one source at a time (or write each result incrementally), retain its immutable payload/metadata before moving to the next source, and update the capture result only after that local artifact exists. A same-session retry is a network/overwrite diagnostic, not a second publication cycle.

## Invariants

- All source records remain in the permitted project forward-state vocabulary; none is `FORWARD_PIT_CERTIFIABLE`.
- Existing Monster50, Rapid20, and TW-G contracts are not relaxed.
- Composite and derived sensors remain fail-closed when their formula, universe, timing, or missing-data contract is absent.

## Evidence

- `DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv`
- `DATA/derived/project_data_audit/exact_route_resolution_20260914.csv`
- `DATA/derived/project_data_audit/prospective_capture_schedule.csv`
