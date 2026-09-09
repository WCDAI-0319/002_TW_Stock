status: READY
watcher_execution: MANUAL
task_id: JOB_1_FULL_COMPLETION_SOURCE_GENERATED_20260909
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input — Complete Job 1 End-to-End

## User Authorization

The user explicitly authorizes Codex to complete **Job 1 — Core Trade Model** end-to-end in one continuous execution and then stop at the Job 1 user gate.

Do not stop after an intermediate success. Continue through source closure, fresh feature generation, Monster50 validation, Rapid20 closure, integrated conclusion, self-check, `check and push`, and final Job 1 state unless a genuine evidence/source blocker cannot be resolved within current authority.

If a blocker remains, finish all unaffected work and produce the final fail-closed Job 1 package. Do not merely repeat an old blocker without testing the newly approved source package.

**No Job 2. No 2026 strategy outcomes.**

Execution baseline: repository `main` at or after `f088872f7810780b012dd54b60f713749b2ef338`.

Git history and old dispatches are provenance, not current authority. Do not infer current model/version authority from commit chronology.

---

# 1. Authority / Read Order

Read in this order:

1. `README.md`
2. `AGENTS.md`
3. `CENTRAL/SPEC.md`
4. `CENTRAL/ROADMAP.md`
5. `RESULTS/JOB_1_FINAL_COMPLETION_EXECUTION_CONTRACT_20260909.md`
6. `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml`
7. `DATA/Download/Run1_Final_Handoff_20260909/JOB1_DATA_DEPENDENCY_MANIFEST.md`
8. `DATA/Download/Job1_Industry_Reconstruction_20260909/JOB1_INDUSTRY_INPUT_README.md`
9. `MODEL/Monster50/MONSTER50_CURRENT_INCUMBENT_SPEC.md`
10. `CENTRAL/CURRENT_STATUS.md`
11. `HANDOFF.md`
12. only exact implementation/source files referenced by those authorities.

Run One remains read only. Do not broadly rescan Run One. Use exact referenced paths only.

## Authority reconciliation rule

`CENTRAL/CURRENT_STATUS.md`, `HANDOFF.md`, the old execution-contract blocker wording, and the old dependency-manifest line saying Monster50 dated industry membership is missing predate the newly approved industry reconstruction package.

The package at:

`DATA/Download/Job1_Industry_Reconstruction_20260909/`

is explicitly marked:

`USER_APPROVED_VERSIONED_PIT_RECONSTRUCTION_INPUT`

Therefore the old statement **“no dated-industry source supplied” is stale for source availability**. It is not permission to assume success. Codex must materialize the intervals and prove coverage/integrity. If those checks pass, reconcile the stale status documents and proceed. If they fail, prove the residual blocker precisely and fail closed.

The new package supersedes only the old dated-industry availability blocker; it does not waive raw OHLCV, corporate-action, PIT, or validation requirements.

---

# 2. Hard Boundaries

Non-negotiable:

- Development / validation: **2017-01-01 through 2025-12-31 only**.
- **2026 strategy outcomes remain sealed.** Do not inspect/use 2026 winners, losers, returns, regimes, or anecdotes for selection, tuning, validation, rescue, or narrative support.
- No Job 2 portfolio/NAV/allocation/sizing/TW-G/G/Crash-Recovery optimization.
- G/TW-G/Crash/M may be touched only for Job 1 contract compatibility if existing authority requires it; do not optimize them.
- Run One is READ ONLY.
- No accepted-trade table as source truth.
- No future PnL, NAV, MFE, MAE, first-hit, future-high, future-return, or other outcome fields as contemporaneous inputs.
- No current/static industry backfill.
- Historical-date TWSE/TPEx PE/category endpoint industry labels are **not PIT industry truth**.
- No year-specific rescue rules.
- No silent industry-free Monster50 replacement.
- Do not promote historical outcome-selected D31/D36 or D32/D36 thresholds as forward-valid merely because archival replay is strong.
- D73/D74/D75 remain regression/freeze evidence only.
- Preserve existing component generation/version ownership unless current authority explicitly permits replacement under `CLEAR_ROBUST_WIN`.

