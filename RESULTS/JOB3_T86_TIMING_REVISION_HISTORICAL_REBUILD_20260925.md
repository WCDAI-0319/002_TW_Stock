# T86 timing/revision and historical reconstruction

task_id: `JOB3-T86-TIMING-REVISION-HISTORICAL-REBUILD-20260925`
status: `COMPLETE`
terminal_status_sync_token: `JOB3T86REBUILD`
terminal_conclusion: `T86_FORWARD_CERTIFIED__HISTORICAL_REBUILD_VERIFIED`

## Decision and scope

Forward observed-version reconstruction is `FORWARD_PIT_CERTIFIABLE`. Historical
acceptance is **reconstruction, not retroactive PIT_CERTIFIED**. The unchanged trust
policy permits a low-revision next-session assumption with explicit field censoring.
Fresh reconciled validation is `HISTORICAL_VERIFIED_RECONSTRUCTION`: 2,194/2,194
dates and 24,745,170 rows replay successfully, with zero date gaps, accepted duplicate
keys or accepted invalid values. Explicit legacy foreign NA covers 1,737,196 rows.

This bounded source task does not authorize strategy/model use, alpha work, Rescue
reopening, or Job4. Job1/Job2 frozen history and the terminal Job3 Rescue result are
unchanged. No 2026 strategy outcomes, prices/returns, trades, NAV, PnL or labels were
read or used. Current T86 observations were source-provenance/normalization evidence
only; 2026 calendar metadata establishes session boundaries only.

## Forward timing and revision gate

The complete free-source capture/normalize/replay chain was certified at
`2026-09-25T04:54:05.861031+00:00`. The 2026-09-24 source snapshots had identical raw
SHA256 `bb2f2be1e68040b35c18c97851a91259bcda4c2da9967584f303635d3aee8f0e`,
16,765 rows and the known 18-field schema. Availability is the actual completed
capture plus normalization-validation clock, not the source date or an invented
publication hour. The receipt must exist durably before selection.

The first accepted version is pinned. Later changed bytes, failed recapture, or
incomplete capture directories block new use of that report date; previous decisions
retain their original version. There is no stale-date fallback. Certification-cutoff
replay and current report-date admission are recorded separately in
`forward_observations.json`: later failures do not rewrite earlier decisions.
Capability certification is not an assertion of current source uptime.
Final checks replay the certification cutoff successfully; current admission of
the 2026-09-24 report is false because its later failed recapture is retained.

