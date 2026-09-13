# G5 Clean Rebuild — Approved Design Spec

Date: 2026-09-13
Status: DESIGN_APPROVED_PENDING_USER_SPEC_REVIEW
Scope: TW-G market-safety engine only
Authority branch: `gpt-dispatch`

## 1. Purpose

Rebuild G as a PIT-safe market-safety engine whose primary output is a single absolute `SafetyScore` from 0 to 100. The engine must estimate current market safety from information available at decision time, warn before major downside when evidence supports it, avoid excessive false warnings, and recover quickly enough that confirmed recovery does not leave the strategy sidelined beyond the second recovery wave.

The rebuild is clean: current TW-G3 remains frozen as benchmark and fallback. G5 may reuse old signals only if they re-qualify under the new data, semantic, PIT, redundancy, and predictive gates. No existing TW-G3 sensor, P1-P7 pool, weight, threshold, or formula has incumbent status.

This work covers the full G line: TW-G3 baseline, JOB52 G4 research, JOB54/JOB55 information candidates, P1/P2/P3/G2 access issues, the G5 rebuild/tournament, final SafetyScore state mapping, and the handoff boundary to later Job2 strategy controls.

## 2. Non-goals and hard boundaries

- 2026 remains sealed throughout G5 research and final model selection.
- G5 is not selected by downstream strategy PnL, NAV, allocation, sizing, or Profit_Sum.
- Job2 is not part of JOB56-JOB58.
- No paid commercial data is permitted in the canonical G5 research path.
- No candidate may use ex-post information unavailable at the historical decision timestamp.
- No G5 candidate may silently redefine the target, evaluation windows, or promotion rule after results are observed.
- G5 may legitimately finish with no promotion; completion does not require a new winner.

## 3. Approved design decisions

The user approved the following architecture decisions:

1. Objective: **Balanced** — Safety calibration, pre-peak warning, and false-warning control are co-primary objectives.
2. Error preference: **symmetric** — missed major risk and excessive false warning are both penalized; neither can be optimized away by the other.
3. Model style: **Hybrid** — economic-family structure remains interpretable, while bounded nonlinear transforms, interactions, latent components, velocity, acceleration, persistence, and regime effects are allowed.
4. Pool structure: **rebuild economic families** — P1-P7 may be merged, split, or replaced; family count is not fixed in advance.
5. Data policy: **free-only** for canonical research. Allowed routes include public free data, free official data requiring application/contact, and legally obtained user-supplied free data. Paid commercial data is excluded.
6. Core output: **single SafetyScore**. Crash warning, light state, trend, and recovery state are deterministic derivatives of the SafetyScore path, not independent hidden models.
7. State mapping: **fixed thresholds plus persistence/hysteresis**. A single-day drop or rebound cannot by itself complete a state transition.
8. Scale: **absolute**, not percentile-relative. Comparable scores across years should imply comparable future downside distributions.
9. Anchor: **future downside risk**.
10. Horizons: **20D / 60D / 120D weighted multi-horizon**.
11. Target: **hybrid** — continuous future max drawdown severity plus 10% / 15% / 20% drawdown probabilities.
12. Promotion: **balanced composite plus hard floors**. A strong total score cannot compensate for failure in a core dimension.
13. No-upgrade is valid: if no challenger clears the gates, TW-G3 remains canonical.
14. Rebuild style: **G5 clean rebuild + TW-G3 frozen benchmark**.
15. Recovery: confirmed recovery must reopen meaningful participation by **Recovery Wave 2 at the latest**.
16. Strategy boundary: initially G is validated independently of PnL, but the architecture must not permanently restrict G to Pool Cap only. After G freezes, Job2 may map G states to parameter profiles of the same strategy engine.

## 4. Data and PIT contract

Every retained input must have, at minimum:

- stable candidate / series identity;
- economic meaning and economic-family assignment;
- source identity and evidence tier;
- legal/free access route;
- complete or explicitly bounded 2017-2025 coverage;
- dated release/vintage chain where the series can revise;
- causal `available_at` rule mapped to the next valid Taiwan decision session;
- deterministic replay path and content hash;
- missing-data policy fixed before model evaluation;
- semantic crosswalk to existing TW-G3/JOB54/JOB55 concepts;
- redundancy status and evidence;
- explicit proof that 2026 observations are excluded.

