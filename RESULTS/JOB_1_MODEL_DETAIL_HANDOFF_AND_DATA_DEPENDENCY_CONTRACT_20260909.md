# Job 1 Model Detail Handoff And Data Dependency Contract

Date: 2026-09-09
Status: DISPATCH_CONTRACT

## Mission

This is the mandatory pre-Job-1 execution gate.

Do **not** start model optimization, backtests, Stage A/B/C, portfolio work, or Job 2 in this job.

The only objectives are:

1. transfer the final Run One / Run Two model details into one self-contained operational specification;
2. enumerate exact data dependencies, source locations, filenames, provenance/PIT state, and missing-file status;
3. perform targeted local Run One recovery for explicitly missing artifacts only;
4. reconcile contradictions without reopening model-generation choice;
5. run `check and push` after the handoff is complete;
6. stop so Central can independently re-read and verify that the model details and data dependencies are understood correctly.

Run One is read-only.

## Authority Rule

Model-generation choices are fixed for this handoff. Historical files are evidence, not authority. Do not choose a different model merely because it has a higher D-number.

If two sources conflict, record the conflict explicitly and resolve by the latest explicit component-authority decisions already present in Run Two, unless a later explicit user decision overrides them.

Do not infer unknown parameters.

## Mandatory First Step — Build The Detailed Operational Handoff

Create/update exactly one primary handoff specification:

`MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml`

A future operator must be able to implement the model from this file without broadly rediscovering Run One.

The file must contain, at minimum, the following.

### 1. Monster50

Current incumbent lineage:

`D31/D36 -> D44 -> D42/D43 -> D69 -> D72`

Checkpoint/reference: D47. D50 QUALITY/BALANCED are retained alternatives only. D20 Type1/taxonomy/multiplier lineage is legacy/superseded and must not be revived as current authority.

#### D31 exact ignition clauses

M50D23-0001 STRONG:
`industry_rs20 <= 0.0959404266919 AND vol20 <= 0.0492100778763`

M50D23-0001 WEAK:
`stock_vs_ind20 <= 0.851934897703 AND ret60 <= 1.11507936508`

M50D23-0006 STRONG:
`industry_rs20 <= 0.103831121521 AND vol5_20 >= 3.34539545426`

M50D23-0006 WEAK:
`industry_rs20 >= 0.00873596277146 AND ret20 <= 0.795691408487`

Strong-before-Weak overlap handling and de-duplication must be documented.

#### D36 exact exclusions

Run Two already recovered the three Monster50 exclusions in:

`MODEL/Monster50/MONSTER50_CURRENT_INCUMBENT_SPEC.md`

They must be copied verbatim into the operational spec.

The original D35/D36 minimized set was eight rules total across Monster50 + Rapid20. Recover the **five Rapid20 exclusions** by targeted local Run One search if they are not already explicit in Run Two.

Primary expected original file:

`DATA/derived/D35_LOW_GROWTH_EXCLUSION_MINIMIZATION/low_growth_exclusion_minimized_rules_D35.csv`

Known original fingerprint:

- size: 1743 bytes
- SHA256: `b7f10c56daa97a0843a48cf716663d0da32affda7d8fa73d7a8cb0695cc2b15b`

Expected backup route:

`HISTORY/backup/2026-09-03-d78-current-state-cleanup/DATA/derived/D35_LOW_GROWTH_EXCLUSION_MINIMIZATION/low_growth_exclusion_minimized_rules_D35.csv`

Search the local Run One evidence root only for this exact filename and/or SHA256. Do not broadly rescan Run One.

If exact bytes are found, verify SHA256 and record the recovered path.

If not found, reconstruct deterministically from D34/D35 code and inputs and require the archival fingerprint:

- 15 validated candidates -> 8 minimized rules
- combined entries 204 -> 187
- low-growth removed 16
- target hits lost 1
- hit rate 32.84% -> 35.29%
- Monster50 64 -> 59
- Rapid20 140 -> 128

If reconstruction does not reproduce the fingerprint, mark `D36_EXACT_SET_UNRESOLVED` rather than guessing.

#### D44

Selected rule: `D44-FE-D10-MFE15-DD15`

- check_bd = 10
- min_mfe_by_check = +0.15
- max_drawdown_by_check = -0.15

#### D42/D43

Selected rule: `D42-HOLD30-EXITWARN`

- trigger node = +0.30
- continuation target = +0.50
- terminal horizon = 40bd

Warning/hold formulas must be copied from Run One implementation, including:

- `EXIT_BREAKDOWN_RISK`
- `EXIT_REVERSAL_DAY`
- `HOLD_TREND_INTACT`
- `HOLD_PULLBACK_ABOVE_MA5`

