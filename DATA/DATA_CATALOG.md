# Data Catalog

## Repository slimming inventories (2026-10-02)

- Source: approved `GOV-REPO-GITHUB-SLIMMING-20261002` retention transaction.
- Path: `DATA/derived/gov_repo_github_slimming_20261002/`.
- Period/frequency: one governance event on 2026-10-02; no market observations.
- Schema: task-bound file paths, raw size/SHA256, disposition, canonical owner,
  evidence identity and rollback mapping; existing model validation receipts.
- Availability/revision/PIT: governance-time evidence only, research inputs and
  their original PIT/revision status are unchanged; not decision-time alpha.
- Provenance: the exact task/input/base, verified external full snapshot and
  current rollback index recorded in the terminal package.
- Limitations: identical bytes alone do not merge independently timed evidence
  or immutable Module Version identities. No model formation or Freeze occurs.

## T86 observed-version evidence (2026-09-25)

`SRC_TWG_P3_8` has prospective observed-version reconstruction capability, not a
fixed publication SLA or historical PIT certification. The sole source-specific
timing/schema/revision contract is `DATA/T86_OBSERVED_VERSION_CONTRACT.md`.
Raw provenance: ignored `DATA/raw/job3_t86_rebuild_20260925/`; measured coverage,
replay hashes and gaps: `DATA/derived/job3_t86_rebuild_20260925/`.
Verified reconstruction panels: ignored `DATA/cleaned/job3_t86_rebuild_20260925/`;
resolve exact current paths/hashes only through `historical_normalization_manifest.json`.
Historical observed availability remains unknown; separately labeled reconstructed
earliest use is next source-calendar session 09:00 Asia/Taipei under the low-revision
policy assumption, not a source-guaranteed publication deadline.
Daily integer-share fields normalize security code, foreign, trust, dealer and
institutional total net. Early historical foreign is explicitly `LEGACY_FOREIGN_UNSPLIT`.
Full 2017–2025 reconstruction has 2,194 dates / 24,745,170 rows, zero date gaps.
Comparable foreign is NA for 236 legacy dates / 1,737,196 rows; native unsplit
foreign is retained separately. Native total is not independently proven equivalent
across regimes. ALL report rows include non-common-stock instruments, not a complete
listed-stock universe claim. Current 2026 raw is source-certification-only.
Disposition: `HISTORICAL_VERIFIED_RECONSTRUCTION`, not retroactive `PIT_CERTIFIED`.
Strategy/model use remains blocked pending explicit user authorization; no promotion.

Status: ACTIVE

## Data Authority

This file owns data role, provenance class, timing discipline, and formal input status. `DATA/SOURCE_MANIFEST.md` owns concrete source inventory and hashes.

## Current Canonical Foundation

Generation: `GOV64R_FOUNDATION_V1`.

Current Job1/Job2 source and reference requirements are declared by each existing model owner's Reference Data Index and resolved here with source and trust authorities; this does not promote research replay into PIT certification.

Current TW-G truth is the Job2 trust-doctrine reconciliation: 69 conceptual sensors, 36 `FORWARD_PIT_CERTIFIABLE` / `HISTORICAL_VERIFIED_RECONSTRUCTION`, 1 `PARTIAL`, and 32 `PENDING`. The authorized P5R.1/P7R.1 replacements have source/PIT eligibility only; their deterministic risk replay and the unchanged Candidate-B formal row/interval/year evaluation remain required before a formal G ledger or Block-B--G authorization.

Current Job1 frozen-reference identifiers: `JOB80-RESEARCH-CONTRACT` at `DATA/derived/job1_final/job80r_final_research_contract_20260915/job1_research_contract.csv` and `JOB80-RETAINED-LEDGER` at `DATA/derived/job1_final/job80r_final_research_contract_20260915/retained_policy_trade_ledger.csv.gz`; both are `PIT_PROXY_RESEARCH_ONLY` frozen research evidence, never formal promotion inputs.