A series that cannot satisfy source identity, PIT/vintage, causal availability, replay, or semantic integrity fails closed for canonical G5 use.

The canonical path is free-only. A user-supplied series is acceptable only if its provenance, rights, historical coverage, PIT/vintage semantics, and deterministic replay can be audited to the same standard as a public source.

## 5. Information-universe and economic-family design

G5 begins from economic phenomena, not from the old 69-slot schema.

Candidate families may include, without forcing any particular final count:

- liquidity / credit;
- positioning / leverage;
- market internals;
- global transmission;
- macro leading conditions;
- volatility / tail-risk pricing;
- earnings / growth expectations;
- other distinct PIT-safe market-safety information discovered under the bounded research contract.

TW-G3 signals and JOB54/JOB55 concepts are eligible to compete but have no automatic inclusion. Semantic duplicates and relabels must be removed before formal model competition. Multiple correlated raw variables representing the same economic phenomenon must not receive multiple independent votes merely because they come from different source fields.

The candidate-discovery budget must be frozen before predictive outcome inspection and recorded in JOB56 Stage 0. Failed candidates cannot be replaced after their failure is known. Source-family work must be batched and shared across all consumers.

## 6. Feature and family screening

Before a feature or family can enter the architecture tournament, it must pass low-cost chronological screening on 2017-2025 only.

Screening must evaluate:

- association with 20D / 60D / 120D future downside;
- tail-risk discrimination for 10% / 15% / 20% drawdown events;
- directional stability across time;
- event concentration and single-year dependence;
- incremental information relative to already retained members of the same economic family;
- sensitivity to release delay, missingness, and plausible transform choices.

A feature that only works because of one crash episode, one calendar year, a full-period normalization, or semantic duplication is rejected before the expensive model tournament.

## 7. Safety target and score construction

For each horizon `h ∈ {20D, 60D, 120D}`, G5 estimates a horizon risk score:

`R_h = w_s * Severity_h + w_10 * P(DD_h >= 10%) + w_15 * P(DD_h >= 15%) + w_20 * P(DD_h >= 20%)`

Baseline component weights:

- continuous max-drawdown severity: 50%;
- >=10% drawdown probability: 20%;
- >=15% drawdown probability: 20%;
- >=20% drawdown probability: 10%.

Probability outputs must be internally coherent: `P20 <= P15 <= P10` after calibration.

Baseline horizon aggregation:

`R_total = 0.50 * R_20 + 0.30 * R_60 + 0.20 * R_120`

Permitted bounded sensitivity families include only small, pre-registered alternatives such as `40/35/25` and `60/25/15`, with the constraint `20D >= 60D >= 120D`. No unconstrained weight search is allowed.

The conceptual score is:

`SafetyScore = 100 * (1 - calibrated R_total)`

The actual calibration must be fitted chronologically using training data only. The score is an absolute future-downside scale, not a within-year percentile or model-confidence score.

## 8. Chronological anti-leakage contract

For every OOS evaluation period:

1. model fitting uses only information available before that period;
2. feature transforms, normalization, missing handling, thresholds, and calibration are fitted on training history only;
3. all release/vintage timing is enforced using historical `available_at` rules;
4. the OOS SafetyScore path is frozen before realized future drawdown is scored;
5. no full-period recalibration may be backfilled into earlier years.

The primary evaluation design is expanding / walk-forward chronology, never random split.

## 9. Candidate architecture tournament

Only a bounded number of architectures may enter the formal tournament. The hard cap is 12 total architecture candidates across three model families:

1. interpretable additive / monotonic;
2. hybrid nonlinear;
3. latent-state hybrid.

All candidates must preserve the economic-family interface. A latent or nonlinear component may enrich the family representation but may not bypass the family layer and consume an unrestricted raw-feature soup as the sole decision mechanism.

Candidate failure does not reopen the architecture budget. No candidate 13+ may be added merely because the first 12 underperform.

## 10. Evaluation dimensions

### 10.1 Safety quality

Evaluate:

- future max-drawdown calibration;
- rank association for 20D / 60D / 120D downside;
- calibration/discrimination for 10% / 15% / 20% drawdown probabilities;
- stability of the absolute 0-100 scale across years.

### 10.2 Pre-peak warning

