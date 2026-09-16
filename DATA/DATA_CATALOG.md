# Data Catalog

Status: ACTIVE

## Data Authority

This file owns data role, provenance class, timing discipline, and formal input status. `DATA/SOURCE_MANIFEST.md` owns concrete source inventory and hashes. `DATA/FOUNDATION_REFERENCE_MANIFEST.csv` is the current integrity index that proves which model/reference artifacts are repo-tracked versus explicitly external hashed dependencies.

## Current Canonical Foundation

Generation: `GOV64R_FOUNDATION_V1`.

The current Job1/Job2 foundation is not the older Job37 checkpoint. Current pointers are:

- frozen Job1 research package: `DATA/derived/job1_final/job80r_final_research_contract_20260915/`;
- causal stacking research evidence: `DATA/derived/job1_alpha_research/job82r_rapid_denominator_stacking_20260916/`;
- current TW-G3 deterministic research foundation: `DATA/derived/tw_g_job1/historical_daily_foundation_twg3_20260913/`;
- Job2 entry-gate reconciliation: `DATA/derived/job2_entry/job83r_twg_gate_20260916/`;
- current TW-G sensor integrity semantics: `MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv`.

Current TW-G3 state is 69 conceptual sensors, 34 research-integrity `COMPLETE`, 1 `PARTIAL`, 34 `PENDING`; project-wide formal historical status remains 0/69 verified and the Job2 gate remains `JOB2_G_GATE_BLOCKED`. Contract/replay existence must not be described as historical PIT completeness.

The bootstrap `DATA/Initials/...` names and older Job37/Job34 entries below are historical provenance labels only. Their presence in this catalog is not a claim that those paths are present in a clean current clone. Current containment/existence truth is exclusively reconciled in `DATA/FOUNDATION_REFERENCE_MANIFEST.csv`; non-repo dependencies are classified there as `EXTERNAL_HASHED_NOT_REPO_CONTAINED` with retained hash/provenance.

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

The paths in this table are bootstrap-era names, not current clone existence guarantees; current external containment/hashes are in `DATA/FOUNDATION_REFERENCE_MANIFEST.csv`.

| File | Role | Provenance | Authority status | Destination | Status | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| `DATA/Initials/Initial_Files/yearly_2017.zip` | annual source data package | user-supplied bootstrap input | pending PIT/source certification | historical bootstrap archive label | `REFERENCE_ONLY` | current containment is external hashed provenance |
| `DATA/Initials/Initial_Files/yearly_2018.zip` | annual source data package | user-supplied bootstrap input | pending PIT/source certification | historical bootstrap archive label | `REFERENCE_ONLY` | current containment is external hashed provenance |
| `DATA/Initials/Initial_Files/yearly_2019.zip` | annual source data package | user-supplied bootstrap input | pending PIT/source certification | historical bootstrap archive label | `REFERENCE_ONLY` | current containment is external hashed provenance |
| `DATA/Initials/Initial_Files/yearly_2020.zip` | annual source data package | user-supplied bootstrap input | pending PIT/source certification | historical bootstrap archive label | `REFERENCE_ONLY` | current containment is external hashed provenance |
| `DATA/Initials/Initial_Files/yearly_2021.zip` | annual source data package | user-supplied bootstrap input | pending PIT/source certification | historical bootstrap archive label | `REFERENCE_ONLY` | current containment is external hashed provenance |
| `DATA/Initials/Initial_Files/yearly_2022.zip` | annual source data package | user-supplied bootstrap input | pending PIT/source certification | historical bootstrap archive label | `REFERENCE_ONLY` | current containment is external hashed provenance |
| `DATA/Initials/Initial_Files/yearly_2023.zip` | annual source data package | user-supplied bootstrap input | pending PIT/source certification | historical bootstrap archive label | `REFERENCE_ONLY` | current containment is external hashed provenance |
| `DATA/Initials/Initial_Files/yearly_2024.zip` | annual source data package | user-supplied bootstrap input | pending PIT/source certification | historical bootstrap archive label | `REFERENCE_ONLY` | current containment is external hashed provenance |
| `DATA/Initials/Initial_Files/yearly_2025.zip` | annual source data package | user-supplied bootstrap input | pending PIT/source certification | historical bootstrap archive label | `REFERENCE_ONLY` | current containment is external hashed provenance |
| `DATA/Initials/Initial_Files/飆股.zip` | Run One evidence/workspace pack | user-supplied bootstrap input | evidence only, not authority | historical bootstrap archive label | `REFERENCE_ONLY` | current containment is external hashed provenance |

## Job 1 / Job2 Current Materialized Evidence