## Development Boundary

Development and evaluation before forward check:

`2017-01-01` through `2025-12-31`

2026 is sealed until Job 5 except technical checks that do not expose or use strategy outcome.

## Timing / PIT Contracts

Only information available by the decision cutoff may feed upstream decisions.

Important fields should distinguish `source_time`, `event_time`, `publication_time`, `available_at`, `decision_time`, `earliest_executable_time`, and `PIT_status` where relevant.

A value derived from trading-day close may not be used before the next executable trading time unless a valid earlier decision timestamp is proven.

Monthly revenue conservative contract:

- for revenue month `M`, default availability is after market close on `M+1/10`
- earliest use is next tradable open
- individual earlier publication does not automatically justify earlier use under the conservative fixed convention
- shorthand `M+1/11` is acceptable only when it means next tradable day after `M+1/10` close

Quarterly and annual financial statements may be used only after actual filing/publication availability. If actual historical timestamp is unavailable, use a conservative report-specific statutory lag, record the assumption, and fail closed if timing cannot be defended.

Historical decisions must use classifications valid on the signal date. Do not backfill current industry, theme, or taxonomy into historical decisions.

Price-derived historical features must have sufficiently valid corporate-action treatment. Unverified corporate-action heuristics must be quarantined/flagged.

## Future-Derived Fields Prohibited Upstream

The following are evaluation/attribution only and may not feed Select, Entry, or ranking:

- realized PnL
- NAV
- route_return
- MFE
- MAE
- first-hit labels
- future-return labels
- false-stop tags
- completed-path labels unavailable at decision time

Guard tests should prevent accidental upstream use.

## Missing / Uncertified Data

Uncertified, unavailable, or unresolved fields emit `NA`, fail closed where necessary, and must not be silently imputed into formal decisions unless an approved rule permits it.

## Run One Data Meaningfulness Classes

Job 0 classifies Run One data as `MUST_READ`, `STRONG_EVIDENCE`, `DIAGNOSTIC_REFERENCE`, `WORKING_SCRATCH`, `DOWNLOAD_EXCHANGE`, `ARCHIVE_OR_SUPERSEDED`, or `UNKNOWN_PROVENANCE`.

Formal input status is `YES`, `NO`, `DIAGNOSTIC_ONLY`, `PENDING_PROVENANCE`, or `PENDING_PIT_CHECK`.

Carry-forward action is `COPY_AS_SOURCE`, `REGENERATE_IN_RUN_TWO`, `REFERENCE_ONLY`, `EXCLUDE`, or `NEEDS_AUDIT`.

`COPY_AS_SOURCE` means approved for formal source use and does not require physical duplication. Prefer path reference, hash, and manifest. Physical copy only when isolation, portability, or immutability requires it.

## Initial File Classification — Historical Bootstrap Provenance

These bootstrap-era paths are provenance labels, not current clone-existence guarantees. Current model references are resolved by their model-local Reference Data Indexes.

