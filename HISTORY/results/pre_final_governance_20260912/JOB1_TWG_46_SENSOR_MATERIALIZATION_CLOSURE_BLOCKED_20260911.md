# Job34 TW-G 46-Sensor Materialization Closure — BLOCKED Checkpoint

Status: `TWG_46_SENSOR_MATERIALIZATION_CLOSURE_BLOCKED`

## Terminal basis

The frozen 69-sensor contract cannot be completed from the retained official inputs. TWSE began returning an Anti-DDoS browser challenge before the historical `MI_INDEX` and `T86` collections were complete. The preserved challenge object is `DATA/raw/tw_g/acquisition_breaker_20260911/twse_margin_json/20240730.json.tmp`, SHA256 `9868cdd57b0bd87b4a29d07ce20669f76f68150544148307391c7a9f0a928c69`. It contains the official site's `Anti-DDoS Flood Protection` / browser-verification response, rather than a schema-valid source payload.

No bypass, browser-challenge circumvention, inferred data, synthetic fill, contract change, or additional TWSE acquisition was performed after this condition was recognized.

## Preserved partial checkpoint

- Foundation path: `DATA/derived/tw_g_job1/historical_daily_foundation_20260910/`
- Disposition: `BLOCKED_CHECKPOINT_NON_CANONICAL`; it must not be promoted as the canonical complete ledger.
- Decision dates: 2,194 (2017–2025).
- Sensor state: 29 `PIT_CERTIFIED_MATERIALIZED`, 28 pending ORIGINAL, and 12 pending `REPLACEMENT_V1` contracts.
- Deterministic replay: `true`; its frozen `canonical_frame_sha256` values are recorded in `deterministic_replay.json` and the machine resume manifest. The resume manifest also records byte-level SHA256 values for the retained CSV artifacts; canonical frame hashes intentionally normalize column order, row order, NA representation, and CSV serialization and therefore are not byte hashes.
- Raw cache: retained in place, untouched, at `DATA/raw/tw_g/acquisition_breaker_20260911/`. It contains seven valid `MI_INDEX` objects, seven valid `T86` objects, and 1,784 valid `MI_MARGN` objects. Exact per-family file counts, byte counts, aggregate SHA256 values, schema-valid counts, acquisition roots, and the WAF proof are in the JSON companion.
- Recoverable scoped backup: `HISTORY/backup/2026-09-11T20-37-22+08-00-twg-46-sensor-materialization-closure-blocked/`. It snapshots the partial code, tests, derived output, prior status/handoff, ingress archive, and temporary-sweep inputs. `BACKUP_MANIFEST.md` supplies the raw-cache resume reference without copying the intentionally ignored 484 MB cache into Git.

## Blocker propagation

The following are exact dependencies from the frozen `FINAL_G_SENSOR_CONTRACTS` and Job24 handoff. A sensor can appear in a direct family and a downstream category; these are dependencies, not a claim that all other required sources are available.

| Blocked dependency | Pending sensors | Why it propagates |
| --- | --- | --- |
| `MI_INDEX` + TPEx daily quotes / PIT ordinary-equity universe (market breadth) | P1.7, P1.8, P1.9, P1.10, P1.11, P1.15 | Per-security historical close, turnover, and valid PIT ordinary-equity universe are required for MA breadth, A/D, 52-week extremes, equal-weight return, and limit-down breadth. Seven objects cannot establish 2017–2025 coverage. |
| `MI_QFIIS` + `MI_INDEX` (market-cap leadership) | P1.12, P1.13, P1.14 | Prior-session PIT market-cap weights, leader membership, and matched daily prices are required. |
| `T86` plus matched-scope `MI_INDEX` turnover (foreign flow) | P3.8 | T86 is the official numerator; the frozen formula also requires same-scope TWSE ordinary-stock turnover. Seven T86 and seven MI_INDEX objects are insufficient. |
| Market-cap valuation/concentration chain | P7.1, P7.2, P7.3, P7.4, P7.5, P7.8, P7.9, P7.10 | P7.1 needs BWIBBU/TPEx valuation and PIT market-cap weights; P7.2 consumes MarketPE; P7.3/P7.4 need TWSE MI_QFIIS and TPEx market value; P7.5 needs MI_MARGN divided by same-scope total market cap; P7.8 needs MOPS/XBRL plus exchange price/mcap; P7.9 needs MI_QFIIS; P7.10 needs MOPS/XBRL PIT market-cap weighting. |
| `MI_INDEX` turnover / market-volume denominator | P7.6 | The named replacement needs TAIFEX volumes and official warrant value over TWSE stock value from MI_INDEX. |
| First-listing and market-value chain | P7.7 | The formula requires TWSE/TPEx first-listing and early-turnover history with dated market-value evidence. |

The other pending contracts are separately incomplete official families, not a reason to weaken or hide the TWSE blocker: P2.3, P2.4, P2.7, P3.9, P4.1, P4.8, P5.1–P5.9, P6.1, P6.3, and P6.6–P6.8. Their exact frozen source contracts remain in `CODE/tw_g/materialize.py`; they remain pending and date-level `NA`.

## Resume protocol

1. Do not rerun acquisition automatically. A future task needs explicit authorization.
2. Validate every retained raw family against the aggregate hashes in the JSON companion before reuse; retain schema validation and available-at logic.
3. Obtain the missing official data through an authorized lawful route. Do not bypass the recorded Anti-DDoS challenge and do not alter source, lineage, formula, weights, thresholds, caps, or NA handling.
4. Re-materialize only validated source families, then rerun the complete frozen 69-sensor replay and its acceptance gates before any canonical promotion.

## Closure records

- Temporary Sweep: `TEMPORARY/MANIFEST.csv` has no item with `TEMPORARY` status; the closure note is `PROMOTED` and the obsolete feasibility scan is `SUPERSEDED`.
- The active dispatch state is acknowledged `BLOCKED` only on `origin/gpt-dispatch`, the designated dispatch authority. Main's archived/superseded control pair remains non-executable.
- No Job 2, allocation, sizing, NAV, optimization, performance output, or 2026 result was produced.