| ID | Role | Current path | Period | PIT / trust status | Known limitations |
| --- | --- | --- | --- | --- | --- |
| `JOB80-FINAL-RESEARCH-CONTRACT-20260915` | frozen Job1 research contract, signal registry, retained trade ledger | `DATA/derived/job1_final/job80r_final_research_contract_20260915/` | 2017-2025 | `RESEARCH_ONLY__NOT_PIT_CERTIFIED__2026_SEALED` | research freeze is reproducible; no portfolio/NAV semantics |
| `JOB82-RAPID-DENOMINATOR-STACKING-20260916` | Rapid global denominator and causal stacking evidence | `DATA/derived/job1_alpha_research/job82r_rapid_denominator_stacking_20260916/` | 2018-2025 evaluable Rapid denominator plus frozen event stacks | `RESEARCH_ONLY` | stacking is Job2 evidence, not yet a live rule |
| `TW-G3-HISTORICAL-FOUNDATION-20260913` | current deterministic TW-G3 research source/coverage/state foundation | `DATA/derived/tw_g_job1/historical_daily_foundation_twg3_20260913/` | 2,194 Taiwan decision dates, 2017-2025 | `RESEARCH_ONLY_NOT_FORMAL_HISTORICAL_VERIFIED` | 2017 has no usable G state; P5/P7 operational coverage remains zero; formal historical verified 0/69 |
| `JOB83-JOB2-GATE-20260916` | current Job2 TW-G entry-gate reconciliation | `DATA/derived/job2_entry/job83r_twg_gate_20260916/` | 2017-2025 | `JOB2_G_GATE_BLOCKED` | exact sensor-family blockers retained; no fabricated fills |
| `M50-INDUSTRY-RECONSTRUCTION-20260909` | user-approved dated-industry reconstruction inputs | `DATA/derived/monster50_job1/industry_reconstruction_20260909/` | 2017-2025 reconstruction | `USER_APPROVED_VERSIONED_PIT_RECONSTRUCTION_INPUT` | not formal PIT certification; no static backfill permitted |
| `M50-CA-ACCOUNTING-CLOSURE-20260910` | targeted corporate-action accounting research closure | `DATA/derived/monster50_job1/ca_accounting_closure_20260910/` | 2017-2025 affected paths | `PIT_PROXY_RESEARCH_ONLY` | entitlement terms remain source-missing for affected events |

## Historical / Superseded Checkpoints

The following remain provenance only and are not current foundation pointers:

- `DATA/derived/tw_g_job1/historical_daily_foundation_20260910/`
- `DATA/derived/tw_g_job1/historical_daily_foundation_job37_20260912/`
- consumed Run One handoff under `HISTORY/ingress/tw_g_gpt_handoff_20260910/`
- outcome-tainted D35 exclusion diagnostic evidence.

## Selected Source-Specific Historical Evidence

| ID | Role | Historical path / identity | Period | Frequency | PIT status | Known limitations |
| --- | --- | --- | --- | --- | --- | --- |
| `M50-INDUSTRY-SEED-TWSE-20170103` | official historical broad-industry seed | historical `DATA/raw/monster50_pit/TWSE/2017-01-03-expanded-categories/` | as-of `2017-01-03` | dated seed snapshot | `PIT_AMBER` | one date only; not a certified interval chain |
| `M50-0050-TWSE-202501` | official 0050 monthly OHLCV route probe | historical `DATA/raw/monster50_pit/TWSE/0050/2025-01/` | `2025-01` only | monthly historical response | `PIT_AMBER` | route probe only; no full 2017-2025 continuity |
| `M50-LEGACY-OHLCV-2017-2025` | recovered Run One annual OHLCV packages | `external://run-one/HISTORY/legacy_sources` | 2017-2025 | daily | `PIT_PROXY_RESEARCH_ONLY` | external hashed dependency; vendor/revision/CA treatment not formally certified |
| `M50-MARKET-TWSE-20170103` | official listed-market day response | historical `DATA/raw/monster50_pit/TWSE/market/2017-01-03/` | `2017-01-03` | daily | `PIT_AMBER` | one-day anchor only |
| `TWSE-TWT49U-EXRIGHT-2017-2025` | official ex-right/ex-dividend reference-price events | historical ignored/local raw route; retained derived evidence only | 2017-2025 | event | `PIT_PROXY_RESEARCH_ONLY` | quarantine support only; not a price-adjustment ledger |

## Project-wide Forward PIT Gate

`DATA/PROJECT_DATA_TRUST_POLICY.md` is the cross-module forward-PIT and historical-reconstruction authority. Existing source-specific and formal gates remain stricter where they require more.