| File | Role | Provenance | Authority status | Destination | Status | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| `DATA/Initials/Initial_Files/yearly_2017.zip` | annual source data package | user-supplied bootstrap input | pending PIT/source certification | `DATA/Initials/` archive, manifest reference | `REFERENCE_ONLY` until Job 0/source audit | contains `yearly_2017.csv` |
| `DATA/Initials/Initial_Files/yearly_2018.zip` | annual source data package | user-supplied bootstrap input | pending PIT/source certification | `DATA/Initials/` archive, manifest reference | `REFERENCE_ONLY` until Job 0/source audit | contains `yearly_2018.csv` |
| `DATA/Initials/Initial_Files/yearly_2019.zip` | annual source data package | user-supplied bootstrap input | pending PIT/source certification | `DATA/Initials/` archive, manifest reference | `REFERENCE_ONLY` until Job 0/source audit | contains `yearly_2019.csv` |
| `DATA/Initials/Initial_Files/yearly_2020.zip` | annual source data package | user-supplied bootstrap input | pending PIT/source certification | `DATA/Initials/` archive, manifest reference | `REFERENCE_ONLY` until Job 0/source audit | contains `yearly_2020.csv` |
| `DATA/Initials/Initial_Files/yearly_2021.zip` | annual source data package | user-supplied bootstrap input | pending PIT/source certification | `DATA/Initials/` archive, manifest reference | `REFERENCE_ONLY` until Job 0/source audit | contains `yearly_2021.csv` |
| `DATA/Initials/Initial_Files/yearly_2022.zip` | annual source data package | user-supplied bootstrap input | pending PIT/source certification | `DATA/Initials/` archive, manifest reference | `REFERENCE_ONLY` until Job 0/source audit | contains `yearly_2022.csv` |
| `DATA/Initials/Initial_Files/yearly_2023.zip` | annual source data package | user-supplied bootstrap input | pending PIT/source certification | `DATA/Initials/` archive, manifest reference | `REFERENCE_ONLY` until Job 0/source audit | contains `yearly_2023.csv` |
| `DATA/Initials/Initial_Files/yearly_2024.zip` | annual source data package | user-supplied bootstrap input | pending PIT/source certification | `DATA/Initials/` archive, manifest reference | `REFERENCE_ONLY` until Job 0/source audit | contains `yearly_2024.csv` |
| `DATA/Initials/Initial_Files/yearly_2025.zip` | annual source data package | user-supplied bootstrap input | pending PIT/source certification | `DATA/Initials/` archive, manifest reference | `REFERENCE_ONLY` until Job 0/source audit | contains `yearly_2025.csv` |
| `DATA/Initials/Initial_Files/飆股.zip` | Run One evidence/workspace pack | user-supplied bootstrap input | evidence only, not authority | `DATA/Initials/` archive, manifest reference | `REFERENCE_ONLY` for targeted Job 0 recovery | large pack, 6560 zip entries, includes prior workspace/log structure |

## Job 1 Materialized Source Evidence

The archived acquisition plan in `HISTORY/requests/DATA-REQ-J1-MONSTER50-PIT-FOUNDATION.md` is planning metadata, not materialized evidence. It cannot change a PIT status or satisfy a current Monster50 prerequisite.

