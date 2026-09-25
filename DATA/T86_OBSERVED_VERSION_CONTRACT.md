# T86 observed-version source contract

Source identity: `SRC_TWG_P3_8`; official TWSE English T86 dated JSON,
`https://www.twse.com.tw/rwd/en/fund/T86?date={YYYYMMDD}&selectType=ALL&response=json`.
This is a source contract, not authorization for strategy use or a model promotion.
Policy owner remains `DATA/PROJECT_DATA_TRUST_POLICY.md`.

## Prospective semantics

The available-at rule is **observation based**, not a guessed exchange release hour.
Retain complete bytes, hash, request/completion times and allow-listed HTTP headers;
validate exact report date, known schema/groups, integer shares, unique codes and
buy/sell/net identities. Raw bytes are fsynced before validation; `validated_at`
denotes completion of normalization over retained bytes, not receipt fsync time.
The receipt is fsynced before the capture returns; selection requires its completed
presence and rejects incomplete attempt directories. Use also requires a
later Taipei calendar date than the report date and an actual caller-supplied
trading-session decision cutoff. Never use report-date data that same day.

Use `select_from_store` for an explicit report date and the complete receipt store.
It cannot fall back to an earlier report date. Initial unavailable responses do not
invent a version. The first valid version is pinned; subsequent different bytes or
failed recapture block new use until a separately justified source repair. Historical
decisions retain their original hash and do not consume subsequently observed data.
Exceptions at acquisition/validation/storage must block use, never select a cache
as an implicit fallback. No source non-revision warranty is asserted.

## Schema / units / replay

Implementation: `CODE/research/job3_t86_version_contract.py`.
Known English 18-field layout: code at 0, foreign-excluding-foreign-dealers net at 3,
investment trust net at 9, dealer net at 10, total institutional net at 17.
All values are integer shares. Foreign dealer net at 6 is not separately added
again to the total; it must not be subtracted from dealer net. Code is text (leading zeroes retained); no current
universe filter is applied. Unknown or conflicting schema/groups fail closed.
Every accepted payload replays from gzip into identical canonical normalized bytes;
the raw and compressed SHA256 and normalized SHA256 are separate checks.

Historical 15-field English layout is separately labeled `LEGACY_FOREIGN_UNSPLIT`:
foreign at 3, trust at 6, dealer at 7, total at 14. The exact legacy field/group
signature is reconciled against 5,354/5,354 matching Chinese source rows on
2017-01-03, with zero net-field mismatches. This does not prove equivalence to
modern foreign-excluding-foreign-dealers semantics; no zero-filled split is created.
Historical CSV retains the raw-basis amount in `foreign_net_native`; the comparable
modern `foreign_net` is NA for legacy rows. Modern rows populate both. This makes
the missing split explicit rather than relying only on a label a consumer could miss.
`total_net` remains the native-regime institutional total; independent cross-regime
equivalence is not established. Censoring foreign does not prove total continuity.

## Evidence and historical boundary

`DATA/derived/job3_t86_rebuild_20260925/forward_gate.json` owns this task's measured
certification evidence; raw source-only observations are isolated in
`DATA/raw/job3_t86_rebuild_20260925/forward/` and never serve 2026 strategy research.
Source-native original-transaction semantics and same-hash recaptures support only
their stated scope, not immutable historical URLs or a fixed publication schedule.

This rule supersedes the prior task's fixed-source-timestamp prerequisite only for
future **captured versions**. It does not prove earlier 2026 holdout coverage and
does not assign historical availability to a present-day download. Historical data
must be independently validated after this forward gate; unsupported earliest-use
timing remains NA / HISTORICAL_FAIL, not retroactive PIT_CERTIFIED.

## Conditional historical reconstruction semantics

The unchanged project policy expressly permits conservative next-session reconstruction
for low-revision daily-close data. Native T86 original-transaction basis excludes later
brokerage adjustments, providing affirmative low-revision evidence; absent exact old
publication timestamps and hypothetical publisher mistakes alone do not force failure.
Acceptance still requires complete date inventory, field-specific censoring, replay,
immutable reconstruction vintage, and an explicit approved semantics assessment.

For an accepted reconstruction, `reconstructed_earliest_use` is the next independently
observed trading session at 09:00 Asia/Taipei, the declared reconstruction cutoff.
The timing basis is `LOW_REVISION_NEXT_SESSION_RECONSTRUCTION_ASSUMPTION`, **not** a
source-guaranteed publication deadline. `historical_available_at` remains unknown;
actual acquisition/validation timestamps are retained separately and never backdated.
Dates come from the hash-pinned 2017–2025 official report calendar. Its terminal date
2025-12-31 maps to 2026-01-02 using official holiday metadata, not 2026 prices.
[TWSE session hours](https://www.twse.com.tw/en/products/system/trading.html) and
[official calendar](https://www.twse.com.tw/holidaySchedule/holidaySchedule?response=html)
support the session boundary, not the T86 release hour.

The 2026-09-24 capture before the next scheduled session strengthens this assumption
but the holiday interval does not establish ordinary overnight delivery. Historical
reconstruction accepts explicitly recorded residual vintage/publication uncertainty;
it is not identical to observed live history. Future use still requires an actual
captured and validated version by the caller's cutoff, with missing/revised data blocked.
No consumer may treat the reconstructed timestamp as permission for strategy use.
Retained output directories may contain superseded intermediate exports. Resolve
only the exact paths/hashes in the final `historical_normalization_manifest.json`;
never glob a directory to assemble a panel or infer that every retained file is current.
Missing securities are NA (never zero); `ALL` report coverage is not a listed-universe
completeness claim. Conflicting retained vintages, invalid schemas and known late or
corrected observations require scoped quarantine and reassessment, never silent overwrite.