Evaluate against ex-post event peaks, while using only PIT inputs to produce warnings:

- primary lead window: 1-20 trading days before eligible major/severe peak;
- precursor window: 21-40 trading days before peak;
- lead-time distribution and persistence;
- post-peak-only warnings tracked separately and not counted as pre-peak success.

### 10.3 False-warning burden

Evaluate:

- calm-period warning rate;
- false Orange/Red duration;
- whipsaw frequency;
- repeated transitions caused by noise;
- time spent unnecessarily suppressing strategy participation.

### 10.4 Recovery quality

Recovery is evaluated explicitly, not treated as a side effect.

Measure:

- time from realized trough / stabilization to SafetyScore deterioration ending;
- time to positive SafetyScore trend;
- identification of Recovery Wave 1 and Wave 2;
- re-entry lag;
- whether the state logic remains defensive beyond the second confirmed recovery wave.

A candidate that warns before crashes but systematically misses recovery is not acceptable as a balanced market-safety engine.

## 11. State machine and hysteresis

Baseline light thresholds are:

- Green: `70-100`;
- Yellow: `50-<70`;
- Orange: `30-<50`;
- Red: `0-<30`.

These are starting thresholds, not automatically final thresholds. Only small pre-registered threshold sensitivity is allowed; thresholds may not be optimized on downstream PnL.

State transitions use the SafetyScore path plus deterministic persistence/hysteresis rules.

### Risk worsening

A single-day SafetyScore drop cannot by itself complete Green→Yellow, Yellow→Orange, or Orange→Red.

Two admissible confirmation paths exist:

- persistence: multiple consecutive sessions below the relevant threshold;
- fast deterioration: rapid multi-day decline with minimum multi-session confirmation.

An emergency transition is allowed only if multiple independent conditions derived from the SafetyScore path jointly confirm extreme deterioration; a one-day score shock alone is insufficient.

### Recovery

Recovery cannot require a full return to Green. The engine must distinguish:

- `NONE`;
- `WAVE1` — bottoming / early stabilization;
- `WAVE2` — confirmed recovery sufficient to reopen meaningful participation.

Recovery confirmation may use SafetyScore level, trough distance, 5D / 20D slope, acceleration, and persistence, but all are deterministic derivatives of the same SafetyScore path.

The decision layer must not remain fully defensive after confirmed `WAVE2`. This is a hard design requirement, not an optional optimization target.

## 12. Canonical G output contract

If a new G is promoted, its public interface is intentionally small:

```text
SafetyScore: 0-100
Light: GREEN | YELLOW | ORANGE | RED
SafetyTrend: IMPROVING | STABLE | DETERIORATING
RecoveryState: NONE | WAVE1 | WAVE2
CrashWarning: NONE | WATCH | WARNING
```

`Light`, `SafetyTrend`, `RecoveryState`, and `CrashWarning` are deterministic derivatives of the SafetyScore path and frozen state rules. They are not separate independent prediction engines.

## 13. Strategy boundary

During JOB56-JOB58, G is evaluated only as a market-safety engine. G candidates cannot be selected by strategy PnL.

After G freezes, Job2 may map G state to parameter profiles of the same strategy engine. The architecture must permit state-dependent settings such as:

- entry threshold;
- confirmation requirement;
- candidate quality floor;
- position sizing;
- exit sensitivity;
- maximum exposure / Pool Cap;
- recovery-specific entry behavior.

This is explicitly not a commitment to four separate stock-selection strategies. The preferred downstream concept is one strategy engine with state-dependent parameter profiles. Exact strategy mappings are a Job2 problem and must not contaminate G model selection.

## 14. Promotion rule

Final model selection uses a **Balanced composite + hard floors**.

The composite may rank surviving candidates, but a candidate is ineligible for promotion if it fails any pre-registered floor in:

- Safety calibration;
- pre-peak warning;
- false-warning burden;
- recovery timing;
- chronological robustness.

Numeric floors must be frozen before candidate outcomes are used for final selection. Their derivation may use the frozen TW-G3 benchmark, the pre-existing 2017-2025 event registry, and domain constraints, but not candidate-specific post-hoc tuning.

The final outcome must be exactly one of:

- `G_FINAL_PROMOTED`;
- `G_FINAL_CHALLENGER_ONLY`;
- `G_FINAL_NO_ROBUST_IMPROVEMENT`.