| ID | Role | Local path | Period | PIT status | Known limitations |
| --- | --- | --- | --- | --- | --- |
| `M50-INDUSTRY-RECONSTRUCTION-20260909` | user-approved dated-industry reconstruction inputs | `DATA/derived/monster50_job1/industry_reconstruction_20260909/` | 2017-2025 reconstruction | `USER_APPROVED_VERSIONED_PIT_RECONSTRUCTION_INPUT` | Coverage audit retains a fail-closed residual; no static backfill permitted. |
| `M50-D35-CONTROLLED-COPY` | controlled historical exclusion-rule evidence | `DATA/derived/D35_LOW_GROWTH_EXCLUSION_MINIMIZATION/low_growth_exclusion_minimized_rules_D35.csv` | historical | `DIAGNOSTIC_ONLY` | Outcome-tainted discovery; not a live inference input. |
| `TW-G-GPT-HANDOFF-20260910` | consumed GPT handoff Run One reference/evidence package | `HISTORY/ingress/tw_g_gpt_handoff_20260910/` | historical contracts and PIT input panels | `REFERENCE_ONLY` | Preserves Run One source path, SHA256, authority label, and PIT note in `EVIDENCE_MANIFEST.md`; it is not new Run Two canonical model truth or a materialized daily TW-G state ledger. |
| `TW-G-HISTORICAL-DAILY-FOUNDATION-20260910` | historical deterministic Job 1 TW-G checkpoint | `DATA/derived/tw_g_job1/historical_daily_foundation_20260910/` | 2,194 Taiwan decision dates, 2017-01-03 through 2025-12-31 | `BLOCKED_CHECKPOINT_NON_CANONICAL` | Historical evidence only; it is not the current foundation and does not establish current source/PIT completeness. |
| `TW-G-HISTORICAL-DAILY-FOUNDATION-JOB37-20260912` | historical P2.4-recovery checkpoint | `DATA/derived/tw_g_job1/historical_daily_foundation_job37_20260912/` | 2,194 Taiwan decision dates, 2017-01-03 through 2025-12-31 | `BLOCKED_CHECKPOINT_NON_CANONICAL` | Historical evidence only. The current reconciliation is JOB83R/TW-G3; no single historical sensor recovery promotes the Job2 gate. |
| `TW-G-HISTORICAL-DAILY-FOUNDATION-TWG3-20260913` | current deterministic reconstruction and coverage evidence | `DATA/derived/tw_g_job1/historical_daily_foundation_twg3_20260913/` | 2,194 Taiwan decision dates, 2017-01-03 through 2025-12-31 | `HISTORICAL_RECONSTRUCTION_INPUTS__JOB2_G_GATE_BLOCKED` | JOB2A4 preserves 34 reconstructed contributors, 35 fail-closed sensors, and explicit 2017/P5/P7 gaps under the selected predicate. |
| `TW-G-JOB2A4-FORMAL-READINESS-20260919` | selected Candidate B formal-readiness evidence | `DATA/derived/job2_g_gate/job2a4_formal_g_release_closure_20260919/` | 2,194 Taiwan decision dates, 2017-01-03 through 2025-12-31 | `FORMAL_RELEASE_EVIDENCE__BLOCKED` | 781 row-shape dates and a 781-row contiguous interval exist, but P5/P7 satisfy neither complete-year breadth condition; this is not a released G ledger. |
| `M50-CA-ACCOUNTING-CLOSURE-20260910` | targeted Monster50 corporate-action economic-accounting closure | `DATA/derived/monster50_job1/ca_accounting_closure_20260910/` | 2017-2025 affected paths | `PIT_PROXY_RESEARCH_ONLY` | Official TWT49U snapshots preserve event date/pre-close/reference-price, but all 111 affected events lack required entitlement terms and are fail-closed; no event is a formal adjusted-price certification. |

| ID | Role | Local path | Period | Frequency | Schema | Available-at rule | Revision risk | PIT status | Known limitations |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `M50-INDUSTRY-SEED-TWSE-20170103` | official historical broad-industry seed | `DATA/raw/monster50_pit/TWSE/2017-01-03-expanded-categories/` | as-of `2017-01-03` | dated seed snapshot | raw JSON payloads, normalized membership CSV, reconciliation JSON, source manifest JSON | not certified for historical decision-time use; do not feed formal scanner | historical endpoint may be revised and has no complete event/listing/delisting chain | `PIT_AMBER` | one date only; current rebuilt D31/D36 requires a certified interval chain. D20 Type1/multiplier lineage is legacy-only. |
| `M50-0050-TWSE-202501` | official 0050 monthly OHLCV route probe | `DATA/raw/monster50_pit/TWSE/0050/2025-01/` | `2025-01` only | monthly historical response | raw JSON and local source manifest | retrieval from a historical endpoint is not original decision-time availability | full history, raw/adjusted price reconciliation, and corporate-action event ledger are absent | `PIT_AMBER` | 15 rows only; do not feed a formal scanner, benchmark result, or price-derived feature pipeline. |
| `M50-LEGACY-OHLCV-2017-2025` | recovered nested Run One annual OHLCV packages | read-only `飆股/HISTORY/legacy_sources/` | 2017-2025 | daily | `date,code,name,volume,open,high,low,close` | research proxy only; original availability unknown | vendor, revisions, and corporate-action treatment are absent | `PIT_PROXY_RESEARCH_ONLY` | official 2017-01-03 anchor has 951 exact common rows; usable only with corporate-action quarantine for research validation, never formal certification. |
| `M50-MARKET-TWSE-20170103` | official listed-market day response | `DATA/raw/monster50_pit/TWSE/market/2017-01-03/` | `2017-01-03` | daily | raw response plus normalized OHLCV | historical endpoint retrieval does not prove original availability | raw/adjusted reconciliation absent | `PIT_AMBER` | 982 rows; source bytes/hash are recorded. Do not use for formal scanner or full-period validation. |
| `TWSE-TWT49U-EXRIGHT-2017-2025` | official ex-right/ex-dividend reference-price events | ignored `DATA/raw/monster50_pit/TWSE/ex_right/<year>/` | 2017-2025 | event | raw response plus normalized event rows | event-date close then next session; historical retrieval does not prove original availability | source revision/vintage risk remains | `PIT_PROXY_RESEARCH_ONLY` | 9,002 events; only use to quarantine the event date and next 60 trading sessions in raw-price research replay, never as formal adjusted-price certification. |

