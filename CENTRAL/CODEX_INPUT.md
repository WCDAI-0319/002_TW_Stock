status: READY
watcher_execution: MANUAL
task_id: JOB1-M50-CA-FEATURE-SEQUENCE-AUDIT-20260910-12
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input

## Job 1 — Monster50 corporate-action feature-sequence audit and corrected baseline

### Why this task exists
GPT completed the feasible Job 1 architecture/regime prework first. During that prework a concrete data/feature-sequencing defect risk was identified that cannot be resolved honestly without running the full local 2017-2025 OHLCV pipeline.

This is therefore a narrow prerequisite audit. It is NOT the autonomous model-tuning job.

Read first, in governance order, then read:
- `CENTRAL/DISCUSSION_BRIEF.md`
- `CENTRAL/CURRENT_STATUS.md`
- `RESULTS/JOB_1_TUNING_CONCLUSION_PACKAGE_20260910.md`
- `RESULTS/JOB_1_RUN1_FORENSIC_PERFORMANCE_COMPARISON_20260910.md`

Run One root remains STRICTLY READ ONLY:
`C:\Users\User\Desktop\OPEN_AI\飆股`

### Root-cause hypothesis to verify before changing code
`CODE/monster50/corporate_action_source.py::apply_post_event_quarantine()` marks an ex-right/ex-dividend event date and the following 60 sessions as unsafe.

But current `CODE/monster50/research_proxy_replay.py::build_research_proxy_snapshot()` does approximately:
1. attach dated industry membership;
2. remove `ca_quarantine60=True` rows;
3. compute ret20/ret60/vol20/vol5_20 on the remaining compressed per-code sequence.

This may bridge a rolling/pct-change calculation directly from a post-quarantine observation to a pre-event observation across the deleted 61-session gap, defeating the intended corporate-action quarantine.

Do not assume the hypothesis is correct merely because GPT identified it. Reproduce it first.

### Mandatory debugging/TDD discipline
Before production-code modification:
1. construct a minimal synthetic price path with a corporate-action discontinuity and a 60-session quarantine;
2. write a focused regression test that demonstrates whether the current implementation bridges across the quarantined interval;
3. verify that test fails for the intended reason under current code;
4. only then implement the smallest correct fix;
5. verify the new focused test and all relevant existing Monster50 tests pass.

Root cause, not symptom, must be documented.

## Correct feature semantics if the hypothesis is confirmed
The intended research-proxy sequence is:

1. preserve the full chronological market sequence per code;
2. attach the valid dated industry interval to each market row;
3. compute stock-only rolling/return features on the full chronological sequence, using explicit no-fill behavior where applicable:
   - ret20
   - ret60
   - vol20
   - vol5_20
4. only after those features exist, mark/exclude rows that are not clean decision-time signal rows (`ca_quarantine60=True` or otherwise feature-invalid);
5. on each date, compute industry/market cross-sectional aggregates using only clean, feature-valid constituent rows for that date;
6. derive:
   - `industry_rs20 = industry_ret20 - market_ret20`
   - `stock_vs_ind20 = ret20 - industry_ret20`;
7. emit only clean decision-time rows.

Important: a quarantined/invalid stock must not contaminate same-date industry or market aggregates.

Do not solve this by compressing time, forward-filling through the event, or silently adjusting raw prices.

### Required regression tests
At minimum prove:
- event date through the intended following 60 trading sessions cannot emit an eligible signal row;
- a post-quarantine return/rolling feature does not bridge to pre-event prices through rows removed from the sequence;
- first genuinely safe post-event ret60 uses a valid chronological 60-session post-event history rather than pre-event history;
- an invalid/quarantined constituent does not feed same-date industry or market aggregate calculations;
- clean no-event sequences preserve expected return/rolling calculations;
- 2026 remains rejected/sealed.

If the exact intended first-safe-session interpretation differs from the current 60-session marker convention, document the off-by-one semantics explicitly and test it. Do not silently change the quarantine contract.

## Full baseline replay after fix
If the hypothesis is confirmed and fixed, regenerate Monster50 research artifacts using the corrected feature pipeline and existing fixed `M50-R2-D31STYLE-V1` candidate protocol.