If no challenger clears the hard floors robustly, TW-G3 remains canonical.

## 15. Robustness kill tests

Finalists must survive, at minimum:

- leave-one-crash-event-out;
- leave-one-year-out sensitivity;
- economic-family ablation;
- source-delay perturbation;
- missing-data stress;
- threshold perturbation;
- calibration stability;
- recovery stability;
- single-event dependence test;
- single-family dependence test.

A model that depends materially on one event, one family, one exact threshold, or implausibly precise release timing is rejected or retained only as challenger.

## 16. Execution roadmap

The rebuild is intentionally consolidated into three major jobs. Internal stages are durable checkpoints, not user approval gates.

### JOB56 — G5 Data & Information Foundation

Purpose: create the certified information foundation once, without model fitting.

Stages:

1. freeze candidate budget and economic-family map;
2. batch source discovery/acquisition by source family;
3. close PIT/vintage/available_at rules;
4. deterministic 2017-2025 materialization;
5. semantic deduplication;
6. low-cost feature/family screening;
7. freeze rebuilt economic families.

Required output: one central machine-readable candidate ledger plus compact evidence artifacts referenced by stable IDs/hashes.

Terminal outcome:

- `G5_INFORMATION_FOUNDATION_READY`; or
- `G5_INFORMATION_FOUNDATION_INSUFFICIENT`.

If insufficient, G5 stops. No model tournament is forced.

### JOB57 — G5 Safety Engine Tournament

Runs only if JOB56 is READY.

Purpose: construct and compare bounded candidate architectures under the frozen research contract.

Stages:

1. freeze model / calibration / threshold sensitivity grids and hard-floor methodology;
2. build <=12 architecture candidates across the three approved families;
3. expanding chronological OOS fit/predict/calibrate;
4. evaluate Safety quality, pre-peak warning, false-warning burden, and recovery;
5. identify finalists without promotion.

JOB57 does not change the canonical G.

### JOB58 — Robustness + Final G Decision

Runs only on JOB57 finalists.

Purpose: kill fragile candidates and make one final model-governance decision.

Stages:

1. run all robustness kill tests;
2. apply Balanced composite + hard floors;
3. compare surviving candidate(s) with frozen TW-G3 benchmark;
4. issue exactly one final G outcome;
5. freeze canonical artifacts if promoted, otherwise preserve TW-G3 as canonical and archive challengers.

## 17. Anti-fragmentation and token-efficiency rules

- JOB56-JOB58 are the complete G rebuild line; ordinary source questions do not spawn new jobs.
- Internal stages continue automatically under the same job unless a genuine user-dependent blocker exists.
- One central candidate ledger owns mutable candidate status; stage reports reference it rather than duplicating long narratives.
- Source-family evidence is collected once and shared by all candidate consumers.
- Same-domain useful agents are resumed with delta-only context under the existing Reuse-First Agent Policy.
- Independent source lanes may run in parallel, but broad duplicate repo reads are prohibited.
- Candidate and architecture budgets are frozen before outcome inspection.
- Failed candidates are not replaced after failure is observed.
- Focused checks run between stages; full rule audit, workspace hygiene, and Temporary Sweep run at terminal boundaries.
- 2026 remains sealed until the later authorized OOS stage outside this design.

## 18. Success criteria

The G rebuild is complete when one of the three final outcomes is reached with:

- deterministic 2017-2025 replay;
- auditable source/PIT provenance;
- absolute 0-100 SafetyScore calibration;
- balanced evidence across downside calibration, pre-peak warning, false-warning burden, and recovery;
- robustness kill tests completed;
- no use of 2026 outcomes;
- no downstream PnL used to choose G;
- explicit canonical/fallback decision;
- a clean handoff contract for later Job2 state-dependent strategy parameters.

## 19. Design integrity notes

This spec deliberately separates three decisions that must not be conflated:

1. **information eligibility** — JOB56;
2. **predictive model quality** — JOB57;
3. **robustness and canonical promotion** — JOB58.

It also deliberately treats recovery as a first-class requirement. A model that exits risk effectively but re-enters too late is not considered a successful market-safety engine.

No implementation plan or JOB56 dispatch is authorized by this document alone. The next step after user review is to write the implementation plan, then prepare the normal dispatch workflow.