Do not abbreviate them to labels only.

#### D69

Selected rule: `D69-M50-LOSS-LOOP-WEAK-CAP3-ADDON-CAP2-10D`

- lookback = 10 days
- Weak: block after 3 prior same-code weak entries
- Balanced Addon: block after 2 prior same-code addon entries
- Strong: excluded from this block
- Monster50 only

#### D72

Selected rule: `D72-C6-WEAK-ONLY-REPEAT-D3-GUARDED`

- no Entry block
- repeated Weak pressure may tighten failure check D5 -> D3
- Addon stays D5
- Strong is not targeted
- Monster50 only

#### Monster50 source state

Record the Run One final source closure, not an invented source:

`DATA/D93_MONSTER50_SOURCE_TO_GENERATED_CLOSURE.md`

Required original D31 semantics need dated industry membership/intervals. Current/static industry backfill is forbidden.

The Run One conclusion is `HISTORICAL_ONLY` / source truth not sufficient for honest forward generation. Record which fields would be required for a future external repair:

- stock/code
- industry identifier/name
- valid_from
- valid_to
- source/vintage
- available_at

Also record related diagnostic locations under Run One `DATA/derived/monster50_pit/`.

### 2. Rapid20

Current lineage:

`RAPID20-D93-8-GENERATED-SCANNER -> D32/D36 -> D46 family`

D58/D62 are later repair evidence, not current source truth. D56 sensitivity only. D63/D64 historical/regression only.

#### D93-8 generator exact feature formulas

Include exact formulas for:

- ret60
- ret10
- ret20
- vol20
- vol5_20
- rs20 vs 0050

Include exact signal gates:

- pit_valid true
- training_end < signal_date
- lane == RAPID_ONLY_V2
- ca_quarantine_clean true
- every feature >= its prior-year threshold

Recovered event tables are comparison-only and forbidden as live signal sources.

#### Rapid20 exact yearly threshold table

Copy the complete 2018-2025 table from Run One:

`DATA/derived/S-M10-001/n100_rapid_only/RAPID20_PIT_THRESHOLDS_PARAM_REBUILD_V1.csv`

Record:

- all five threshold values for every year 2018-2025
- method `PIT_PRIOR_CALENDAR_YEARS`
- training_start/training_end
- pit_valid
- lane
- source_hash_ref

Original proof SHA256:

`465cfb0d294c4571481be25f26e4638f1e26b289627a30db496aa85d3b2bf205`

Record the D93-8 closure source document:

`DATA/D93_8_RAPID20_LIVE_SCANNER_RECONSTRUCTION.md`

And raw-market source packs used by Run One closure:

- `HISTORY/legacy_sources/01_Raw_Market_2017_2021.zip`
- `HISTORY/legacy_sources/02_Raw_Market_2022_2025.zip`

#### D46 exact family

Record all three, not only Max:

- `D46-FAST-T30-10BD`
- `D46-MAX-T40-20BD`
- `D46-BAL-HIT30-TRAIL12-15BD`

Copy exact activation/target, trailing giveback, failure check, minimum MFE, maximum drawdown, close-return failure condition, and max-hold values from Run One code/evidence.

#### D58/D62/D63/D64

Record their exact authority status and recovered rules where known, but do not promote them into current Rapid20 source truth.

### 3. Crash / M10

Record current architecture boundary:

`raw market -> D5 features -> D7 stage/permission/regime -> D68-C4 permission policy`

Selected policy strong prior:

`D68-C4-RED-PLUS-BROAD-STRESS-WEAK`

Record exact behavior:

- RED blocks all
- BROAD_STRESS blocks Weak/Addon only
- otherwise no broad crash block

Do not let M10 rank candidates or expand G.

### 4. TW-G

This handoff must contain the **full detailed TW-G contract**, not merely the name `TW-G`.

Mandatory Run One sources:

- `DATA/TW_G_V01_MARKET_SAFETY_SPEC.md`
- `DATA/TW_G_V02_P2_P7_CONTRACT.md`

v0.2 supersedes v0.1 only where explicitly stated; preserve v0.1 P1/helper/action/coupling/recovery contracts and use v0.2 for P2-P7 exact formula design, coverage-adjusted StressBreadth, P4 forward-policy trajectory, Red terminology, and source/PIT planning.

The operational spec must copy/encode:

