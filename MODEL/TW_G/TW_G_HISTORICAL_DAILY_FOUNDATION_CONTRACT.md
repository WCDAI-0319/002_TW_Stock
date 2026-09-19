# TW-G Historical Daily Foundation Contract

Status: `TW_G_FROZEN_FOR_JOB1_RESEARCH`
Task ID: `JOB1-TWG-HISTORICAL-DAILY-FOUNDATION-20260910-19`
Recommended Codex model: `GPT-5.6 Sol / High`

Authority: this file owns the exact Job 1 historical TW-G state-engine and source-materialization contract. `MODEL/ARCHITECTURE.md` owns the cross-module role and use boundary. The consumed dispatch and acceptance evidence is archived under `HISTORY/ingress/JOB1-TWG-HISTORICAL-DAILY-FOUNDATION-20260910-19/`.

## 0. Objective

Materialize a reproducible PIT-safe 2017-2025 TW-G daily market-safety ledger from the already-approved TW-G architecture. This is source/data engineering and deterministic implementation, not alpha tuning and not a redesign of G.

The task must end at a GPT review gate. Do not proceed into Monster50 D23 or G-conditioned alpha research.

## 1. Canonical Decisions

### 1.1 CA-censored research decision

Canonicalize the user-approved decision:

`CA_CENSORED_RESEARCH_ALLOWED__FORMAL_FREEZE_BLOCKED`

Current evidence:
- 3,098 executable Monster50 trades;
- 3,028 `CA_NO_EVENT_PATH` trades eligible for research;
- 70 strict entitlement-crossing trades fail-closed;
- 9,047 eligible CA-clean labels;
- 250 strict entitlement-crossing labels fail-closed;
- 111 historical events still lack official entitlement terms required for unique economic reconstruction.

Rules to preserve:
- fail-closed CA rows may not feed outcome labels, tuning objectives, candidate-quality metrics, or formal performance;
- CA/censor status may not become a live Select/Entry feature;
- serious future comparisons must report censor counts/rates and concentration checks;
- the 111-event gap remains a formal full-sample/final-freeze blocker unless explicitly superseded later.

This CA decision does not block TW-G materialization and is not itself a TW-G input.

### 1.2 TW-G authority merge

Current Run Two authority remains primary where conflicts exist:
- Pool budgets P1-P7: `25/15/20/12/12/8/8`.
- `PoolRisk = 0.70 * WeightedMean + 0.30 * Top2Tail` over valid sensors, using original sensor weights; one-valid-sensor fallback allowed.
- Pool states: Healthy `<70`; Weak `70-<90`; NG `>=90`.
- CoverageFactor: coverage `>=60% -> 1.0`; `40-59% -> 0.5`; `<40% -> 0`.
- Confidence: High `>=80%`; Medium `60-79%`; Low `40-59%`; informational `<40%`.
- StateScore: Healthy `0`; Weak `0.5`; NG `1.0`.
- StressBreadth: P1-P6 `StateScore * CoverageFactor`; P7 contributes `0.5 * StateScore * CoverageFactor`.
- G caps: Green `1.00`; Yellow `0.80`; Orange `0.50`; Red `0.00`; Recovery Wave 2 `0.65`.
- Percentile windows: daily `1260/min252`; weekly `260/min52`; monthly `60/min24`; quarterly `20/min16`; expanding PIT warm-up before full rolling window.
- Missing = `NA`, never zero; no median imputation; no favorable-state fill; percentile ties use mid-rank; no winsorization of genuine tails.

Explicitly prohibited legacy resurrection:
- old `0.60 * median + 0.40 * max` aggregation;
- old Recovery Wave 2 `0.60-0.70` execution range.

Recovered 2026-09-05 market-safety framework supplies the exact state-transition engine only where compatible with the above current authority.

## 2. Exact G state engine

### Yellow
Yellow only when Orange is not active and any of:
- `StressBreadth >= 0.5`;
- any core pool P1/P2/P3 = Weak;
- any core-pool velocity >=75th percentile;
- P7 = NG and at least one other pool is non-Healthy.

### Orange
Path A — Level/Breadth:
- `StressBreadth >= 1.5`;
- at least 2 non-P7 pools are Weak or NG;
- at least one of P1/P2/P3 participates.

Path B — Velocity:
- at least 2 pools deterioration velocity >=90th percentile;
- at least one of P1/P2/P3 participates.

