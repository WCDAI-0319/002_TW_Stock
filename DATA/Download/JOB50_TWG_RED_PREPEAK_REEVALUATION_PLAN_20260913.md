# JOB50 TW-G RED Pre-Peak Re-evaluation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Re-score frozen JOB48 Champion/A/B RED outputs against pre-peak event-level warning quality without tuning or model changes.

**Architecture:** Reuse the JOB48 event registry and frozen daily RED series. Add an isolated evaluator that maps RED episodes to event-relative trading-day windows, separates pre-peak warnings from post-peak protective states and unattached false alarms, then emits event and summary artifacts. No model engine path is changed.

**Tech Stack:** Python, pandas/standard library as already used by the repo, pytest, existing JOB48 CSV/JSON artifacts.

**Spec:** `DATA/Download/JOB50_TWG_RED_PREPEAK_REEVALUATION_CONTRACT_20260913.md`

## Global Constraints
- 2026 sealed.
- No tuning, retraining, refitting, threshold search, feature changes, or canonical promotion.
- Frozen JOB48 Champion/A/B predictions only.
- Primary OOS event scoring uses 2020-2025 peaks; 2018 warm-up event is descriptive only.
- Peak is ex-post scoring anchor only and never a feature.
- Current TW-G3 champion remains immutable.

---

### Task 1: Build deterministic pre-peak evaluator

**Files:**
- Create: `CODE/tw_g/prepeak_red_evaluation.py`
- Test: `CODE/tw_g/tests/test_prepeak_red_evaluation.py`

**Interfaces:**
- Consumes: JOB48 timing CSV and event registry CSV.
- Produces: event-relative RED episode classification and per-event metrics for champion/a/b.

- [ ] Write failing tests for strict pre-peak semantics: -1 to -20 primary, -21 to -40 extended, >40 very early, peak-day/post-peak not a pre-peak hit.
- [ ] Write tests proving contiguous episode classification is mutually exclusive and post-peak protective days are not counted as unattached false alarms.
- [ ] Implement the minimal deterministic evaluator.
- [ ] Run focused tests and confirm pass.

### Task 2: Replay frozen JOB48 signals

**Files:**
- Create: `CODE/tw_g/run_job50_prepeak_reevaluation.py`
- Read only: `RESULTS/JOB48_TWG_RED_TIMING_20260913.csv`
- Read only: `DATA/derived/tw_g_job48/red_event_registry_2017_2025.csv`
- Read only: `RESULTS/JOB48_TWG_RED_LINE_COMPARISON_20260913.json`

**Interfaces:**
- Consumes: exact frozen artifacts and hashes.
- Produces: deterministic event matrix and summary JSON.

- [ ] Assert input paths and record hashes before scoring.
- [ ] Assert zero rows dated 2026-01-01 or later.
- [ ] Score Champion, A, B without modifying their signal series.
- [ ] Mark 2018 event descriptive only; OOS primary events are 2020-2025 eligible major/severe peaks.
- [ ] Emit `RESULTS/JOB50_TWG_RED_PREPEAK_EVENT_MATRIX_20260913.csv`.
- [ ] Emit `RESULTS/JOB50_TWG_RED_PREPEAK_SUMMARY_20260913.json`.
- [ ] Replay twice and confirm byte-identical/hash-identical output.

### Task 3: Interpret evidence without tuning

**Files:**
- Create: `RESULTS/JOB50_TWG_RED_PREPEAK_REEVALUATION_20260913.md`

**Interfaces:**
- Consumes: Task 2 artifacts.
- Produces: one decision token and next user gate.

- [ ] Compare OOS primary pre-peak hit recall, extended recall, lead timing, avoidable drawdown, unattached false episodes/days, correction escalation, and persistence/whipsaw.
- [ ] Separate post-peak protection from pre-peak success and from false warning burden.
- [ ] Do not use JOB48 daily `major20` recall as winner gate; include only as historical diagnostic if useful.
- [ ] Output exactly one: `PREPEAK_EVIDENCE_SUPPORTS_B_NEXT_HYPOTHESIS`, `PREPEAK_EVIDENCE_SUPPORTS_CHAMPION_RETENTION`, or `PREPEAK_EVIDENCE_INCONCLUSIVE`.
- [ ] If A has no credible pre-peak advantage and materially higher burden, record `RESEARCH_PATH_CLOSED`; otherwise leave A open but unpromoted.

### Task 4: Verify and terminalize

**Files:**
- Modify at terminal only: `CENTRAL/CURRENT_STATUS.md`

- [ ] Run focused evaluator tests plus relevant TW-G tests.
- [ ] Run rule audit and workspace hygiene.
- [ ] Verify no intentional diff to `CODE/tw_g/engine.py`, MODEL rules, JOB48 artifacts, or 2026 inputs.
- [ ] Update CURRENT_STATUS with JOB50 evidence conclusion and explicit next user gate; do not authorize tuning automatically.
- [ ] Commit/push terminal checkpoint to main and publish matching gpt-dispatch ACK.