Native notes establish original-day transactions excluding subsequent brokerage
error/account adjustments. They do not promise that TWSE never corrects its own
errors. No fixed free-endpoint publication SLA or non-revision warranty is claimed.
[Official T86](https://www.twse.com.tw/zh/trading/foreign/t86.html),
[native explanatory report](https://www.twse.com.tw/fund/T86?response=html).

## Historical timing and residual risk

The executor's assessment, supported by independent source/spec review, accepts the policy-authorized low-revision
reconstruction assumption; missing old captures/exact timestamps and hypothetical
publisher errors alone are not sufficient grounds to reject it. The September 24
report was captured before the next scheduled session, September 29, because
September 25/28 were holidays and 26/27 a weekend. This strengthens the inference
but cannot establish an ordinary overnight delivery SLA.

`reconstructed_earliest_use` is next actual source-calendar session at **09:00
Asia/Taipei**, labeled `LOW_REVISION_NEXT_SESSION_RECONSTRUCTION_ASSUMPTION`.
`historical_available_at` remains unknown; actual acquisition/validation clocks stay
unchanged. The terminal 2025-12-31 report maps to 2026-01-02 using official calendar
metadata. The next-session cutoff is a reconstruction assumption, not proof of
first publication. Future operation still requires an actually observed/validated
version by the caller's cutoff. [TWSE hours](https://www.twse.com.tw/en/products/system/trading.html),
[official calendar](https://www.twse.com.tw/holidaySchedule/holidaySchedule?response=html).

This retained historical vintage may differ from unobserved original editions.
That residual uncertainty is accepted only within the unchanged low-revision policy.
Conflicting retained vintages, incomplete captures and invalid schemas are quarantined;
missing securities remain NA, never zero/interpolated/outcome-filled.

## Coverage and canonical fields

The acquisition inventory contains all **2,194 source-calendar dates**, with **2,888
retained attempt receipts**, no incomplete directories and no conflicting retained
raw hashes. Fresh full-inventory validation confirms the following counts and all
current export paths/hashes, reconstructed timing fields and explicit foreign NA.

| Year | Dates | Rows | Distinct returned security codes |
| --- | ---: | ---: | ---: |
| 2017 | 246 | 1,818,542 | 29,174 |
| 2018 | 247 | 2,160,822 | 38,235 |
| 2019 | 242 | 2,146,201 | 36,881 |
| 2020 | 245 | 2,335,909 | 44,032 |
| 2021 | 244 | 2,888,894 | 56,923 |
| 2022 | 246 | 2,971,833 | 60,638 |
| 2023 | 239 | 3,014,612 | 65,957 |
| 2024 | 242 | 4,009,389 | 70,815 |
| 2025 | 243 | 3,398,968 | 69,885 |
| Total | 2,194 | 24,745,170 | Not additive across years |

These are all rows returned by `selectType=ALL`, including warrants and other
non-common-stock instruments—not evidence of a complete listed-company universe
and not a strategy universe expansion. Keys are `(report_date, security_code)`;
codes remain text with leading zeroes; all flow quantities are integer shares.

Modern 18-field positions: code 0, ex-foreign-dealer foreign net 3, trust net 9,
dealer net 10, total net 17. Foreign-dealer flow is already included in dealer flow;
do not subtract it or add the separate foreign-dealer column again to the total.

Legacy 15-field positions: code 0, unsplit foreign net 3, trust net 6, dealer net 7,
total net 14. All 5,354 codes on 2017-01-03 reconcile with the independent Chinese
source, with zero net-field mismatches. The old English labels/stale groups are not
silently interpreted as modern semantics. Legacy spans **236 dates, 2017-01-03 to
2017-12-15**, representing **1,737,196 rows**. Its comparable `foreign_net` is NA;
`foreign_net_native` retains the unsplit amount. Modern begins 2017-12-18 and fills
both columns. Every row retains its semantic regime; arithmetic equality is not
claimed as proof of cross-regime foreign equivalence.
`total_net` is the native-regime institutional total. Its independent cross-regime
equivalence is not established; censoring foreign does not establish total continuity.

## Outage, recovery, and evidence preservation

The initial three-worker batch retained 43 dates before self-redirect failures.
Its intermediate inventory had 346 failed and 1,805 unattempted dates; **that was
not published as the terminal result**. It retained 737 attempt receipts before
stopping. A low-frequency official-route probe recovered HTTP 200 at 05:11 UTC;
the same lock continued with one connection and at least 3.5 seconds between
request starts. Retained source bytes were reused. No proxy/access-control bypass,
paid source, new task, or new lock was used. Earlier failures remain in the ledger.
Legacy pre-circuit-breaker interruptions may have unrecorded in-flight HTTP work;
receipt counts are not claimed to count every physical redirect/request.

Capture receipts keep their original states: 236 legacy reports were quarantined
by the modern-only capture decoder, then independently accepted by the explicit
historical decoder. Original receipts were not rewritten to pretend earlier success.

## Reproduction, storage and checks

- Source contract: `DATA/T86_OBSERVED_VERSION_CONTRACT.md`.
- Machine evidence: `DATA/derived/job3_t86_rebuild_20260925/`, especially
  `forward_gate.json`, `historical_attempts.json`, `historical_capture_manifest.json`,
  `historical_normalization_manifest.json`, `historical_validation.json`,
  `historical_semantics_assessment.json`, `independent_review.json`, and `terminal_summary.json`.
- `verification_checks.json` independently verifies all 2,194 current export hashes,
  row counts, all-row timing fields and legacy NA, plus all 11,647 retained artifact
  hashes/sizes (597,836,922 bytes). The 68 other source rows and 85 other dependency
  rows compare unchanged against pre-task main.
- Raw/normalized files: ignored local `DATA/raw/job3_t86_rebuild_20260925/` and
  `DATA/cleaned/job3_t86_rebuild_20260925/`. `artifact_manifest.json` records SHA256,
  size and relative path. **A fresh Git clone does not contain these ignored files.**
  Resolve current panels only through final normalization-manifest paths/hashes;
  retained superseded outputs are evidence, not additional current rows.
- Source calendar: existing official MI_INDEX provenance, SHA256
  `6ba3ba4f0c7448eb341e79be23c1a88ffba3db346e4097345a240b6f58ebad2f`.
  Only dates/source provenance were used, not price values.
- Offline reproduction: `python -m CODE.research.run_job3_t86_rebuild inventory-outage`
  (the mode name inventories all retained attempts, including successful recovery),
  followed by `terminal-evidence`. No new network capture is required for replay.
- Focused tests: four source/capture/runner unittest modules; final rerun passed all
  31 tests. Six scoped authority backup hashes match. Ownership audit and whitespace
  checks pass. Independent Standards and Spec/source reviews are retained.
- Scoped authority rollback: `HISTORY/backup/2026-09-25-t86-rebuild-terminal/`.
  Its verified `authority-originals.zip` preserves exact original bytes across Git
  line-ending normalization; readable copies and entry/archive SHA256 are retained.
  Only the T86 source/dependency rows change; unrelated parsed rows must compare equal.

## Reserved next gate

`JOB3T86REBUILD`: any strategy/model use, Rescue reopening, Job4, paid route, trust-policy
relaxation, or 2026 strategy-outcome use remains an explicit user decision. This
task's source verdict cannot promote or modify the frozen current model.
