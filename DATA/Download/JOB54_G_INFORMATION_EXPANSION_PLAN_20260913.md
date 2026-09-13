# JOB54 G Information Expansion Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Identify, PIT-certify, materialize, and test genuinely new information families for incremental TW-G market-safety/crash-risk value, then decide whether a later G5 tournament is warranted.

**Architecture:** Use an information-first funnel: contract freeze -> semantic/source inventory -> PIT materialization -> one frozen incremental-information probe -> terminal family verdict. No broad model search occurs inside JOB54. Reuse existing same-domain agent threads where supported and pass only delta context between stages.

**Tech Stack:** Existing repository Python/PowerShell tooling, existing TW-G/JOB48/JOB52 labels and evaluation utilities, free/public auditable data sources, current repository skills.

**Spec:** `DATA/Download/JOB54_G_INFORMATION_EXPANSION_DESIGN_20260913.md`

## Global Constraints

- 2026 outcomes are sealed.
- No canonical G/RED/G4 engine promotion.
- No Job2, allocation, sizing, NAV, strategy PnL, Profit_Sum, release, Monster50/Rapid20 outcome selection.
- Source policy is `OFFICIAL_PREFERRED + VERIFIED_NON_OFFICIAL_FALLBACK`; no purchase or anti-bot bypass.
- Apply `CENTRAL/WORKSPACE_POLICY.md` Reuse-First Agent Policy.
- Stage artifacts are compact durable checkpoints, not approval gates.
- Continue automatically through all executable stages under one RUNNING lock.

---

### Task 1: Freeze JOB54 contract and diagnostic protocol

**Files:**
- Read: JOB52 terminal/stage summaries and existing event/downside label authorities only as needed.
- Create: compact Stage-0 contract/config under `RESULTS/` and/or `DATA/derived/` following repository convention.
- Test: focused contract/leakage tests.

**Interfaces:**
- Consumes: frozen JOB52 baseline evidence, existing 2017-2025 event/downside labels.
- Produces: immutable Stage-0 config/hash used by every later stage.

- [ ] Freeze baseline definition, target labels, outer chronological folds, release-lag semantics, fixed probe family, and quantitative incremental-information gate before new candidate outcomes are inspected.
- [ ] Freeze acquisition budget: <=16 acquisition candidates total and <=4 per economic family.
- [ ] Add/confirm tests that reject 2026 rows, ex-post feature leakage, and transforms fit outside training folds.
- [ ] Write a compact Stage-0 artifact with deterministic hashes.

### Task 2: Build semantic/source inventory and freeze acquisition candidates

**Files:**
- Create: source/semantic candidate matrix and short Stage-1 summary.
- Reuse: existing source policy and current TW-G semantic inventory; do not rebuild unrelated historical manifests.

**Interfaces:**
- Consumes: Stage-0 contract.
- Produces: frozen <=16 candidate rows with source and semantic classification.

- [ ] Search the four approved information families: Credit/Liquidity, Positioning/Market Internals, Global Transmission, Macro Leading.
- [ ] For each plausible series, record economic meaning, source, vintage/release evidence, frequency, lag, coverage, and overlap with existing G concepts.
- [ ] Classify each row as `NEW_INFORMATION_CANDIDATE`, `REDUNDANT_WITH_EXISTING_G`, `PIT_OR_SOURCE_BLOCKED`, or `RESEARCH_ONLY`.
- [ ] Freeze the <=16 acquisition candidates before retrieval/materialization outcomes can influence replacement choices.
- [ ] Write Stage-1 matrix/config hash.

### Task 3: Close source/PIT semantics and materialize eligible new series

**Files:**
- Create/modify only task-scoped raw/derived evidence paths consistent with data skill and workspace policy.
- Create: Stage-2 PIT/source certification matrix and compact materialization manifest.
- Test: release lag, vintage, date coverage, deterministic replay, and 2026 exclusion.

**Interfaces:**
- Consumes: frozen Stage-1 candidates.
- Produces: <=12 PIT-eligible materialized series plus fail-closed reasons for the rest.

- [ ] Retrieve only free/public/auditable historical evidence.
- [ ] Preserve raw source hashes and publication/vintage evidence.
- [ ] Reconstruct decision-time availability causally; forward-fill only where economically/semantically valid and after release time.
- [ ] Fail closed on missing PIT/vintage/release evidence.
- [ ] Materialize no more than 12 eligible new series; do not refill failed slots with new candidates.
- [ ] Write Stage-2 matrix and replay hashes.

### Task 4: Run frozen incremental-information probes

**Files:**
- Create: Stage-3 series/family metrics, event matrix, fold matrix, and short summary.
- Test: same-protocol enforcement, training-only fitting, false-warning accounting, deterministic replay.

**Interfaces:**
- Consumes: Stage-0 probe contract and Stage-2 PIT-eligible series.
- Produces: comparable baseline vs baseline+series vs baseline+family evidence.

- [ ] Use exactly the frozen probe protocol for every survivor; no per-family architecture search or bespoke tuning.
- [ ] Compare dense 20/60/120 downside ranking/calibration and deterioration/transition metrics.
- [ ] Compare 1-20 and 21-40 pre-peak warning contribution, calm false-warning burden, fold stability, and leave-one-major-event sensitivity.
- [ ] Quantify redundancy/incremental contribution relative to existing G inputs.
- [ ] Apply the pre-frozen incremental-information gate without moving thresholds after results are known.
- [ ] Write compact Stage-3 matrices and hashes.

### Task 5: Independent robustness review and terminal synthesis

**Files:**
- Create: Stage-4 terminal result and any focused rule-audit/hygiene evidence required by repository skills.
- Modify: `CENTRAL/CURRENT_STATUS.md` only at terminal.

**Interfaces:**
- Consumes: Stage-1/2/3 artifacts.
- Produces: one allowed JOB54 terminal recommendation.

- [ ] Independently check PIT/source claims, candidate-budget integrity, no replacement-after-failure, no outcome-informed gate changes, and 2026 exclusion.
- [ ] Summarize each family as certified/non-certified, redundant/non-redundant, incremental/non-incremental, and stable/fragile.
- [ ] Emit exactly one: `G5_INFORMATION_EXPANSION_READY`, `G5_INFORMATION_EXPANSION_NEEDS_SOURCE_CLOSURE`, or `G5_INFORMATION_EXPANSION_NO_INCREMENTAL_SIGNAL`.
- [ ] Do not run a G5 model tournament inside JOB54.
- [ ] Run relevant focused tests, rule audit, workspace hygiene, Temporary Sweep, and deterministic replay checks.
- [ ] Synchronize `CURRENT_STATUS` and Next Gate to JOB54, push one terminal main checkpoint, and publish the matching gpt-dispatch terminal ACK.

## Agent execution pattern

- Coordinator owns definitions, budgets, de-duplication, integration, and terminal decision.
- Reuse same-lineage/domain child agents when possible; continuation prompts contain only goal/method/delta/artifact pointers.
- Suggested independent domains: source/PIT eligibility; frozen probe testing; robustness review.
- Only spawn replacements when resume is unavailable/inappropriate; replacements receive a compact baton, not full history.
- If two or more genuinely independent new workers are required, dispatch them in one parallel wave.
