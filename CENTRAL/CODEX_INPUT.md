status: READY
watcher_execution: MANUAL
task_id: JOB_1_FULL_COMPLETION_FROM_APPROVED_INDUSTRY_RECONSTRUCTION_20260909
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input — Job 1 Full Completion

Status: `READY__USER_AUTHORIZED__EXECUTE_TO_JOB1_FINAL_GATE`

## Single Task

`JOB_1_FULL_COMPLETION_FROM_APPROVED_INDUSTRY_RECONSTRUCTION_20260909`

This file is the single active Codex dispatch for Job 1. Do not create or stack additional dispatch/job instruction files. Execute this task through the final Job 1 user gate unless a hard, evidence-proven blocker cannot be resolved autonomously within the authorized boundaries.

## Explicit User Authorization

The user explicitly authorizes:

1. use of the versioned industry reconstruction package under `DATA/Download/Job1_Industry_Reconstruction_20260909/`;
2. fresh generation of all required dated industry intervals and Monster50 industry features from approved source inputs;
3. execution of the complete Job 1 source-generated pipeline and required validation;
4. completion of Monster50 primary-lane closure and Rapid20 challenger closure;
5. repository self-check and `check and push` after Job 1 work is complete.

The user does **not** authorize Job 2 or any use of 2026 strategy outcomes.

---

# 1. Authority and read order

Read exactly in this order, then read only task-referenced implementation/source files:

1. `README.md`
2. `AGENTS.md`
3. `CENTRAL/SPEC.md`
4. `CENTRAL/ROADMAP.md`
5. `RESULTS/JOB_1_FINAL_COMPLETION_EXECUTION_CONTRACT_20260909.md`
6. `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml`
7. `DATA/Download/Run1_Final_Handoff_20260909/JOB1_DATA_DEPENDENCY_MANIFEST.md`
8. `DATA/Download/Job1_Industry_Reconstruction_20260909/JOB1_INDUSTRY_INPUT_README.md`
9. `MODEL/Monster50/MONSTER50_CURRENT_INCUMBENT_SPEC.md`
10. `CENTRAL/CURRENT_STATUS.md` and `HANDOFF.md` only for state reconciliation.

Important state rule:

- `CURRENT_STATUS.md` and `HANDOFF.md` still contain the pre-source-closure Monster50 blocker. Treat that wording as stale historical state to be reconciled during this execution, not as authority to stop before testing the newly authorized source package.
- Run One remains **read only**. Do not broadly rescan Run One. Access only exact source/implementation paths required by the operational spec or dependency manifest.

---

# 2. Hard boundaries

These are non-negotiable:

- Development / validation period: **2017-01-01 through 2025-12-31 only**.
- **2026 strategy outcomes remain sealed.** Do not inspect or use 2026 winners, losers, returns, regimes, or anecdotes for Job 1 selection/tuning/validation.
- No Job 2 work: no portfolio compounding, daily NAV optimization, TW-G/G optimization, Crash/Recovery optimization, Allocation/M optimization, Sizing optimization, or Job 2 transition.
- Run One is read only.
- Do not start from accepted-trade tables as source truth.
- Do not use future PnL, NAV, MFE, MAE, first-hit, future-high, future-return, or outcome labels as contemporaneous decision inputs.
- Do not use current/static industry classification backfill.
- Do not use historical-date PE/category endpoint industry labels as PIT industry truth.
- Do not create year-specific rescue rules.
- Do not silently change Monster50/Rapid20 generation ownership, model generation, or version authority.
- D73/D74/D75 remain regression/freeze evidence only.
- D20 legacy taxonomy/multiplier lineage is not a current Monster50 prerequisite.
- `monthly_revenue_asof` is not permitted as a current Monster50 Entry filter.

---

# 3. Approved industry input package

Use:

`DATA/Download/Job1_Industry_Reconstruction_20260909/`

Required package contents include:

- `JOB1_INDUSTRY_INPUT_README.md`
- `industry_anchor_2025_immutable_compact.csv`
- `industry_code_name_map_2025.csv`
- `industry_change_events_2017_2025_audited_compact.csv`
- `listing_initial_industry_2017_2025_compact.csv`
- `tpex_termination_2017_2025_compact.csv`
- `industry_change_event_coverage_audit_2017_2025.csv`
- `listing_initial_industry_2017_2025_audit.csv`

The user explicitly authorizes this **versioned reconstruction chain** as the industry-side input for Job 1.

Preserve evidence grades. Secondary-corroborated evidence must remain identified as such; do not relabel it official-primary.

Do not use the previously generated historical-date PE/category-query snapshots as classification truth. They are superseded for industry classification because those endpoints can expose later/current classification even when the requested market-data date is historical.

---

# 4. Phase A — Preflight and source reconciliation

Before model execution:

1. Confirm repository identity and branch.
2. Confirm the Job 1 operational model spec and dependency manifest contain no unresolved parameter/version-selection gap requiring a broad Run One search.
3. Confirm the approved industry package is present and readable.
4. Confirm the exact raw 2017-2025 OHLCV / 0050 source path that the current Job 1 implementation is authorized to consume.
5. Confirm corporate-action handling used for feature generation and next-open execution is explicit; missing uncertainty must remain visible rather than silently adjusted.
6. Reconcile the stale pre-source-closure status in `CURRENT_STATUS.md` / `HANDOFF.md` with the newly authorized source package.

