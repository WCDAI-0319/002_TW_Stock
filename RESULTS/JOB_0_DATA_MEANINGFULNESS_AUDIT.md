# Job 0 Data Meaningfulness Audit

Status: IN_PROGRESS

## Scope

This audit classifies Run One data/evidence areas by meaning and carry-forward action for Run Two.

No large source pack was unpacked. No Run One file was modified. No model tuning, formal backtest, or 2026 outcome use was performed.

## Run One Data Role Map

| Run One area | Meaningfulness | Formal input status | Carry-forward action | Notes |
| --- | --- | --- | --- | --- |
| `HISTORY/legacy_sources/01_Raw_Market_2017_2021.zip` | `STRONG_EVIDENCE` | `PENDING_PROVENANCE` | `REFERENCE_ONLY` then targeted audit | Read-only raw market source pack; may become source reference only after Run Two source/PIT checks. |
| `HISTORY/legacy_sources/02_Raw_Market_2022_2025.zip` | `STRONG_EVIDENCE` | `PENDING_PROVENANCE` | `REFERENCE_ONLY` then targeted audit | Same as above. |
| `HISTORY/legacy_sources/03_Fundamentals_Database.zip` | `STRONG_EVIDENCE` | `PENDING_PIT_CHECK` | `REFERENCE_ONLY` then targeted audit | Potential fundamental source, but Monster50 closure identified PIT/taxonomy/timestamp gaps. |
| `HISTORY/legacy_sources/00_Recovery_Anchor_CORE.zip` | `DIAGNOSTIC_REFERENCE` | `NO` | `REFERENCE_ONLY` | Recovery/lineage anchor, not formal Run Two input. |
| `HISTORY/legacy_sources/04-06_Legacy_Archive_Part_*.zip` | `DIAGNOSTIC_REFERENCE` | `NO` | `REFERENCE_ONLY` | Historical archive packs; targeted reads only when needed for lineage/failure memory. |
| Run One `DATA/DATA_PIT_CERTIFICATION_FINAL.md` and derived folder | `STRONG_EVIDENCE` | `PENDING_PIT_CHECK` | `REFERENCE_ONLY` then selectively rebuild | Useful certification matrix and FRED materialization evidence; Run Two should rebuild/certify rather than blindly copy values. |
| Run One `DATA/TW_G_V02_P2_P7_CONTRACT.md` and derived folder | `MUST_READ` | `PENDING_PIT_CHECK` | `REGENERATE_IN_RUN_TWO` | Formula design strong prior for TW-G; source certification remains required. |
| Run One `DATA/D93_G_M10_FORWARD_CLOSURE.md` and derived folder | `MUST_READ` | `DIAGNOSTIC_ONLY` for old rows; `PENDING_PIT_CHECK` for contracts | `REGENERATE_IN_RUN_TWO` | M10 repaired as generated contract; G remains blocked. |
| Run One `DATA/D93_8_RAPID20_LIVE_SCANNER_RECONSTRUCTION.md` and derived folder | `MUST_READ` | `PENDING_PIT_CHECK` | `REGENERATE_IN_RUN_TWO` | Strongest repaired generated lane; recovered events are comparison-only. |
| Run One `DATA/D93_MONSTER50_SOURCE_TO_GENERATED_CLOSURE.md` and derived folder | `MUST_READ` | `DIAGNOSTIC_ONLY` | `REFERENCE_ONLY` plus possible separate source mission | Monster50 current source chain is historical-only; behavioral hypotheses preserved. |
| Run One module version files under `MODEL/<Module>/*.md` | `MUST_READ` | `DIAGNOSTIC_ONLY` as old authority; contract evidence for Run Two | `REFERENCE_ONLY` and migrate contracts | Used for contract inheritance, not copied as Run Two model truth. |
| Run One `DATA/derived/D73`, `D75`, `D76`, `D77`, `D79`, `D80*`, `D82-D92` performance/attribution/profit outputs | `DIAGNOSTIC_REFERENCE` | `DIAGNOSTIC_ONLY` | `REFERENCE_ONLY` | Useful for failure memory and attribution; not formal performance truth or upstream input. |
| Run One `RESULTS/**/manifest.json` and reports | `DIAGNOSTIC_REFERENCE` | `DIAGNOSTIC_ONLY` | `REFERENCE_ONLY` | Useful to locate artifacts and hashes; not authority. |
| Run One `DATA/Download/**` | `DOWNLOAD_EXCHANGE` | `NO` unless materialized into governed paths | `EXCLUDE` by default | Temporary inbound exchange; only read if a current authority references it. |
| Run One `DATA/raw/.gitkeep`, `DATA/cleaned/.gitkeep`, scratch-like folders | `WORKING_SCRATCH` | `NO` | `EXCLUDE` | No direct carry-forward without evidence manifest. |
| Run Two `DATA/Initials/Initial_Files/yearly_2017.zip` through `yearly_2025.zip` | `STRONG_EVIDENCE` | `PENDING_PROVENANCE` and `PENDING_PIT_CHECK` | `REFERENCE_ONLY` then targeted audit | User-supplied annual packages; require schema/source/available_at audit before formal use. |

## Trusted-Base Candidates

These are not yet approved Run Two formal inputs, but are the highest-value candidates for targeted audit:

- Run Two annual source packages `yearly_2017.zip` through `yearly_2025.zip`
- Run One read-only raw market source packs
- Run One source/PIT certification matrices as evidence of known gaps
- Run One Rapid20 D93-8 scanner code/tests as implementation reference
- Run One M10 generated closure code/tests as implementation reference

## Excluded From Formal Input

- accepted-path ledgers
- post-hoc PnL/NAV/MFE/MAE outputs
- historical best/tuning tables
- non-PIT performance reports
- recovered event tables before generated source exists
- temporary `DATA/Download/**` exchange material unless governed adoption exists

## Initial Source/PIT Gap Map

| Gap | Affects | Current action |
| --- | --- | --- |
| Corporate-action adjusted price convention not fully certified | raw OHLCV features, Rapid20, M10, Monster50 | Source/PIT audit before formal use |
| Company-level monthly revenue filing timestamps/vintages absent | Monster50/fundamental features | Conservative timing only or separate source repair |
| Historical broad industry membership contaminated/incomplete | Monster50, sector/taxonomy features | Do not backfill current taxonomy; separate taxonomy source mission |
| Semiconductor Type1 dated membership missing | Monster50 | Separate source/taxonomy mission or user-approved replacement definition |
| Industry multiplier ledger missing | Monster50 | Do not reconstruct from outcomes |
| G1/G2/G4/G5 source/freeze gaps | TW-G/G | G source/PIT/freeze mission required |
| Rapid20 D56/D58 quick-exit ownership unresolved | Rapid20 Profit/Exit | User/coordinator decision package required |

## Next Job 0 Work

Run Skill Inheritance Audit for Run One `SKILLS/*/SKILL.md`.
