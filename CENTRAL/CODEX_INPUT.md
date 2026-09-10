status: READY
watcher_execution: MANUAL
task_id: JOB1-TWG-AUTHORITY-AND-DAILY-CONDITIONING-20260910-13
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input

## Job 1 prerequisite — recover frozen TW-G authority and materialize daily G conditioning

### User-approved direction

Calendar-year regime partitions are superseded as the primary Job 1 conditioning mechanism.

Read first:
- governance chain in normal order;
- `CENTRAL/JOB1_G_CONDITIONING_DELTA_20260910.md`;
- `CENTRAL/DISCUSSION_BRIEF.md`;
- `CENTRAL/CURRENT_STATUS.md`.

The goal is to produce a **PIT-safe daily TW-G state/value for 2017-2025** so later Monster50/Rapid20 research can condition on decision-time G rather than hindsight year labels.

This is NOT an alpha-tuning task.

Run One local evidence root remains STRICTLY READ ONLY:
`C:\Users\User\Desktop\OPEN_AI\飆股`

2026 remains sealed.

---

# Phase A — Targeted latest-G authority recovery

Do NOT broadly rescan Run One model history.

Search authority-first and only as needed for the latest TW-G contract, especially known names / descendants:
- `DATA/TW_G_V01_MARKET_SAFETY_SPEC.md`
- `DATA/TW_G_V02_P2_P7_CONTRACT.md`
- `TW_G_REGION_SCOPE_CONTRACT.md`
- `MARKET_SAFETY_CRASH_RECOVERY_FRAMEWORK.md`
- direct references to `Top2Tail`, `CoverageFactor`, `TW-G v0.2`, `WeightedMean`, or the final user-approved G caps.

The later contract must supersede older framework snapshots where explicitly revised.

### Required latest-authority fingerprint

Before implementation, verify the recovered final contract against these expected later-generation fingerprints:

- P1-P7 pool budgets = `25 / 15 / 20 / 12 / 12 / 8 / 8`;
- `PoolRisk = 0.70 * WeightedMean + 0.30 * Top2Tail`;
- Top2Tail risk-ranked, original sensor weights preserved, one-valid fallback explicit;
- CoverageFactor = `1.0` when coverage >=60%, `0.5` at 40-59%, `0` below 40%;
- StateScore Healthy/Weak/NG = `0 / 0.5 / 1`;
- StressBreadth = `sum(P1-P6 StateScore*CF) + 0.5*P7 StateScore*CF`;
- Pool state thresholds expected: Healthy <70, Weak 70-<90, NG >=90 unless a later explicit authority supersedes them;
- G caps / conditioning values expected: GREEN 1.00, YELLOW 0.80, ORANGE 0.50, RED 0.00, RECOVERY_WAVE_2 0.65;
- latest percentile regime expected: daily 1260/min252, weekly 260/min52, monthly 60/min24, quarterly 20/min16, expanding PIT warm-up before full rolling window;
- separate Level / V5 / V20 / slow-release distributions;
- missing=NA, no winsorization, mid-rank ties;
- 99%+ requires long-history confirmation; catastrophic status is not percentile-only;
- P1/P5/P6/P7 primarily TW internal; P4 US-policy/rates-led; P3 US/global-to-TW transmission; P2 TW liquidity + US/global credit/funding.

### Explicitly superseded

The older:
`PoolRisk = 0.60 * median + 0.40 * max`

must NOT be implemented if the later `0.70 WeightedMean + 0.30 Top2Tail` authority is recovered.

If authority documents conflict and the newest user-approved version cannot be established, STOP and report the conflict. Do not infer.

### Required exact fields to recover before Phase B

Recover, with exact source path/lineage:
- every P1-P7 sensor name;
- sensor weight within pool;
- raw-risk direction / formula;
- update frequency;
- Level / V5 / V20 or slow-release treatment;
- available-at / PIT rule;
- PoolRisk formula;
- coverage and CoverageFactor behavior;
- YELLOW rule;
- all ORANGE routes;
- Pressure formula;
- all RED routes and persistence rules;
- Recovery Wave 2 rule;
- G state-to-value mapping;
- any P1×P3 coupling/gate rule;
- any P4 realized-vs-forward policy weighting;
- any later override not represented in the fingerprint above.

Persist the recovered, self-contained Run Two copy as a NEW canonical handoff, suggested:
`MODEL/TW_G_CONDITIONING_CONTRACT_V02.md`

The Run One originals remain unmodified.

---

# Phase B — PIT source/data coverage audit

Before calculating G, build an exact sensor-source coverage matrix for 2017-2025.

For every sensor include:
- pool;
- sensor id/name;
- REGION_TAG;
- TARGET_MARKET=TW;
- TRANSMISSION_ROLE;
- intended weight;
- local/source path;
- source provider;
- period coverage;
- frequency;
- available_at rule;
- first-release/vintage status where relevant;
- PIT status;
- usable for daily historical G: YES / PARTIAL / NO;
- blocker if not usable.

Use source-first / fail-closed rules:
- revised macro data must not overwrite historical first-release data when the contract requires vintage truth;
- no modern constituent backfill for historical breadth;
- no future information;
- missing is NA, never zero;
- do not invent a sensor proxy unless the recovered frozen contract explicitly authorizes that proxy.

