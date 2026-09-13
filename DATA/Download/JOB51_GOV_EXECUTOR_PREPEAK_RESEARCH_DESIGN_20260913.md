# JOB51 Governance + Executor + Pre-Peak G Research Design

## Goal
Close the two known workflow defects exposed by JOB48-JOB50 while continuing G research in the same bounded job without opening 2026 or promoting a new RED model.

## Lane A — terminal governance consistency
1. Repair the stale JOB50-era `CENTRAL/CURRENT_STATUS.md` Next Gate before terminal close.
2. Add a reusable terminal-consistency gate used by `tools/finalize_dispatch.ps1` before ACK.
3. Introduce explicit dispatch metadata `terminal_status_sync_token`. For JOB51 it is `JOB51`. The gate must verify that the current-status terminal truth and the first paragraph under `## Next Gate` both contain that token before a COMPLETE/BLOCKED/FAILED ACK may be published.
4. Governance-only sync jobs may set a different token intentionally; therefore the validator must use the dispatch-declared token rather than assuming task_id == mainline truth.
5. Governance/workflow files changed by this lane require scoped backup before mutation, followed by focused rule audit and workspace hygiene.

## Lane B — executor activity truth
Lifecycle remains `READY -> RUNNING -> COMPLETE|BLOCKED|FAILED`.

Activity becomes explicit and separate:
- `ACTIVE`: current executor turn is substantively executing.
- `INTERRUPTED`: lifecycle is still RUNNING but the executor turn ended without a terminal result; `Continue` resumes without a second preflight.
- `PENDING`: explicitly waiting for user input/decision.

Required behavior:
- preflight acquires the RUNNING lock and writes `executor_status: ACTIVE`.
- `set_executor_status.ps1` supports `INTERRUPT`, `PENDING`, and `CONTINUE`; `CONTINUE` may resume from either `INTERRUPTED` or `PENDING` to `ACTIVE`.
- Before any nonterminal assistant response while lifecycle is RUNNING, the executor must set `INTERRUPTED` unless it is genuinely waiting for user input, in which case it sets `PENDING`.
- Terminal finalize rejects lifecycle state that still reports an invalid activity combination.
- This repository can record and validate activity state, but cannot detect a host/model turn ending out-of-band without the executor calling the transition helper. The contract must state this limitation explicitly rather than implying a background process exists.

## Lane C — pre-peak G hypothesis tournament
JOB50 proved Champion/A/B have zero primary 1-20-session pre-peak recall; B alone showed limited 21-40-session extended recall. A is not reopened as a candidate.

All research remains isolated and recommendation-only. `CODE/tw_g/engine.py` and canonical TW-G3 behavior remain immutable.

### Frozen event/evaluation contract
- Eligible positive episodes: ex-post drawdown >=15%; severe >=20% reported separately.
- Primary success window: trading sessions `peak-20 .. peak-1`.
- Extended warning: `peak-40 .. peak-21`.
- `peak` is evaluation-only and may never enter features.
- Peak-to-recovery RED is protective/late behavior, not a pre-peak hit and not automatically a false alarm.
- False-warning burden is measured only in calm/non-event time after excluding positive pre-peak windows and the peak-to-recovery protective interval.
- 2018 major episode is training/warm-up history for the first OOS fold.
- 2020, 2022, and 2024 major/severe peaks are the primary expanding-event OOS challenge sequence.
- 2021 correction is a negative/correction-discrimination challenge.
- 2026 is sealed.

### Candidate H1 — Temporal Pool Synchronization
Use only PIT-safe pool/state/coverage/Pressure/route features already available to JOB48. Derive train-time-safe 5/10/20-session deltas, velocity persistence, acceleration persistence, number of simultaneously deteriorating pools, core-pool synchronization, and Pressure slope. Fit deterministic L2 logistic models inside expanding chronological folds only.

### Candidate H2 — State-Transition Hazard
Model the discrete-time hazard of entering a future primary pre-peak window from benign/less-stressed states using only decision-time state transitions, time-in-state, StressBreadth trajectory, Pressure trajectory, pool deterioration persistence, core participation, and missingness/coverage. Deterministic L2 logistic; train-fold-only standardization/thresholding.

### Candidate H3 — Interpretable Precursor Rule
Bounded rule search over a deliberately small frozen grid built from cross-pool deterioration count, core participation, velocity percentile persistence, acceleration concurrence, Pressure slope, and coverage gates. No sensor-level amber features, no near proxies, no source recovery. Search-space definition must be frozen before OOS scoring.

### Validation
For each challenger and immutable Champion:
- expanding event-chronological OOS testing: 2020, 2022, 2024 peaks;
- per-event first and closest RED lead sessions;
- primary/extended event recall;
- false-warning episodes/days during calm time;
- correction escalation on 2021;
- persistence/whipsaw;
- leave-one-event sensitivity as secondary robustness only;
- frozen replay hashes and 2026 exclusion proof.

A candidate may be labeled `CREDIBLE_NEXT_HYPOTHESIS` only if it hits at least 2 of 3 primary OOS events in the 1-20-session window, does not rely on one event under leave-one-event sensitivity, and does not increase calm false-warning burden beyond both (a) 25% relative to Champion and (b) 5% of calm OOS days. If no challenger passes, return `PREPEAK_NO_CREDIBLE_HYPOTHESIS`; if evidence conflicts across gates, return `PREPEAK_EVIDENCE_MIXED`.

No candidate may be canonically promoted in JOB51 even if credible. A credible result only authorizes a later user decision on whether to open a promotion/confirmation job.

## Coordinator
Use three independent domains where supported:
- Governance/executor lane.
- H1/H2 quantitative lane.
- H3 rule/false-warning/robustness lane.
Coordinator owns frozen definitions, leakage checks, final comparison, current-status sync, and terminal recommendation.

## Terminal requirements
One concise primary result must state:
- governance bug closure status;
- executor lifecycle bug closure status and limitation;
- Champion vs H1/H2/H3 pre-peak evidence;
- exactly one research recommendation: `PREPEAK_HYPOTHESIS_FOUND`, `PREPEAK_NO_CREDIBLE_HYPOTHESIS`, or `PREPEAK_EVIDENCE_MIXED`;
- next user gate.

No automatic Job2, allocation, sizing, NAV, release, 2026, canonical RED replacement, or further tuning is authorized.