Use a NEW versioned canonical output directory; do not overwrite historical evidence. Suggested path:
`DATA/derived/monster50_job1/research_proxy_replay_ca_safe_20260910/`

Persist at minimum:
- `candidates_2017_2025.csv`
- `independent_trade_ledger_2017_2025.csv` as diagnostic evidence only
- `active_suppressed_trade_ledger_2017_2025.csv`
- `trigger_signal_ledger_2017_2025.csv`
- `metrics.json`
- a compact old-vs-corrected comparison CSV/JSON if useful.

Executable performance semantics remain:
`ONE_ACTIVE_POSITION_PER_CODE`

All raw triggers must remain preserved separately. Suppressed triggers remain future Job 2 evidence, not adds/reductions.

### Required old-vs-corrected comparison
Compare the existing historical baseline against the CA-safe corrected baseline on:
- candidate count;
- total triggers;
- executable trades;
- suppressed active-position triggers and suppression rate;
- candidate key overlap / matched share / Jaccard where meaningful;
- entry-tier distribution;
- mean and median realized return;
- win rate;
- Profit Factor;
- >=+10/+20/+30/+50 shares and counts;
- yearly 2018-2025 results;
- exit-reason distribution;
- top-code concentration / outlier dependence where available.

Explicitly state whether the old baseline changed materially or negligibly.

## Recheck only the already-declared RET60 diagnostics
On the corrected baseline only, re-evaluate the existing fixed diagnostics:
- RET60_Q20
- RET60_Q40
- RET60_Q60

Use the same definitions as the prior bounded tuning job. This is a survivorship/reproducibility check, NOT authorization to search new thresholds or tune anything.

Report whether the prior qualitative finding — that RET60 quality gating improves some trade-quality metrics — survives the CA-safe correction.

Do NOT:
- invent Q10/Q30/Q50/etc;
- search new Select rules;
- build the D23 replacement yet;
- tune by strong/bridge/stress years;
- change Entry/Exit architecture;
- touch Rapid20;
- use Crash/TW-G/G;
- do Job 2 work.

## Research-year boundary
2017 remains warm-up under the current data and 252-session history contract. Do not weaken the history requirement merely to manufacture 2017 trades.

The research-only partitions documented by GPT remain context only:
- high-opportunity: 2020/2021/2023/2024/2025;
- bridge: 2019;
- stress: 2018/2022.

Do not tune or switch parameters by these partitions in this task.

## Documentation updates
If a defect is confirmed:
- preserve all old artifacts as historical/provisional evidence;
- clearly mark prior Monster50 performance/tuning conclusions as pre-CA-safe comparison evidence where necessary;
- update `CENTRAL/CURRENT_STATUS.md` with corrected baseline facts;
- do not erase the prior audit history.

If the hypothesis is disproved, document exactly why the existing sequence is safe and provide the regression evidence; do not make an unnecessary behavioral change.

## Completion package
Create:
`RESULTS/JOB_1_M50_CA_FEATURE_SEQUENCE_AUDIT_20260910.md`

It must state:
1. whether the hypothesized bridge bug was reproduced;
2. exact root cause;
3. code/test change if any;
4. corrected baseline metrics if changed;
5. old-vs-corrected impact;
6. RET60 Q20/Q40/Q60 survivorship check;
7. what GPT should use as the new authoritative research baseline;
8. remaining blockers before autonomous Monster50 architecture search.

Run relevant tests and include concrete verification results.

## Hard boundaries
- 2017-2025 data only; 2026 sealed.
- Run One read only.
- no Rapid20 changes.
- no new model tuning or architecture search.
- no Job 2, sizing, allocation, add/reduce, G/TW-G/Crash/Recovery.
- no silent overwrite of old evidence.

End exactly one:
- `JOB_1_M50_CA_FEATURE_AUDIT_READY_FOR_GPT_REVIEW`
- `JOB_1_M50_CA_FEATURE_AUDIT_BLOCKED`

Do not launch any follow-on task automatically.
