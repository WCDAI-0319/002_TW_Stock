# JOB51 Governance + Executor + Pre-Peak G Research Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Close the stale-current-status and false-active executor defects, then run a bounded pre-peak G hypothesis tournament without changing canonical RED or opening 2026.

**Architecture:** Three independent lanes execute under one coordinator. Governance/executor changes are backed up before mutation and verified with focused tests. Research challengers live in isolated JOB51 modules/results and use only existing PIT-safe JOB48/JOB50 inputs. Terminal finalize is gated by a reusable current-status consistency check.

**Tech Stack:** PowerShell, Python 3, unittest/pytest-compatible tests, pandas/numpy or existing deterministic stack already used in `CODE/tw_g/`; no new dependency unless already present.

**Spec:** `DATA/Download/JOB51_GOV_EXECUTOR_PREPEAK_RESEARCH_DESIGN_20260913.md`

## Global Constraints
- 2026 remains sealed; reject any row dated 2026-01-01 or later.
- No canonical RED/TW-G engine promotion in JOB51.
- No new sensor/source recovery and no amber/proxy expansion.
- `CODE/tw_g/engine.py` behavior remains immutable.
- Governance/workflow mutation requires scoped backup first.
- No Job2/allocation/sizing/NAV/release work.
- Terminal result is recommendation-only and returns to a user gate.

---

### Task 1: Backup governance/executor files and add failing lifecycle tests

**Files:**
- Backup: `CENTRAL/WORKSPACE_POLICY.md`, `tools/do_job_preflight.ps1`, `tools/set_executor_status.ps1`, `tools/finalize_dispatch.ps1`, `tests/test_dispatch_running_lock.py`
- Modify: `tests/test_dispatch_running_lock.py`
- Create: `tests/test_terminal_status_sync.py`

**Interfaces:**
- Consumes: current READY/RUNNING control-plane contract.
- Produces: failing tests for ACTIVE/INTERRUPTED/PENDING transitions and terminal status sync gate.

- [ ] Create scoped backup with `SKILLS/backup/SKILL.md` before tracked governance/workflow mutation.
- [ ] Add a failing assertion that preflight writes `executor_status: ACTIVE` instead of `RUNNING`.
- [ ] Add failing tests for `INTERRUPT`, `PENDING`, and `CONTINUE` transitions, including `CONTINUE` from both INTERRUPTED and PENDING.
- [ ] Add failing test showing a second preflight still rejects lifecycle `RUNNING` regardless of activity state.
- [ ] Create `tests/test_terminal_status_sync.py` covering: matching token PASS, stale `Next Gate` FAIL, missing token FAIL, governance job with explicitly different declared sync token PASS.
- [ ] Run focused tests and confirm they fail for the new expectations.

### Task 2: Implement executor activity state

**Files:**
- Modify: `tools/do_job_preflight.ps1`
- Modify: `tools/set_executor_status.ps1`
- Modify: `CENTRAL/WORKSPACE_POLICY.md`
- Modify: `tools/README.md`

**Interfaces:**
- Consumes: RUNNING lifecycle lock.
- Produces: `executor_status: ACTIVE|INTERRUPTED|PENDING`, with CONTINUE -> ACTIVE.

- [ ] In `Publish-RunningLock`, emit `executor_status: ACTIVE`.
- [ ] Change `set_executor_status.ps1` action set to `INTERRUPT`, `PENDING`, `CONTINUE`; permit CONTINUE from INTERRUPTED or PENDING only.
- [ ] Preserve lifecycle `status: RUNNING`; activity transitions must never acquire a new lock or alter task identity/base/input blob.
- [ ] Update workspace/tool docs: before any nonterminal response while lifecycle RUNNING, executor must publish INTERRUPTED unless genuinely waiting on user input, which uses PENDING. Explicitly document that repo tooling cannot detect an out-of-band model-turn end without the executor invoking the helper and does not imply a background watcher.
- [ ] Run focused dispatch tests until green.

### Task 3: Add terminal current-status consistency gate

**Files:**
- Create: `tools/validate_terminal_current_status.ps1`
- Modify: `tools/finalize_dispatch.ps1`
- Modify: `CENTRAL/WORKSPACE_POLICY.md`
- Test: `tests/test_terminal_status_sync.py`

**Interfaces:**
- Consumes: `TaskId`, terminal `Status`, `terminal_status_sync_token`, `CENTRAL/CURRENT_STATUS.md`.
- Produces: PASS/FAIL before terminal ACK.

- [ ] Implement validator that reads dispatch metadata and requires non-empty `terminal_status_sync_token` for jobs declaring status sync.
- [ ] Require current status to contain the sync token in terminal truth and in the first paragraph under `## Next Gate`.
- [ ] Do not assume task id equals current-status token; use the explicit metadata so governance-only sync jobs remain valid.
- [ ] Modify `finalize_dispatch.ps1` to call this validator before terminal ACK. On failure, throw `NOT_TERMINAL:current_status_sync_failed` and leave dispatch lifecycle RUNNING.
- [ ] Run terminal-status tests until green.

### Task 4: Freeze JOB51 research inputs and event folds

**Files:**
- Create: `CODE/tw_g/job51_prepeak_common.py`
- Create: `CODE/tw_g/tests/test_job51_prepeak_common.py`
- Inputs: `DATA/derived/tw_g_job48/red_event_registry_2017_2025.csv`, `RESULTS/JOB50_TWG_RED_PREPEAK_EVENT_MATRIX_20260913.csv`, `RESULTS/JOB50_TWG_RED_PREPEAK_SUMMARY_20260913.json`, TW-G3 daily pool/state ledger used by JOB48.