You may use existing Run Two sources and targeted read-only Run One sources. If an explicitly named official source route in the frozen contract is locally materializable under existing permissions, it may be used with provenance/hash/timing preserved. Do not silently introduce a new provider or new model definition.

Persist a compact matrix, suggested:
`DATA/derived/tw_g_job1/sensor_source_coverage_2017_2025.csv`

---

# Phase C — Daily G materialization, only if authority and data are sufficient

If Phase A establishes the exact latest contract and Phase B supplies sufficient PIT-safe inputs, implement/materialize the frozen G engine without tuning it.

Required daily output period:
`2017-01-01 through 2025-12-31`

Use only information available at each decision time.

Minimum daily ledger fields:
- date
- g_state
- g_value
- P1_risk, P1_state, P1_coverage, P1_coverage_factor
- P2_risk, P2_state, P2_coverage, P2_coverage_factor
- P3_risk, P3_state, P3_coverage, P3_coverage_factor
- P4_risk, P4_state, P4_coverage, P4_coverage_factor
- P5_risk, P5_state, P5_coverage, P5_coverage_factor
- P6_risk, P6_state, P6_coverage, P6_coverage_factor
- P7_risk, P7_state, P7_coverage, P7_coverage_factor
- stress_breadth
- pressure
- velocity/acceleration summaries sufficient to reproduce state
- orange_level flag
- orange_velocity flag
- orange_single_extreme flag
- pressure_red flag
- cross_pool_fast_red flag
- single_pool_red flag
- recovery_wave_2 flag
- overall confidence/coverage
- source_pit_status

Suggested canonical output:
`DATA/derived/tw_g_job1/daily_tw_g_2017_2025.csv`

Also persist enough intermediate sensor/pool data to reproduce the ledger, but avoid unnecessary exploratory artifact sprawl.

### G must remain exogenous

Absolutely forbidden inputs to G:
- Monster50/Rapid20 trade returns;
- winner/loser labels;
- MFE/MAE;
- future market returns;
- calendar-year identity;
- strategy hit rate if not part of the pre-existing frozen G contract;
- any parameter chosen because it improves Job 1 alpha performance.

Do NOT tune G thresholds based on 2017-2025 outcomes in this task.

---

# Phase D — Sanity / episode diagnostics, not tuning

If a daily ledger is produced, report descriptive episode checks only:
- state-day counts by year for GREEN/YELLOW/ORANGE/RED/RECOVERY_WAVE_2;
- transition counts;
- longest episode per state;
- coverage/confidence distribution;
- state timeline around known diagnostic episodes already named in the frozen framework (e.g. 2018 Q4, 2020 shock, 2022 rate bear, 2024/08 carry unwind, 2025/04 tariff shock).

These are sanity checks, not authorization to modify thresholds to fit those episodes.

Do not calculate Monster50 or Rapid20 performance by G yet. That happens only after GPT reviews this prerequisite.

---

# Important current Job 1 blockers not part of this task

Do NOT fix or tune these here:
- Monster50 corporate-action feature-sequence defect;
- Monster50 holding-path corporate-action return issue;
- Monster50 D23 replacement search;
- Rapid20 same-code overlap correction;
- Rapid20 benchmark-CA sanitation;
- Select/Entry/Profit/Exit tuning;
- Job 2 allocation/sizing/add-reduce/NAV.

They remain separate work after G conditioning is reviewed.

---

# Verification and failure behavior

Required tests must prove at minimum:
- historical percentile calculation never sees future observations;
- release-date data cannot appear before its available-at point;
- missing sensor stays NA;
- CoverageFactor follows the recovered latest contract;
- old 0.6/0.4 PoolRisk formula is not accidentally used;
- state transition logic is deterministic and reproducible;
- RED maps to G=0.00;
- 2026 input is rejected;
- Run One is never modified.

If exact latest authority or necessary PIT inputs are insufficient, do not fabricate a full daily ledger. Produce the authority recovery + coverage/blocker report and stop.

---

# Deliverables

1. `RESULTS/JOB_1_TWG_AUTHORITY_DAILY_CONDITIONING_20260910.md`
2. `MODEL/TW_G_CONDITIONING_CONTRACT_V02.md` if authority can be established
3. `DATA/derived/tw_g_job1/sensor_source_coverage_2017_2025.csv`
4. `DATA/derived/tw_g_job1/daily_tw_g_2017_2025.csv` only if legitimately materializable
5. relevant tests / reproducibility evidence
6. update `CENTRAL/CURRENT_STATUS.md` with prerequisite conclusion only

Report must explicitly state:
- latest G authority selected and why;
- superseded G generation(s);
- whether the expected fingerprint matched;
- exact unresolved parameters, if any;
- PIT source coverage by pool;
- whether a daily 2017-2025 G ledger is usable for Job 1 conditioning;
- what remains before attaching G to Monster50/Rapid20 signals.

End exactly one:
- `JOB_1_TWG_DAILY_CONDITIONING_READY_FOR_GPT_REVIEW`
- `JOB_1_TWG_DAILY_CONDITIONING_BLOCKED`

No automatic follow-on task.