Path C — Single Extreme:
- any core-pool sensor >=99.5th deterioration percentile; OR
- any core pool has at least 2 internal sensors >=95th deterioration percentile.

### Pressure
While Orange active gate remains valid:

`Pressure_t = 0.93 * Pressure_(t-1) + 3 * max(0, StressBreadth - 1)`

Otherwise:

`Pressure_t = 0.93 * Pressure_(t-1)`

### Pressure Red
Require all:
- Orange active;
- `Pressure >= 20`;
- at least 2 non-P7 active Weak/NG pools;
- P1/P2/P3 participation.

### Cross-Pool Fast Red
Route A:
- >=3 independent pools velocity >=95th percentile;
- >=2 pools Acceleration ON;
- P1/P2/P3 participation.

Route B:
- >=2 independent pools velocity >=99th percentile;
- P1/P2/P3 participation.

### Single-Pool Collapse Red
Eligible pools: P1/P2/P3/P4.

Normal path:
- >=3 independent internal sensors >=95th deterioration percentile;
- pool aggregate velocity >=99th percentile;
- >=1 internal sensor Acceleration ON;
- next effective observation does not materially mean-revert.

Catastrophic exception:
- >=3 independent same-pool sensors approximately >=99.5th deterioration percentile;
- clear market-function/liquidity/execution dysfunction;
- persistence may be skipped.

Persistence rule: rapid mean reversion blocks normal Red escalation unless the next valid observation remains extreme or cross-pool transmission begins.

### P1 x P3 coupling
Preserve current contract: P3 first enters Weak/NG and within 1-5 Taiwan trading days P1 risk rises >=20 points, or state deteriorates Healthy->Weak/NG or Weak->NG, or P1 velocity >=90th percentile. Strong coupling requires P3=NG, P1=NG, P1 velocity >=95th percentile. Coupling is confirmation/gating evidence, not an eighth additive score.

### Recovery Wave 2
Use the existing current Run Two Recovery contract in `MODEL/ARCHITECTURE.md` / inherited TW-G v0.1 rules. Do not invent or optimize new recovery thresholds in this task. Output cap remains exactly `0.65`.

## 3. Source strategy: MVP first, 53/53 not required

Materialize the smallest defensible public/official source set first. Optional or commercial sensors may remain `NA`. Formal date-level coverage comes only from successfully joined observations, not source existence.

### P1 — budget 25; MVP target weight 21.0 = 84%
LOCK:
- P1.1 200DMA structure 3.0
- P1.2 50DMA structure 3.0
- P1.3 20DMA recovery impulse 1.5
- P1.4 Drawdown level 2.0
- P1.5 Drawdown velocity 2.5
- P1.7 Breadth50 2.0
- P1.8 Breadth200 1.5
- P1.9 Advance/Decline trend 1.5
- P1.10 New High/New Low 1.5
- P1.11 Equal-weight vs cap-weight 1.0
- P1.15 Limit-down/near-limit-down breadth 1.0
- P1.16 Gap/liquidity disorder 0.5

Primary source: official TWSE/TPEx daily market data plus survivorship-safe listed universe; existing Run Two dated listing/industry intervals may support historical membership only where their audits permit.

MVP NA/defer: P1.6, P1.12, P1.13, P1.14.

### P2 — budget 15; MVP hard target 12.0 = 80%; optional 13.0 = 86.7%
LOCK:
- P2.1 HY OAS 3.0 — prefer preserved PIT-certified Run One FRED source/panel where valid.
- P2.2 Baa/Treasury spread 1.5 — FRED BAA10Y route.
- P2.5 TW margin deleveraging 3.0 — official TWSE history.
- P2.6 Taiwan interbank liquidity 2.5 — freeze exact official interbank/call-loan series before calculation.
- P2.7 Default/delinquency 2.0 — official Taiwan banking NPL/delinquency release-time PIT.

Optional: P2.4 SLOOS 1.0 if release vintages/timestamps validate.
NA: P2.3 global funding splice until homogeneous PIT splice is certified.

### P3 — budget 20; MVP target 16.5 = 82.5%
LOCK:
- P3.1 Taiwan realized volatility 2.5
- P3.2 VIX level/shock 2.0
- P3.4 SOX shock 3.0
- P3.5 Nasdaq shock 1.5
- P3.6 USD/TWD velocity+vol 2.5
- P3.7 USD/JPY carry unwind 1.5
- P3.8 Foreign spot flow 2.0
- P3.10 Cross-asset disorder 1.5; requires >=2 abnormal valid component assets.