**Interfaces:**
- Produces: deterministic event windows, calm mask, chronological folds, shared metrics.

- [ ] Write failing tests for strict primary window `[-20,-1]`, extended `[-40,-21]`, and exclusion of peak-to-recovery from false-warning burden.
- [ ] Implement deterministic event/fold builder with 2018 warm-up, 2020/2022/2024 OOS peaks, 2021 correction challenge, 2026 hard rejection.
- [ ] Record all frozen input paths and hashes before modeling.
- [ ] Verify deterministic replay hash.

### Task 5: Challenger H1 — Temporal Pool Synchronization

**Files:**
- Create: `CODE/tw_g/job51_h1_temporal_sync.py`
- Create: `CODE/tw_g/tests/test_job51_h1_temporal_sync.py`

**Interfaces:**
- Consumes: PIT-safe pool/state/coverage/Pressure/route features.
- Produces: frozen H1 OOS daily RED series and fold metrics.

- [ ] Write failing tests proving 5/10/20-session derived features use only past/current rows.
- [ ] Build train-fold-only temporal deltas, persistence and cross-pool synchronization features.
- [ ] Fit deterministic L2 logistic model with train-only standardization/threshold selection.
- [ ] Produce OOS predictions for 2020, 2022, 2024 folds only; no full-history threshold leakage.
- [ ] Save compact fold metrics and replay hash.

### Task 6: Challenger H2 — State-Transition Hazard

**Files:**
- Create: `CODE/tw_g/job51_h2_transition_hazard.py`
- Create: `CODE/tw_g/tests/test_job51_h2_transition_hazard.py`

**Interfaces:**
- Consumes: decision-time state transitions, time-in-state, StressBreadth/Pressure trajectories, pool persistence, coverage/missingness.
- Produces: frozen H2 OOS daily RED series and fold metrics.

- [ ] Write failing tests proving transition/time-in-state features are causal and fold-local.
- [ ] Implement deterministic discrete-time L2 logistic hazard model.
- [ ] Fit/threshold only on earlier history for each event fold.
- [ ] Save OOS signals, fold metrics and replay hash.

### Task 7: Challenger H3 — Interpretable Precursor Rule

**Files:**
- Create: `CODE/tw_g/job51_h3_precursor_rule.py`
- Create: `CODE/tw_g/tests/test_job51_h3_precursor_rule.py`

**Interfaces:**
- Consumes: existing cross-pool/core/velocity/acceleration/Pressure/coverage features.
- Produces: frozen bounded rule search space, H3 OOS RED series and metrics.

- [ ] Define and hash a small search grid before reading OOS outcomes: cross-pool deterioration count, core participation, velocity persistence percentile, acceleration concurrence, Pressure slope, coverage gate.
- [ ] Add test proving no search candidate uses sensor-level amber inputs or future information.
- [ ] Tune within each training fold only and freeze selected rule before its OOS event.
- [ ] Save OOS signals, selected rule per fold, metrics and replay hash.

### Task 8: Coordinator comparison and recommendation

**Files:**
- Create: `CODE/tw_g/run_job51_prepeak_tournament.py`
- Create: `RESULTS/JOB51_TWG_PREPEAK_HYPOTHESIS_COMPARISON_20260913.json`
- Create: `RESULTS/JOB51_TWG_PREPEAK_EVENT_MATRIX_20260913.csv`
- Create: `RESULTS/JOB51_GOV_EXECUTOR_PREPEAK_RESEARCH_20260913.md`
- Modify: `CENTRAL/CURRENT_STATUS.md`

**Interfaces:**
- Consumes: Champion + H1/H2/H3 frozen OOS signals and governance verification.
- Produces: one terminal recommendation and synchronized Next Gate.

- [ ] Compare primary recall, extended recall, closest lead, calm false-warning episodes/days, 2021 correction escalation, persistence/whipsaw, and leave-one-event sensitivity.
- [ ] Apply the spec gate: `CREDIBLE_NEXT_HYPOTHESIS` requires >=2/3 primary OOS hits, leave-one-event robustness, and false-warning burden <= Champion+25% and <=5% calm OOS days.
- [ ] Emit exactly one research recommendation: `PREPEAK_HYPOTHESIS_FOUND`, `PREPEAK_NO_CREDIBLE_HYPOTHESIS`, or `PREPEAK_EVIDENCE_MIXED`.
- [ ] Update `CENTRAL/CURRENT_STATUS.md` terminal truth and first Next Gate paragraph to contain `JOB51`; remove stale JOB50-era Next Gate.
- [ ] Record governance/executor fix status and the documented out-of-band turn limitation.
- [ ] Run relevant TW-G tests, dispatch tests, rule audit, workspace hygiene and Temporary Sweep as required.
- [ ] Call terminal finalize with `terminal_status_sync_token: JOB51`; ACK only after the current-status validator passes.

### Task 9: Verification before completion

- [ ] Re-run focused lifecycle/status-sync tests fresh and record zero failures.
- [ ] Re-run relevant JOB51/TW-G tests fresh and record zero failures.
- [ ] Verify no row >=2026-01-01 in any JOB51 research artifact.
- [ ] Verify `CODE/tw_g/engine.py` hash unchanged from JOB50 base.
- [ ] Verify no canonical MODEL/TW_G promotion or Job2 artifacts changed.
- [ ] Verify main terminal checkpoint pushed and matching gpt-dispatch ACK published.