Before governance/workflow/authority/file-architecture mutations, follow current backup policy. Do not create unnecessary duplicate reports or dispatch files.

---

# 3. Phase A — Preflight and Source Reconciliation

Create/update:

`RESULTS/JOB_1_FINAL_COMPLETION_PREFLIGHT_20260909.md`

Required checks:

1. Confirm repository identity, branch, and clean execution baseline.
2. Confirm `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml` fixes the current Monster50/Rapid20 generation and exact known parameters; do not reopen generation choice.
3. Confirm all files in the approved industry reconstruction package are present/readable and preserve evidence grades.
4. Locate the exact approved/read-only raw 2017-2025 OHLCV and 0050 source path(s) required by the current implementation, using only the operational spec/dependency manifest/targeted Run One references.
5. Make corporate-action / adjusted-price / next-open execution handling explicit. Do not silently assume an adjustment convention.
6. Separate parameter completeness from source/PIT certification.
7. Reconcile the stale old “no dated industry source” wording only after the new package has been tested.

Preflight outcome:

- `PASS_READY_FOR_JOB1_EXECUTION`, or
- `FAIL_PARAMETER_OR_AUTHORITY_GAP` only for a concrete non-resolvable authority/parameter gap.

A stale status document is not a valid reason to stop.

If a source issue is discoverable/repairable from already authorized evidence, repair it and continue. Do not ask the user mid-run for matters resolvable from existing authority.

---

# 4. Phase B — Materialize PIT Historical Industry Intervals

Use the approved package:

- `industry_anchor_2025_immutable_compact.csv`
- `industry_code_name_map_2025.csv`
- `industry_change_events_2017_2025_audited_compact.csv`
- `listing_initial_industry_2017_2025_compact.csv`
- `tpex_termination_2017_2025_compact.csv`
- package audit files

Reconstruction semantics:

`immutable 2025 Wayback anchor + audited dated industry changes + post-2017 listing/market segments + actual tradable presence from approved raw OHLCV/universe`

Materialize `industry_intervals_2017_2025.csv` at the repo-approved derived-data location and record its exact path/hash/provenance in the Job 1 evidence.

Required interval fields include at least:

- market
- code
- industry_code
- normalized industry_name
- valid_from
- valid_to
- provenance/evidence grade sufficient to trace interval construction

Apply package alias rules exactly:

- `其他業` == `其他`
- `觀光事業` == `觀光餐旅`
- `電子商務` == `電子商務業` as label alias only; do not collapse to `數位雲端` without dated event
- market-specific financial label normalization: TWSE=`金融保險`, TPEx=`金融業`

Required integrity gates:

1. no overlap within `market + code`;
2. no unexplained gap during actual tradable presence;
3. no unresolved event-chain conflict;
4. no active interval before a post-2017 listing segment begins;
5. no interval continuing beyond actual termination/market-transfer presence;
6. label aliases do not create fabricated transitions;
7. evidence grades remain intact; secondary-corroborated rows are not relabeled official-primary;
8. every Monster50-required raw-OHLCV tradable security-date has dated industry membership.

Mandatory closure metric:

`missing_historical_tradable_security_date_industry = 0`

If non-zero, diagnose and repair from already authorized package/raw evidence before continuing. Fail closed only if the residual truly requires a new external source/user decision.

Do not stop after this phase if it passes.

---

# 5. Phase C — Fresh Source-Generated Features

Generate decision-time features **freshly** from approved raw 2017-2025 market data plus the newly materialized dated industry intervals.

Monster50 feature family includes:

- `industry_rs20`
- `stock_vs_ind20`
- `vol20`
- `ret60`
- `vol5_20`
- `ret10`
- `ret20`

Critical rule:

`industry_rs20` and `stock_vs_ind20` MUST be freshly generated from the materialized PIT industry intervals + approved raw OHLCV using the exact current builder semantics. Do not consume legacy/precomputed `industry_rs20`, `stock_vs_ind20`, accepted-candidate feature tables, or archived accepted trades as source truth.

Do not invent formulas. Recover only the exact existing builder implementation if a formula is not explicit in the operational spec.

Feature-generation audit must prove:

- no 2026 rows;
- no future-outcome field used at decision time;
- industry join is as-of signal date;
- benchmark/0050 context uses only information available by the relevant cutoff;
- warm-up windows are honored;
- missing rows are not filled from future/current classification;
- corporate-action treatment is explicit and consistent with execution semantics.

Do not stop after feature generation if it passes.

---

# 6. Phase D — Monster50 Primary Lane End-to-End

Monster50 remains the Job 1 primary/core lane.

Run the full fresh pipeline:

`Universe -> Select -> Entry -> Profit -> Exit -> Independent Trade Ledger`

Never begin from historical accepted trades.

Use current authority from `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml`, including the exact current scopes/priors for:

- D31/D36 select-entry
- D44 failure exit
- D42 hold/profit/exit-warning logic
- D69 Monster50 repeat-loss permission overlay
- D72 C6 company-memory exit overlay
- D47 checkpoint
- D50 QUALITY/BALANCED retained comparison alternatives where required

Preserve Strong-before-Weak, then date-code dedupe, then exclusions according to current operational authority.

Historical outcome-selected discovery remains historical evidence. The task is to validate the current rebuilt/source-generated lane, not to pretend the old discovery was forward-valid.

## Stage A — sanity / PIT / coarse viability

At minimum:

- source/PIT sanity
- universe/signal/trade-chain sanity
- next-open / execution feasibility
- duplicate `date,code` sanity
- sample/trade density
- average/median return per trade
- profit factor
- coarse downside/tail behavior

## Stage B — structural robustness

At minimum:

- yearly 2017-2025 behavior where valid warm-up coverage exists
- downside/tail behavior
- concentration by code / industry / period
- execution/liquidity feasibility
- parameter-neighborhood stability for serious candidates
- Select × Entry interaction sanity
- Profit × Exit interaction sanity
- comparison against retained alternatives where contract requires it

## Stage C — temporal / adversarial validation

At minimum where applicable:

- walk-forward / rolling validation
- leave-one-year-out or equivalent temporal robustness
- neighboring-parameter robustness
- regime/stability review without Job 2 market-safety optimization
- adversarial failure review for any proposed freeze candidate

Primary Job 1 objective remains maximizing net expectancy/trade subject to sufficient density, stability, downside control, concentration sanity, and execution feasibility. Use 0050 total return as the formal benchmark where the current contract calls for benchmark comparison.

Required output:

`RESULTS/JOB_1_MONSTER50_FINAL_CLOSURE_20260909.md`

Allowed Monster50 state:

- `MONSTER50_FREEZE_CANDIDATE`
- `MONSTER50_SOURCE_BLOCKED__USER_DECISION_REQUIRED`
- `MONSTER50_VALIDATION_FAILED__USER_DECISION_REQUIRED`

Do not force a freeze. Do not preserve a stale source blocker after the new source chain actually passes.

---

# 7. Phase E — Rapid20 Challenger Closure

Rapid20 remains secondary/challenger and must not automatically replace Monster50.

Use only current authority:

`D93-8 generated scanner -> D32/D36 strong prior -> D46 family`

with:

- raw OHLCV + 0050
- exact prior-year thresholds from the operational spec/proof chain
- `training_end < signal_date`
- 60-session corporate-action quarantine
- current source/PIT maturity kept explicit

Do not revive D56/D58/D62/D63/D64 beyond their documented sensitivity/diagnostic/rejected/historical status unless current forward-valid evidence under existing authority demonstrates otherwise.

Validate to the maximum level the certified source permits:

- threshold PIT correctness
- source certification
- trade density
- average/median return per trade
- profit factor
- downside tail
- yearly stability
- concentration
- execution feasibility
- Stage A/B/C where legitimate

Required output:

`RESULTS/JOB_1_RAPID20_FINAL_CLOSURE_20260909.md`

Allowed Rapid20 state:

- `RAPID20_FREEZE_CANDIDATE`
- `RAPID20_RESEARCH_CANDIDATE_ONLY`
- `RAPID20_SOURCE_BLOCKED`
- `RAPID20_VALIDATION_FAILED`

---

# 8. Phase F — Integrated Job 1 Conclusion