Source classes: official/certified TAIEX; CBOE/FRED VIX; official/certified SOX/Nasdaq history; CBC/certified USD/TWD; Fed H10 or equivalent dated USD/JPY; TWSE foreign flow and turnover.

Defer/NA: P3.3 VIX term structure until exact route frozen; P3.9 foreign TX futures positioning may require TAIFEX historical-data acquisition and must not block MVP.

### P4 — budget 12; prospective target 11.1 = 92.5%
LOCK if release/vintage proof passes:
- P4.1 US inflation reacceleration 2.0 — first-release/vintage Core CPI + Core PCE.
- P4.2 US 2Y yield/velocity 2.0
- P4.3 US 10Y real yield 1.5 — `0.70*LevelPct(DFII10)+0.30*V20Pct(DFII10)`; this is a new Run Two closure, not recovered legacy authority.
- P4.4a Realized Fed tightening 0.6
- P4.5 Yield curve 1.0
- P4.6 Taiwan policy rate 1.0
- P4.7 Taiwan inflation 1.0
- P4.8 Broad financial conditions 2.0 — vintage-capable broad FCI such as NFCI; do not rebuild using already-used P2/P3/P4 sensors.

NA: P4.4b Forward policy trajectory 0.9 until historical SEP/dot extraction is proven.

### Authorized P5/P7 pool-composition exception — Job2 only

`CENTRAL/ACTIVE_JOB_CONTRACT.json` records a narrow user-authorized exception
for Block A: P5 and P7 retain their fixed pool-level economic objectives and
budgets of 12 and 8, but their sensor composition, formulas, source
implementation, and intra-pool weights may be redesigned. This is not a
change to PoolRisk normalization, CoverageFactor, StressBreadth, G taxonomy,
thresholds, caps, or Recovery Wave 2, and it does not reopen P1-P4/P6.

- P5 objective: broad Taiwan listed/OTC corporate fundamental, earnings,
  cash-return, and demand deterioration; it is not a single-company or
  strategy-outcome measure.
- P7 objective: Taiwan market valuation, leverage, concentration/crowding,
  and speculative-participation fragility.
- Every redesigned contribution requires source/PIT acceptance, a deterministic
  replay, and an explicit old/new construct, timing, unit, valid-interval, and
  lineage map. Original sensors remain historical/recovery evidence and must
  never be overwritten as exact recoveries.
- The formal Candidate-B complete-year P5/P7 breadth requirement remains in
  force. A redesign creates neither a formal ledger nor a release by itself.

### Historical P5 composition — budget 12; preserved recovery baseline
LOCK hard floor:
- P5.1 TW monthly revenue breadth 2.5 — current conservative M+1/10 after-close -> next tradable open contract.
- P5.5 Export orders 1.5 — official release timing.

Conditional only if first-release filing PIT reconstruction validates:
- P5.3 Margin breadth 1.5
- P5.7 Capex growth 1.0
- P5.8 FCF/Capex ROI mismatch 1.0

NA for MVP: P5.2, P5.4, P5.6, P5.9. Do not replace them with hindsight narrative proxies to raise coverage.

### P6 — budget 8; MVP target 6.0 = 75%
LOCK:
- P6.1 Industrial production 1.5
- P6.2 Export momentum 1.5
- P6.3 Retail sales 1.0
- P6.4 Unemployment 1.0
- P6.5 Payroll/wage 1.0

Use official release calendars and release-to-release velocity.
Optional/NA: P6.6, P6.7, P6.8 until exact source/definition validates.

### Historical P7 composition — budget 8; preserved recovery baseline
LOCK if exact denominator/timing proof passes:
- P7.1 Market valuation 1.5 — official TWSE historical P/E/P/B route.
- P7.2 Equity risk premium 1.0 — only after exact Taiwan 10Y government-yield series/frequency alignment frozen.
- P7.5 Margin leverage level 1.0 — margin balance / same-convention total market cap.
- P7.7 IPO/speculative activity 0.5 — dated listing chain + first-20D turnover only where listing/date/price validity complete.
- P7.9 Foreign crowding 0.5 — official historical foreign shareholding route.

Conditional reopened reconstruction:
- P7.3 TSMC/Top10 concentration 1.0
- P7.4 Sector concentration 0.5

