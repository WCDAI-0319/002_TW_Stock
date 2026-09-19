# Full G Composition and Light-Switch Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce a robust full-seven-pool G composition lock, then optimize only the user-authorized existing G light-switch controls over the frozen 2017--2025 evidence.

**Architecture:** Parameterize the existing engine with an immutable candidate configuration whose defaults exactly reproduce the frozen engine.  Stage 1 searches only relative pool and eligible-sensor weights while preserving every pool and all source/PIT inputs.  Stage 2 consumes the serialized Stage-1 lock and searches only existing switching, velocity, acceleration, coupling, and persistence values, evaluating independent yearly-reset capital paths without changing the frozen cap mapping.

**Tech Stack:** Python standard library, pandas, existing `CODE/tw_g` materializer and engine, unittest.

**Spec:** Current user decision in `CENTRAL/ACTIVE_JOB_CONTRACT.json` under `full_g_composition_and_light_switch_optimization`.

## Global Constraints

- 2017--2025 only; reject all 2026 fields and rows.
- All seven pools retain strictly positive functional weights.
- Stage 1 cannot alter source/PIT truth, sensor definitions, state logic, thresholds, caps, Recovery Wave 2, or Job1 rules.
- Stage 2 cannot alter the serialized Stage-1 composition, recovery controls, cap mapping, source/PIT, sensor definitions, or Job1 rules.
- Stage 2 yearly-reset starts each calendar year at NT$1,000,000 and records only the allowed independent-trade capital proxy plus diagnostics.

## Review Focus

- Default candidate configuration must be bit-for-bit behaviorally equivalent to the frozen engine; Task 1 pins this.
- A zero or negative pool weight must fail before materialization; Task 1 pins this.
- Stage-1 sensor candidates may not change an unavailable sensor into a covered one; Task 2 pins this.
- Stage 2 must reject a composition mutation after loading a stage lock; Task 3 pins this.
- Every Stage-2 yearly path must reset to NT$1,000,000 on January 1; Task 3 pins this.

### Task 1: Parameterized existing G engine

**Files:**
- Modify: `CODE/tw_g/engine.py`
- Modify: `CODE/tw_g/materialize.py`
- Test: `tests/test_tw_g_composition_config.py`

- [x] Write failing tests for default-equivalence and strictly-positive seven-pool configuration validation.
- [x] Implement an immutable configuration object, preserve default state behavior, and pass pool budgets through materialization.
- [x] Run focused and existing engine/materializer tests.

### Task 2: Full composition candidate search and lock

**Files:**
- Create: `CODE/research/optimize_job2_g_full_composition.py`
- Create: `tests/test_job2_g_full_composition.py`
- Create: `DATA/derived/job2_g_gate/job2_full_composition_20260919/`
- Create: `RESULTS/JOB2_TWG_FULL_COMPOSITION_OPTIMIZATION_20260919.md`

- [x] Write failing tests for preserved unavailable-sensor coverage, nonzero pool weights, and deterministic candidate serialization.
- [x] Implement bounded candidate generation, full-period independent-trade evaluation, annual robustness checks, and the `G_COMPOSITION_STAGE_LOCK` artifact.
- [x] Run 64-candidate replay and focused tests; selected-replay source/PIT and module-reference checks remain part of the subsequent formal validation.

### Task 3: Locked-composition light-switch sensitivity

**Files:**
- Create: `CODE/research/optimize_job2_g_light_switch.py`
- Create: `tests/test_job2_g_light_switch.py`
- Create: `DATA/derived/job2_g_gate/job2_light_switch_20260919/`
- Create: `RESULTS/JOB2_TWG_LIGHT_SWITCH_OPTIMIZATION_20260919.md`

- [x] Write failing tests that reject a composition override and verify independent NT$1,000,000 yearly resets.
- [x] Implement bounded search only over the authorized existing controls and yearly-reset primary evaluation with required diagnostics.
- [x] Run full relevant tests, deterministic 48-candidate replay, and formal G validation before continuing to Block B.