- P1-P7 design budgets: 25/15/20/12/12/8/8
- WeightedMean formula
- Top2Tail formula
- PoolRisk = 0.70 WeightedMean + 0.30 Top2Tail
- Pool state thresholds
- PIT percentile windows/warm-up rules
- coverage categories and Red vote rules
- coverage-adjusted StressBreadth
- P1 x P3 coupling rules
- G action caps: GREEN 1.00 / YELLOW 0.80 / ORANGE 0.50 / RED 0.00 / Recovery Wave2 0.65
- Yellow trigger
- Wave1 rebound/pullback rules
- Wave2 Route A / Route B and global confirmation rules
- full P1 sensor table with weights/formulas/eligibility
- full P2 sensor table with weights/formulas
- full P3 sensor table with weights/formulas
- full P4 sensor table with weights/formulas, including Realized Fed Tightening and Forward Policy Trajectory
- full P5 sensor table with weights/formulas
- full P6 sensor table with weights/formulas
- full P7 sensor table with weights/formulas
- P1 Velocity and Acceleration formulas
- Fast-Red / single-pool evidence terminology and scope
- source/PIT readiness for every sensor, including exact missing/commercial-feed candidates where documented

Do not substitute old D79-B G caps (1/.75/.25) for TW-G. Those are historical/diagnostic portfolio-governor values and not current TW-G action caps.

### 5. M / I

M strong prior = D79 allocation/ranking behavior.

Record:

- `candidate_score = I * M = M`
- G is outer exposure cap only
- G does not participate in ranking
- I = 1.00 neutral

Internal M bucket/score mapping may be marked `DEFER_TO_JOB_2` if not needed for Job 1; do not spend this job optimizing or reconstructing Job 2 behavior.

### 6. Regression / downstream boundaries

Record:

- D73/D74/D75 = regression/freeze evidence, not formal source truth
- D77/D78 = downstream portfolio/sizing/0050 evidence; not Job 1 component authority
- 2026 outcomes remain sealed

## Mandatory Second Step — Data Dependency Manifest

Create:

`DATA/Download/Run1_Final_Handoff_20260909/JOB1_DATA_DEPENDENCY_MANIFEST.md`

For every required input, list:

- consumer module
- field/table required
- exact filename
- expected Run One path
- alternate/backup path
- known SHA256/size if available
- decision-time/available_at rule
- PIT/source status
- whether present in Run Two
- whether local Run One search is required
- recovery action if missing
- whether absence blocks Job 1 or is Job 2/deferred

At minimum cover:

- 2017-2025 raw OHLCV packs
- 0050 benchmark rows
- Rapid20 threshold proof table
- D35/D36 minimized exclusion file
- Monster50 dated industry membership requirement
- Monster50 diagnostic industry artifacts
- corporate-action/adjusted-price truth status
- monthly-revenue timing/source status where relevant to historical pool provenance
- TW-G sensor source matrices
- D5/D7 M10 inputs/source state

## Mandatory Third Step — Targeted Missing-File Search

Search the local Run One evidence root **only for explicitly named missing artifacts** from the dependency manifest.

Priority target is D35/D36 exact minimized rule set.

Do not perform a broad historical-model rescan.

Any recovered artifact copied into Run Two must preserve provenance and be placed under the appropriate controlled evidence/data location. Do not mutate Run One.

## Mandatory Fourth Step — Internal Consistency Audit

Before `check and push`, generate:

`RESULTS/JOB_1_MODEL_DETAIL_HANDOFF_VERIFICATION_20260909.md`

It must answer PASS/FAIL for:

1. Can an operator identify the final model owner for every component without rediscovering Run One?
2. Are all known exact Monster50 D31/D36/D44/D42/D69/D72 parameters present?
3. Are all known exact Rapid20 D93-8 thresholds/formulas and D46 parameters present?
4. Is TW-G represented at sensor/formula/source-contract level rather than label-only?
5. Are Crash/M10, M, and I boundaries explicit?
6. Is every data dependency mapped to exact source path/filename/status?
7. Are missing/unrecoverable items explicit and fail-closed?
8. Are legacy/regression-only artifacts clearly excluded from current source truth?
9. Is 2026 sealed?
10. Did the job avoid model research/backtesting/optimization?

Completion requires all applicable items PASS; unresolved source availability may still PASS if explicitly documented as unavailable and fail-closed rather than guessed.

## Check And Push

After all three deliverables are complete, execute the repository `check and push` checkpoint gate exactly as defined by current governance/HANDOFF.

Do not start model expansion after the checkpoint.

## Completion State

Stop at:

`JOB_1_MODEL_DETAIL_HANDOFF_CHECKED_AND_PUSHED__AWAITING_CENTRAL_REVERIFICATION`

Central will then independently re-read the operational model spec, dependency manifest, verification report, and relevant source files to confirm the handoff is genuinely understood before Job 1 model work proceeds.