Candidate method: historical issued shares * same-date price -> PIT market cap; dated industry intervals -> sector HHI. Must pass listing/delisting/issued-share/source-timing audits before counting. The old Run One `IRREDUCIBLE_FAIL_CLOSED` status is reopened, not automatically overturned.

Optional: P7.8 if PIT financials validate.
NA: P7.6, P7.10 until exact source/formula contracts exist.

## 4. Frozen available-at / PIT rules

- Taiwan exchange EOD trade-date T rows: conservative eligibility no earlier than next Taiwan tradable open unless earlier publication/decision cutoff is proven.
- US daily market close and market-derived FRED rows: only latest observation definitely available before Taiwan decision cutoff; conservative default next Taiwan tradable open.
- Fed H10 FX observations: next Taiwan session under conservative contract.
- Slow macro releases: actual release timestamp; if only release date is defensible, first use is next Taiwan tradable session after release date.
- ALFRED/vintage-capable series: use value/vintage that existed at decision time, never today's revised history.
- Monthly revenue: after market close M+1/10, earliest next tradable open unless an explicitly validated earlier-release route later supersedes it.
- Quarterly/annual financials: actual filing/publication time; conservative statutory lag only where current Data Catalog permits and report-specific lag is defensible; otherwise fail closed.
- Slow no-update: level carry only if the sensor contract allows it; release-to-release velocity remains `NA` until a new release.
- Missing/unverified = `NA`, never 0, never favorable-state imputation, never current-data historical backfill.

## 5. Source acceptance gate

For JOB42 source/PIT recovery, `MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md` is the controlling tier and source-independence policy. It supersedes an official-only interpretation of this gate without changing any original sensor contract or G behavior, except for the separately recorded narrow Job2 P5/P7 pool-composition exception. The requirements below remain mandatory for every Tier A/B/C promotion.

A sensor may contribute to formal daily coverage only when its source proves applicable items:
1. 2017-2025 coverage or explicit valid sub-intervals;
2. provider/series/path identifier plus raw/extract hash;
3. schema and units; version/splice notes if changed;
4. observation/event/publication/available-at mapping sufficient to block look-ahead;
5. revision/vintage treatment appropriate to frequency;
6. anchor checks in early history and multiple stress periods where available;
7. no 2026 strategy outcomes or future-derived alpha fields in construction;
8. actual date-level valid-weight coverage after joins.

Failure => sensor is `NA` on affected dates. No silent substitute.

## 6. Required implementation outputs

