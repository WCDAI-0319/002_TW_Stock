# Job37 TW-G FREE_ONLY Sensor Recovery — Partial Recovery Awaiting Contract Decision

Task: `JOB37-TWG-FREE-ONLY-SENSOR-RECOVERY-20260912`

Terminal status: `JOB37_PARTIAL_RECOVERY_AWAITING_CONTRACT_DECISION`

Dispatch terminal ACK: `BLOCKED` (the remaining frozen contracts cannot be self-authorized or promoted).

## Scope and invariant

This task evaluated recovery of the frozen 40 pending TW-G contracts using only official, public, free sources. It did not change a formula, source contract, lineage, threshold, weight, NA rule, pool state, allocation rule, or 2026/Job2 boundary. No pending observation was filled, inferred, or promoted.

## Stage 0 integrity result

- The Job34 derived checkpoint is byte-stable: all eight retained-artifact SHA256 values recorded in `RESULTS/JOB1_TWG_46_SENSOR_MATERIALIZATION_CLOSURE_BLOCKED_20260911.json` match the files under `DATA/derived/tw_g_job1/historical_daily_foundation_20260910/`.
- The preserved Anti-DDoS challenge remains byte-stable: `twse_margin_json/20240730.json.tmp` is SHA256 `9868cdd57b0bd87b4a29d07ce20669f76f68150544148307391c7a9f0a928c69`.
- Each retained raw-cache directory has the Job34-recorded file count and total bytes. The cached `MI_MARGN` panel must nevertheless be rejected for reuse: frozen Job34 `sensor:P2.5` source hash is `63570a632bd1aa470bab0ce7445296c8f89118bb280cb00b2db7a9737a4b4fb8`; current cache replay produces `330f2d9f1b159c220ad7a7512c4aa3e087f267504c807fd43420f802d7dedb8c`.
- The current materializer differs from Job34 only by the historical evidence-root path migration. Its internal double replay is deterministic across 2,194 decision dates, but its seven output-frame hashes do not equal the preserved Job34 checkpoint because of the changed `MI_MARGN` input. Therefore the cache is not `RETAINED_VALID` for rebuilding the checkpoint.

## Recovered frozen contract

`P2.4` is now `PIT_CERTIFIED_MATERIALIZED` in the Job37 replay.

- Official source: ALFRED initial-release ZIP exports for `DRTSCILM` and `DRTSCIS`.
- Raw SHA256: `639af8cdfef88ccbdc762ab7e79a6aaba57481f4d118a7d0cbcc5c8c337178ed` and `f644e18233dc0540e99ab2339a541205459577c8e2906689902cfce08da369c6`.
- Contract: both components must exist; their first-release values are averaged, and their later release timestamp is eligible only at the next Taiwan decision session.
- Valid available-at interval: `2020-11-10T01:00:00+00:00` through `2025-11-04T01:00:00+00:00`; earlier rows remain NA because the frozen quarterly percentile minimum history is not met.
- Recovered non-canonical replay: `DATA/derived/tw_g_job1/historical_daily_foundation_job37_20260912/`, with 2,194 decision dates and a deterministic second pass.

## Source-first dependency disposition

The compact, machine-readable 40-contract matrix is `RESULTS/JOB37_TWG_FREE_ONLY_SENSOR_RECOVERY_DEPENDENCY_MANIFEST_20260912.json`.

| Source-family disposition | Sensors | Result |
| --- | --- | --- |
| `TEMPORARILY_TECHNICALLY_BLOCKED` | P1.7–P1.15; P3.8; P7.1–P7.7; P7.9 | The frozen contracts require historical TWSE `MI_INDEX`, `MI_QFIIS`, `T86`, `BWIBBU`, or matched-scope market data. The retained coverage remains incomplete and the preserved official endpoint response is a browser challenge. No bypass or retry escalation was attempted. |
| `OFFICIAL_FREE_EXACT` | P4.1, P4.8 | ALFRED provides initial-release/real-time-period downloads, which is semantically capable of the frozen first-vintage requirement. No provenance-complete raw payload for these contracts was materialized in this task. |
| `OFFICIAL_FREE_EXACT` | P2.3, P3.9, P5.4–P5.6, P6.1, P6.3 | OFR, TAIFEX, NDC, and MOEA are the frozen official/free routes. They remain unmaterialized because full period payloads plus release-timestamp/PIT evidence were not acquired in this terminal attempt. |
| `SOURCE_EXISTS_BUT_PIT_NOT_DEFENSIBLE` | P2.7, P5.1–P5.3, P5.7–P5.9, P6.6–P6.8, P7.8, P7.10 | Official FSC/MOPS/CBC records exist, but the frozen panels require contemporaneous filing/release timing and, where applicable, the same historical market-cap/universe inputs blocked above. Current evidence cannot certify those joins without backward leakage. |

## Terminal blocker and decision queue

The task cannot complete a certified 69-sensor replay: its required retained `MI_MARGN` source is integrity-mismatched, and the essential historical TWSE exchange families remain incompletely available behind the documented Anti-DDoS browser challenge. These dependencies cover 18 of the 39 still-pending contracts and are also required by downstream MOPS and market-cap-weighted contracts. A complete replay would not match the preserved checkpoint, and an alternate source would violate frozen contracts.

The recovered Job37 artifact is `BLOCKED_CHECKPOINT_NON_CANONICAL`: 30 sensors materialized, 27 ORIGINAL pending, 12 `REPLACEMENT_V1` pending, and 39 total pending. It is not the canonical 69-sensor ledger and cannot be used for Job2, allocation, sizing, NAV, optimization, performance, or release. Job2 remains unauthorized and 2026 remains sealed.

## Required future decision

Authorize a lawful, official acquisition route that can supply the missing historical TWSE families and a provenance-complete replacement for the integrity-mismatched `MI_MARGN` cache. For every non-exchange family in the matrix, decide whether to authorize continued official free acquisition under its current frozen contract. The new route must first establish raw hashes, schema validation, release/available-at semantics, and a full frozen replay before any canonical-promotion consideration.