Output/update:

`RESULTS/JOB_1_FINAL_COMPLETION_PREFLIGHT_20260909.md`

Required state:

- `PASS_READY_FOR_JOB1_EXECUTION`, or
- `FAIL_PARAMETER_OR_AUTHORITY_GAP` only when a concrete non-resolvable gap exists.

Do **not** stop merely because old status text says source-blocked. Test the approved package first.

---

# 5. Phase B — Materialize dated industry intervals

Build the dated historical industry state from:

`immutable 2025 Wayback anchor + audited dated industry changes + 448 listing/market segments + tradable presence from approved raw market data`

Materialize:

`industry_intervals_2017_2025`

with at minimum:

- `market`
- `code`
- `industry_code`
- normalized `industry_name`
- `valid_from`
- `valid_to`
- provenance / evidence grade sufficient to trace the interval basis.

Required integrity checks:

1. no interval overlap within `market + code`;
2. no unexplained interval gap during actual tradable presence;
3. no unresolved event-chain conflict;
4. listing date is not preceded by a generated active interval for a post-2017 listing segment;
5. termination / market-transfer segments do not remain active past their actual market presence;
6. taxonomy/name aliases follow `JOB1_INDUSTRY_INPUT_README.md` and are not fabricated industry changes;
7. every required raw-OHLCV tradable security-date used by Monster50 has dated industry membership.

Mandatory closure metric:

`missing_historical_tradable_security_date_industry = 0`

If this metric is non-zero, diagnose and repair using authorized source evidence before proceeding. Fail closed only if the residual cannot be resolved without an actually new user/source decision.

Do not stop after this phase if it passes.

---

# 6. Phase C — Fresh Monster50 feature generation

Generate Monster50 decision-time features **freshly** from the approved raw 2017-2025 OHLCV/0050 data and the newly materialized dated industry intervals.

Required feature family includes the exact current operational semantics for:

- `industry_rs20`
- `stock_vs_ind20`
- `vol20`
- `ret60`
- `vol5_20`
- `ret10` where required by the active implementation
- `ret20`

Critical rule:

`industry_rs20` and `stock_vs_ind20` MUST be freshly generated from the materialized PIT industry intervals plus approved raw OHLCV according to the exact current builder semantics. Do **not** consume any legacy/precomputed `industry_rs20`, `stock_vs_ind20`, or accepted-candidate feature table as source truth.

Do not invent or reinterpret the formulas. Use the exact implementation semantics named by the operational spec / verified current builder. If the exact formula implementation is not already explicit, recover only that exact builder logic from the narrow referenced source path; do not reopen model-generation research.

Feature-generation audit must prove:

- no 2026 input rows;
- no future-outcome columns used in decision-time features;
- industry membership joined as-of the signal date;
- 0050 context uses only information available by the relevant decision cutoff;
- required warm-up periods are respected;
- missing-source rows are not silently imputed from future/current values.

Do not stop after feature generation if it passes.

---

# 7. Phase D — Monster50 primary lane: full source-generated Job 1 execution

Monster50 remains the primary/core lane.

Run the complete fresh pipeline:

`Universe -> Select -> Entry -> Profit -> Exit -> Independent Trade Ledger`

Do not start from historical accepted trades.

Use the current operational authority and recovered strong priors exactly as owned by `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml` and the current Monster50 specification, including the correct scopes of D31/D36, D42/D44, D69, D72, and retained comparison alternatives where the execution contract requires them.

Do not promote historical outcome-selected thresholds merely because archival replay is strong. Treat them according to their current authority/maturity and evaluate the fresh source-generated candidate under the existing champion/challenger rules.

Required validation:

## Stage A

- source/PIT sanity
- signal and trade-chain sanity
- execution feasibility
- sample/trade density
- coarse expectancy / profit factor / median / tail checks
- duplicate/date/code sanity

## Stage B

- yearly behavior 2017-2025 where the lane has valid warm-up coverage
- downside/tail behavior
- concentration by code / industry / period
- parameter-neighborhood stability where applicable
- Select × Entry and Profit × Exit interaction sanity
- execution/liquidity feasibility

## Stage C

- walk-forward / rolling validation as applicable
- leave-one-year-out or equivalent temporal robustness
- neighboring-parameter robustness for serious finalists
- regime/stability checks that do not invoke Job 2 market-safety optimization
- adversarial failure review of any proposed freeze candidate

Primary Job 1 objective remains:

maximize net expectancy/trade subject to sufficient density, stability, downside control, concentration sanity, and execution feasibility.

Required output:

`RESULTS/JOB_1_MONSTER50_FINAL_CLOSURE_20260909.md`

Allowed Monster50 lane state:

- `MONSTER50_FREEZE_CANDIDATE`
- `MONSTER50_SOURCE_BLOCKED__USER_DECISION_REQUIRED`
- `MONSTER50_VALIDATION_FAILED__USER_DECISION_REQUIRED`

