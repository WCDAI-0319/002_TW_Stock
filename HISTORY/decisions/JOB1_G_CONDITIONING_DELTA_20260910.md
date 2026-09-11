# Job 1 G-Conditioning Delta

Status: USER_APPROVED_DIRECTION
Date: 2026-09-10

## Decision

Calendar-year partitions are no longer the primary regime mechanism for Job 1 research.

The existing frozen TW-G / TW-MSS-G market-safety engine must be used as an **exogenous daily conditioning state** for Job 1 branch research.

Calendar years remain only a robustness / attribution / audit dimension. They may not select parameters.

Conceptually:

`decision-time data -> frozen TW-G -> daily G state/value -> branch-specific Select/Entry/Profit/Exit parameter profile`

Monster50, Rapid20 and future alpha branches remain independent. They may respond differently to the same G state, but none may redefine G.

## Job 1 / Job 2 boundary

This decision does NOT import portfolio allocation/sizing into Job 1.

Job 1 may consume the following read-only conditioning outputs on each signal date:
- G state;
- G value / exposure-cap label;
- P1-P7 pool state/risk/coverage;
- StressBreadth;
- Pressure;
- velocity / acceleration state;
- Orange / Red route flags;
- Recovery state;
- PIT / coverage confidence.

Job 1 may tune branch-local Select / Entry / Profit / Exit parameters conditional on G.

Job 2 still owns:
- capital allocation;
- sizing;
- portfolio exposure implementation;
- add/reduce logic;
- cross-branch capital allocation;
- NAV/compounding.

## Latest-G authority fingerprint

The implementation must recover and use the latest user-approved TW-G generation, not an older framework snapshot.

Expected latest-generation fingerprints from the prior approved design:

- pool budgets: `P1/P2/P3/P4/P5/P6/P7 = 25/15/20/12/12/8/8`;
- pool aggregation: `PoolRisk = 0.70 * WeightedMean + 0.30 * Top2Tail`;
- Top2Tail is risk-ranked and weight-aware; one-valid-sensor fallback must be explicit;
- Pool state thresholds remain `Healthy <70`, `Weak 70-<90`, `NG >=90` unless a later explicit authority says otherwise;
- CoverageFactor: `1.0` at coverage >=60%, `0.5` at 40-59%, `0` below 40%;
- Coverage confidence retains High >=80%, Medium 60-79%, Low 40-59%, informational <40%;
- coverage below 60% cannot alone support Red / single-pool collapse;
- StateScore: Healthy=0, Weak=0.5, NG=1;
- StressBreadth uses CoverageFactor and half-weights P7:
  `sum(P1-P6 StateScore*CoverageFactor) + 0.5*P7 StateScore*CoverageFactor`;
- G caps / conditioning values: Green `1.00`, Yellow `0.80`, Orange `0.50`, Red `0.00`, Recovery Wave 2 `0.65`;
- percentile regime uses PIT history only, with latest remembered windows: daily 1260/min252, weekly 260/min52, monthly 60/min24, quarterly 20/min16; expanding PIT warm-up before full rolling window;
- Level / V5 / V20 / slow-release distributions are separate;
- missing = NA, no winsorization, percentile ties use mid-rank;
- 99%+ extreme readings require long-history confirmation; catastrophic state cannot be percentile-only;
- P1/P5/P6/P7 primarily Taiwan-internal, P4 US-rate/policy-led, P3 US/global-to-TW transmission, P2 TW liquidity plus US/global credit/funding;
- G is market safety / outer permission only and does not rank alpha candidates.

### Explicit superseded rule

`PoolRisk = 0.60 * median + 0.40 * max`

is an older framework generation and MUST NOT be used if the later `0.70 WeightedMean + 0.30 Top2Tail` contract is recovered.

## Authority recovery requirement

Known prior authority names include:
- `DATA/TW_G_V01_MARKET_SAFETY_SPEC.md`
- `DATA/TW_G_V02_P2_P7_CONTRACT.md`
- `TW_G_REGION_SCOPE_CONTRACT.md`
- `MARKET_SAFETY_CRASH_RECOVERY_FRAMEWORK.md`

The first two later-generation files are not currently present in Run Two GitHub and must be recovered only from the read-only Run One/local evidence if needed.

Do not broadly reopen model selection. Search only for exact TW-G authority / parameter recovery and lineage needed to establish the latest contract.

If the recovered authority conflicts with the fingerprint above, preserve the conflict and fail closed for GPT review rather than silently choosing.

## Historical daily G ledger requirement

Before using G to condition Job 1, build a PIT-safe 2017-2025 daily ledger from the recovered frozen contract.

Minimum daily fields:
- `date`
- `g_state`
- `g_value`
- `P1_risk/state/coverage`
- `P2_risk/state/coverage`
- `P3_risk/state/coverage`
- `P4_risk/state/coverage`
- `P5_risk/state/coverage`
- `P6_risk/state/coverage`
- `P7_risk/state/coverage`
- `stress_breadth`
- `pressure`
- pool velocity / acceleration summaries
- Orange route flags
- Red route flags
- Recovery Wave 2 flag
- global coverage/confidence
- PIT/source status

No alpha outcome, trade PnL, MFE/MAE, future winner label, Monster50 result, Rapid20 result or calendar-year identity may enter G construction.

If PIT-safe source coverage is insufficient for a date, record the gap explicitly. Do not synthesize a favorable state or treat missing as zero.

## Job 1 conditioning semantics

After the daily ledger passes GPT review:

- Monster50 and Rapid20 signals receive G based on signal decision time;
- architecture search may be stratified by G state/value rather than by year;
- branch parameter profiles may differ by G state;
- risk posture should tighten monotonically from GREEN -> YELLOW -> ORANGE -> RED unless an explicit evidence-supported exception is reviewed;
- RED can remain a shadow-signal research cohort, but Job 1 must not optimize RED into an aggressive live-entry state;
- RECOVERY_WAVE_2 remains distinct from ordinary GREEN/YELLOW conditioning.

Years are then used only to verify that performance is not concentrated in one historical episode and that the same G-conditioned rules generalize across years.

## Protected boundaries

- 2026 remains sealed until Job 5.
- Run One remains strictly read only.
- G itself is frozen during alpha optimization; alpha results may not be used to retune G in this Job.
- No portfolio allocation/sizing/add-reduce work in this prerequisite.