Create a coherent `DATA/derived/tw_g_job1/historical_daily_foundation_20260910/` (or the repo's closest existing standardized TW-G derived path if one exists; document the chosen path) containing at minimum:
- daily G ledger for 2017-2025;
- sensor/source certification matrix with actual status and valid intervals;
- per-date/per-pool valid-weight coverage;
- pool/state/velocity/acceleration intermediate panel sufficient for deterministic replay;
- source manifest with hashes/available-at/vintage notes;
- explicit failure/NA ledger for unresolved sensors and intervals.

Daily G ledger required fields at minimum:
- decision date;
- G state and current cap;
- P1-P7 risk, state, valid-weight coverage, CoverageFactor/confidence;
- StressBreadth;
- Pressure;
- pool velocity/acceleration summaries;
- Orange route A/B/C flags;
- Pressure Red / Cross-Pool Fast Red A/B / Single-Pool Collapse / catastrophic/persistence flags;
- P1-P3 coupling/strong-coupling flags;
- Recovery Wave 1 / Wave 2 state where applicable;
- global PIT/source readiness indicator.

No alpha outcome, realized PnL, MFE, MAE, first-hit/future label, branch result, accepted-trade ledger, or calendar-year identity may feed the state engine.

## 7. Verification

Use TDD for implementation changes. Required checks:
- unit tests for current 0.70/0.30 aggregation, coverage renormalization/factors, percentile warm-up, Yellow/Orange/Pressure/Red routes, persistence, coupling, and Recovery;
- explicit tests proving missing source is NA rather than 0/favorable state;
- tests proving T-close/US-close/release timing cannot leak into an earlier Taiwan decision;
- tests proving prohibited alpha/future-derived fields cannot enter G inputs;
- deterministic rerun/hash check for derived ledger;
- source coverage audit by pool and by year/date interval;
- focused TW-G tests plus full repository test suite;
- `git diff --check`;
- final Rule Audit after all code/data/doc/state reconciliation if the task changes canonical model/governance/data authority.

Do not tune thresholds to improve market returns. Historical crises may be used as validation/anchor checks only, never as alpha/PnL optimization targets.

## 8. Promotion Gate / Stop Condition

A successful materialization does NOT automatically make TW-G a live production model. The final zero-conceptual-NA closure freezes this Job 1 research contract as:

`TW_G_FROZEN_FOR_JOB1_RESEARCH`

The review packet must state actual date-level coverage by pool, unresolved sources/intervals, exact tests run, and whether every G state row is reproducible from PIT-safe inputs.

No Monster50 D23, G-conditioned tuning, Rapid20 work, Job 2, or 2026 outcome use is authorized by this contract alone.

## 9. Current Materialization Result

Status: `TW_G_FROZEN_FOR_JOB1_RESEARCH__JOB2_G_GATE_BLOCKED`.

This contract owns frozen state-engine semantics, not the current source/PIT count. Current materialized-evidence authority is `MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv` plus the JOB83R reconciliation at `DATA/derived/job2_entry/job83r_twg_gate_20260916/`.

The current deterministic 2,194-row research ledger is `DATA/derived/tw_g_job1/historical_daily_foundation_twg3_20260913/daily_g_ledger_2017_2025.csv`. Under the reconciled `DATA/PROJECT_DATA_TRUST_POLICY.md`, 36 of its 69 conceptual sensors are `FORWARD_PIT_CERTIFIABLE` / `HISTORICAL_VERIFIED_RECONSTRUCTION`; 1 remains `PARTIAL` and 32 remain `PENDING`. The individual-input reconciliation preserves each valid interval and does not itself provide a formal G row/pool/global release predicate. P5R.1/P7R.1 have source eligibility but are not yet materialized in this frozen research ledger; missing values remain `NA`, never favourable fills or zeroes.

Therefore the present Job2 entry gate is `JOB2_G_GATE_BLOCKED`. Historical Job37/Job34 checkpoints remain provenance only and cannot supersede this reconciliation. No allocation, sizing, portfolio/NAV, or G-conditioned alpha work is authorized by this contract.

## Lifecycle Record

This file is the canonical frozen-engine and source-materialization detail
authority for TW-G. `MODEL/LATEST_MODEL.md` composes the current G / Market
Safety Module Version; this contract is a frozen-engine pin/detail source and
does not own current Version selection or establish a formal Job2 model version.
The current frozen-engine state remains
`TW_G_FROZEN_FOR_JOB1_RESEARCH__JOB2_G_GATE_BLOCKED`.

Individual sensor-source proposals are not competing TW-G model versions. They are exactly `CERTIFIED`, `PROVISIONAL_RESEARCH_ONLY`, or `REJECTED` under `TW_G3_SOURCE_ACCEPTANCE_POLICY.md`, with integrity/disposition evidence in `TW_G3_SENSOR_INTEGRITY_MANIFEST.csv`. A source proposal becomes usable only through that policy's source/PIT gates and deterministic replay; it cannot become an implicit model candidate or change this frozen engine. The sole exception is an explicit Job2 P5/P7 redesign record under the active Job Contract, which preserves the old semantic history while it validates a new pool-internal composition. Therefore TW-G has no active managed model candidate.

## Reference Data Index

- id: `TW-G-HISTORICAL-DAILY-FOUNDATION-TWG3-20260913` path: `DATA/derived/tw_g_job1/historical_daily_foundation_twg3_20260913/daily_g_ledger_2017_2025.csv` role: deterministic research ledger minimum_trust: `RESEARCH_INTEGRITY_ONLY__JOB2_G_GATE_BLOCKED` catalog_source: `DATA/DATA_CATALOG.md` / `DATA/SOURCE_MANIFEST.md`.
- id: `TW-G3-JOB83R-CURRENT-RECONCILIATION-20260916` path: `DATA/derived/job2_entry/job83r_twg_gate_20260916/twg_gate_reconciliation.json` role: current gate reconciliation minimum_trust: `RESEARCH_INTEGRITY_ONLY__JOB2_G_GATE_BLOCKED` catalog_source: `DATA/DATA_CATALOG.md` / `DATA/SOURCE_MANIFEST.md`.

This index records current research inputs only; it does not lift `JOB2_G_GATE_BLOCKED`.