Do not force a freeze. Conversely, do not preserve a stale source blocker after the new source chain has actually passed the required integrity checks.

---

# 8. Phase E — Rapid20 challenger closure

Rapid20 remains secondary/challenger. It must not replace Monster50 merely because Monster50 encounters a source issue.

Use only current authority:

`D93-8 generated scanner -> D32/D36 strong prior -> D46 family`

with prior-year threshold generation and 60-session corporate-action quarantine exactly as documented in the operational spec.

D56/D58/D62/D63/D64 remain at their documented diagnostic/rejected/historical authority unless current evidence under the existing contract explicitly supports a valid challenger; do not revive them by assumption.

Required checks include:

- threshold generation uses only prior eligible training period;
- source/PIT status is explicit;
- trade density;
- average and median return/trade;
- profit factor;
- downside tail;
- yearly stability;
- concentration;
- execution feasibility;
- Stage A/B/C only to the level the certified source permits.

Required output:

`RESULTS/JOB_1_RAPID20_FINAL_CLOSURE_20260909.md`

Allowed Rapid20 state:

- `RAPID20_FREEZE_CANDIDATE`
- `RAPID20_RESEARCH_CANDIDATE_ONLY`
- `RAPID20_SOURCE_BLOCKED`
- `RAPID20_VALIDATION_FAILED`

---

# 9. Phase F — Integrated Job 1 conclusion

Create/update:

`RESULTS/JOB_1_FINAL_CONCLUSION_PACKAGE_20260909.md`

It must state, without ambiguity:

1. exact recommended Job 1 final state;
2. Monster50 final result, KPI support, source/PIT status, robustness, downside, concentration and execution status;
3. Rapid20 final result and role;
4. exact frozen / non-frozen component ownership;
5. any unresolved source or validation limitation;
6. whether Job 1 is eligible to present a core freeze candidate to the user;
7. exact implication for Job 2 eligibility — but **do not start Job 2**.

Use KPI claims only where evidence/source status supports them.

Allowed integrated final states:

- `JOB_1_CORE_TRADE_MODEL_FREEZE_CANDIDATE__AWAITING_USER_DECISION`
- `JOB_1_PRIMARY_SOURCE_BLOCKED__AWAITING_USER_DECISION`
- `JOB_1_VALIDATION_FAILED__AWAITING_USER_DECISION`

---

# 10. Phase G — Mandatory fresh-operator self-check

After implementation and validation are complete, create/update:

`RESULTS/JOB_1_FINAL_COMPLETION_SELF_CHECK_20260909.md`

A fresh-operator reread must explicitly PASS/FAIL all of the following:

1. source-generated pipeline used rather than accepted-trade source truth;
2. dated industry intervals were materialized from the approved reconstruction chain;
3. `missing_historical_tradable_security_date_industry = 0` or a precisely proven blocker is surfaced;
4. `industry_rs20` / `stock_vs_ind20` were freshly generated from dated intervals + approved raw OHLCV, not consumed as legacy source truth;
5. no static/current industry backfill;
6. no historical-date PE/category industry label used as PIT truth;
7. no future-outcome field used as decision-time feature;
8. exact Monster50/Rapid20 authority boundaries preserved;
9. 2026 untouched;
10. no Job 2 work performed;
11. every KPI/freeze claim is supported by actual source/PIT status;
12. `CURRENT_STATUS.md`, `HANDOFF.md`, final conclusion, and `CODEX_JOB_STATE.md` all agree on the final Job 1 state;
13. a fresh operator can understand the final Job 1 result without broadly rescanning Run One.

Required success marker:

`SELF_CHECK_PASS__JOB1_FINAL_STATE_EVIDENCE_CONSISTENT`

If any critical item fails, fix it and rerun the self-check. If it cannot be fixed within authorized evidence, finish fail-closed with the exact blocker.

---

# 11. Repository completion gate

Only after the self-check passes:

1. update `CENTRAL/CURRENT_STATUS.md` to the evidence-supported final Job 1 state;
2. update `HANDOFF.md` with the new Job 1 checkpoint and exact next user gate;
3. update `CENTRAL/CODEX_JOB_STATE.md` to the same evidence-supported final state;
4. run all relevant tests/checks required by current `HANDOFF.md` / workspace policy;
5. execute repository `check and push`;
6. verify the pushed commit contains the final Job 1 conclusion/self-check/status reconciliation;
7. stop.

Do not start Job 2.

---

# 12. Output discipline

Avoid unnecessary research artifacts and duplicate reports. Keep intermediate large generated tables local/derived when appropriate; commit reproducible code, compact audits, hashes/manifests, and required Job 1 result artifacts according to repo policy.

Do not create another dispatch file.

On successful completion, terminal/chat output should be concise and contain only:

- final Job 1 state;
- selected Monster50 candidate/status;
- Rapid20 role/status;
- self-check marker;
- pushed commit identifier.

If completion is blocked, report only the exact blocker, what was verified, what remains unresolved, and the precise user decision/source required.