Create/update:

`RESULTS/JOB_1_FINAL_CONCLUSION_PACKAGE_20260909.md`

It must state unambiguously:

1. exact Job 1 recommended final state;
2. Monster50 final candidate/status;
3. Monster50 source/PIT status and whether the newly approved industry reconstruction chain closed the old blocker;
4. KPI support only where formally supported;
5. robustness/downside/concentration/execution findings;
6. Rapid20 final candidate/status and role;
7. exact frozen/non-frozen component ownership;
8. unresolved source/validation limitations;
9. exact implication for Job 2 eligibility;
10. the exact user decision required next.

Allowed integrated final states only:

- `JOB_1_CORE_TRADE_MODEL_FREEZE_CANDIDATE__AWAITING_USER_DECISION`
- `JOB_1_PRIMARY_SOURCE_BLOCKED__AWAITING_USER_DECISION`
- `JOB_1_VALIDATION_FAILED__AWAITING_USER_DECISION`

Never convert blocked/failed into freeze by assumption.

---

# 9. Phase G — Fresh-Operator Self-Check

Create/update:

`RESULTS/JOB_1_FINAL_COMPLETION_SELF_CHECK_20260909.md`

A fresh-operator reread must explicitly PASS/FAIL at least:

1. source-generated pipeline, not accepted-trade-driven;
2. approved dated industry reconstruction chain actually materialized and audited;
3. `missing_historical_tradable_security_date_industry = 0` or exact residual blocker documented;
4. `industry_rs20` / `stock_vs_ind20` freshly generated from dated intervals + approved raw OHLCV;
5. no current/static industry backfill;
6. no historical-date PE/category industry label used as PIT truth;
7. no future-outcome field used at decision time;
8. Monster50 authority boundaries preserved;
9. Rapid20 authority/threshold/source status exact and not overstated;
10. D56/D58/D62/D63/D64 and D73/D74/D75 kept at correct authority levels;
11. 2026 untouched;
12. no Job 2 work performed;
13. every KPI/freeze claim supported by actual source/PIT status;
14. `CURRENT_STATUS.md`, `HANDOFF.md`, final conclusion, and current authority agree on the evidence-supported final Job 1 state;
15. a fresh operator can understand the final state without broad Run One rescan.

Required success marker:

`SELF_CHECK_PASS__JOB1_FINAL_STATE_EVIDENCE_CONSISTENT`

If a critical item fails, repair and rerun. If it cannot be repaired within current authority, finish fail-closed with the exact blocker.

---

# 10. Final Repository Gate

Only after Job 1 evidence and self-check are complete:

1. update `CENTRAL/CURRENT_STATUS.md` to the evidence-supported final Job 1 state;
2. update `HANDOFF.md` to the same state and exact next user gate;
3. update any source manifest/data catalog/current operational authority only where the newly verified source closure requires current truth to be corrected; preserve historical records rather than rewriting them;
4. run all relevant tests/checks required by current governance;
5. run repository `check and push`;
6. verify the pushed commit contains required Job 1 final reports, self-check, and status reconciliation;
7. set `CENTRAL/CODEX_INPUT.md` to non-executable completed state and `CENTRAL/CODEX_JOB_STATE.md` to the same final checkpoint with exact final inbox blob/hash according to the repaired single-inbox control contract;
8. stop at the Job 1 user gate.

Do **not** dispatch or start Job 2.

---

# 11. Execution Discipline

- Work autonomously through all resolvable steps; do not pause for routine confirmations.
- Do not broadly search Run One for model version selection.
- Do not create extra dispatch/job instruction files.
- Avoid large duplicate intermediate artifacts; commit reproducible code, compact audits, hashes/manifests, and required final evidence according to repo policy.
- If an existing implementation is insufficient, repair implementation within the Job 1 contract rather than weakening the contract.
- A source/validation failure is an acceptable final result; an unsupported freeze is not.

## Final terminal/chat output

Keep the completion message concise and include only:

- final Job 1 state
- Monster50 candidate/status
- Rapid20 role/status
- industry coverage closure metric/result
- self-check marker
- pushed commit identifier
- exact next user gate

No Job 2.