## Job2 Block C D5 Reconstruction

| ID | Role | Local path | Period | Frequency | Schema | Available-at rule | Revision risk | PIT status | Known limitations |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `CRASH-D5-TWSE-MI_INDEX-2017-2025` | Crash raw feature foundation | `DATA/derived/job2_block_c/d5_materialization_20260920/` | 2,194 trading dates, 2017-01-03--2025-12-31 | daily | 0050 OHLC/returns/volatility/location; stock breadth; directional volumes; raw SHA/provenance | T close to earliest T+1 execution | retained bytes expose later revisions | `HISTORICAL_VERIFIED_RECONSTRUCTION` | five no-0050 dates, 20D reset after the gap, two high-equals-low rows, and initial mathematical warm-up fail closed; source result is not retroactive PIT certification. |
| `EVALUATION-0050-TOTAL-RETURN-JOB3R-20260921` | formal source-backed evaluation benchmark | `DATA/derived/job3_revision/0050_total_return_20260921/` | 2017-01-03--2025-12-31 | daily / yearly-reset | official monthly 0050 close, official distribution list, TWT49U cross-check, official 2025 split announcement; retained raw bytes and SHA256 manifest | evaluation only; cash distributions reinvest at ex-date close; split preserves units/value | historical endpoint and current retrieval vintage | `PIT_PROXY_RESEARCH_ONLY` | Formal source-backed Total Return reconstruction for benchmark parity only; does not certify frozen strategy inputs, live execution, or performance. |

## Project-wide Forward PIT Gate

`DATA/PROJECT_DATA_TRUST_POLICY.md` is the cross-module forward-PIT and historical-reconstruction authority. Existing source-specific and formal gates remain stricter where they require more.


## Job4 shared observed-universe Opportunity Book

| ID | Source | Path | Period / frequency | Schema / available_at | Revision / PIT status | SHA / limitations |
| --- | --- | --- | --- | --- | --- | --- |
| `JOB4-CAPITAL-ROTATION-BOOK-20261002` | Protected Run One OHLCV; retained MOPS issuer panel; allowlisted native signals; fixed Yellow75 G; TWSE feature quarantine | `DATA/derived/job4_capital_rotation_20261002/opportunity_book.csv.gz` reference index, nine disjoint annual parts | 2017-2025 / source-close daily | 63 static source/feature fields; runtime actual Candidate state view; earliest next observed session; revenue no earlier than M+1/11 | Historical vendor/revision/stock entitlement/universe truth unresolved; `PIT_PROXY_RESEARCH_ONLY` | Exact recipe/input/partition hashes and full readback: `RESULTS/JOB4-CAPITAL-ROTATION-REOPEN-20261002/w2-opportunity-book.json`. Single row copy, no Candidate input bundles. Missing fields stay explicit. No model binding, source certification or adoption granted. |
