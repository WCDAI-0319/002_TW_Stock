# JOB56 G5 Information Foundation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build and freeze a free-only, PIT-auditable, deterministic 2017–2025 G5 information foundation with rebuilt economic families, low-cost chronological screening, and a terminal READY/INSUFFICIENT decision, without fitting or promoting a G5 model.

**Architecture:** JOB56 is isolated from the canonical TW-G3 engine. It freezes a bounded information inventory before predictive inspection, batches source work by source family, certifies PIT/rights/available-at semantics, materializes deterministic decision-time panels, removes semantic/redundant duplicates, then runs low-cost chronological feature/family screening. One central machine-readable ledger owns candidate state; stage artifacts reference evidence IDs and hashes rather than duplicating narratives.

**Tech Stack:** Python 3.x, pandas, numpy where already available, Python stdlib (`dataclasses`, `enum`, `hashlib`, `json`, `pathlib`), existing pytest/unittest harness, Git.

**Spec:** `gpt-dispatch:DATA/Download/G5_CLEAN_REBUILD_DESIGN_20260913.md`

## Global Constraints

- Research/evaluation period is `2017-01-01` through `2025-12-31`; every 2026 observation/outcome is sealed and rejected.
- Canonical G5 data path is free-only: `PUBLIC_FREE`, `FREE_APPLICATION`, or legally obtained `USER_SUPPLIED_FREE`; paid commercial data is ineligible.
- Apply `OFFICIAL_PREFERRED + VERIFIED_NON_OFFICIAL_FALLBACK` and fail closed on unresolved source identity, provenance, semantics, PIT/vintage, `available_at`, rights, or deterministic replay.
- TW-G3 stays frozen. Do not modify `CODE/tw_g/engine.py`, canonical TW-G3 formulas/weights/thresholds, or promote any G5 behavior.
- JOB56 may create G5 foundation code, data, evidence, screening output, and rebuilt economic-family definitions only. It must not fit/tune/tournament a G5 Safety model.
- Do not use PnL, NAV, allocation, sizing, Profit_Sum, downstream strategy outcomes, or 2026 data to discover, screen, or retain information.
- Candidate discovery is frozen before predictive screening. Seed candidates from current audited TW-G3 concepts/evidence plus the exact JOB54/JOB55 concepts; allow at most 24 genuinely new free-only discoveries and at most 4 new discoveries per provisional economic family. Failed candidates are not replaced after outcomes are observed.
- Any user-supplied free series present when Stage 0 freezes may compete if provenance/rights/PIT can be audited. A later user-supplied series does not silently replace a failed frozen candidate inside JOB56.
- Source-family evidence is acquired/researched once and shared by all candidate consumers. Stop work on a route when all consumers are terminal for the relevant gate.
- Internal stages are durable checkpoints, not approval gates. Continue under the same RUNNING lock unless a genuine user-dependent blocker makes the final readiness decision impossible.
- A free application/contact route that remains unavailable may finish `NEED_USER`; JOB56 need not block if the remaining certified foundation independently clears readiness.
- One central candidate ledger is the mutable candidate-state owner. Stage reports reference candidate/evidence IDs and content hashes.
- Reuse `CODE/tw_g/pit.py`, `CODE/tw_g/g_information.py`, `CODE/tw_g/g4_research.py`, and `CODE/tw_g/red_event_registry.py`; do not duplicate their established PIT/hash/rank/label helpers.
- At terminal, run focused tests plus repository rule audit, workspace hygiene, and Temporary Sweep required by the active skills. Push only the terminal main checkpoint, then publish the matching dispatch ACK.

## Planned File Structure

**Create**
- `CODE/tw_g/g5_foundation.py` — candidate schema, source/PIT state machine, discovery budget, freeze hash, semantic/family helpers, readiness gate.
- `CODE/tw_g/g5_sources.py` — normalized source-route/evidence records and reusable source-family certification glue around existing parsers/acquisition artifacts.
- `CODE/tw_g/g5_materialize.py` — observation normalization, decision-time panel materialization, deterministic replay manifests/hashes.
- `CODE/tw_g/g5_screen.py` — frozen low-cost chronological screening; no SafetyScore model fitting.
- `CODE/tw_g/run_job56_g5_information_foundation.py` — JOB56 stage orchestration and compact artifact emission.
- `CODE/tw_g/tests/test_g5_foundation.py`
- `CODE/tw_g/tests/test_g5_sources.py`
- `CODE/tw_g/tests/test_g5_materialize.py`
- `CODE/tw_g/tests/test_g5_screen.py`
- `DATA/derived/tw_g_job1/g5_information_foundation_20260913/` — accepted normalized observations, decision panels, manifests, hashes.
- `RESULTS/JOB56_G5_INFORMATION_CANDIDATE_LEDGER_20260913.json`
- `RESULTS/JOB56_STAGE0_G5_INFORMATION_FREEZE_20260913.json`
- `RESULTS/JOB56_STAGE1_G5_SOURCE_EVIDENCE_20260913.json`
- `RESULTS/JOB56_STAGE2_G5_PIT_MATERIALIZATION_20260913.json`
- `RESULTS/JOB56_STAGE3_G5_SEMANTIC_DEDUP_20260913.json`
- `RESULTS/JOB56_STAGE4_G5_SCREENING_20260913.json`
- `RESULTS/JOB56_STAGE5_G5_FAMILY_FREEZE_20260913.json`
- `RESULTS/JOB56_G5_INFORMATION_FOUNDATION_20260913.md`

**Modify only when evidence is accepted and durable**
- `DATA/DATA_CATALOG.md`
- `DATA/SOURCE_MANIFEST.md`
- `CENTRAL/CURRENT_STATUS.md`

**Must remain unchanged**
- `CODE/tw_g/engine.py`
- current TW-G3 canonical formulas, weights, thresholds, and behavior
- Job2/allocation/sizing/NAV/performance modules

---

### Task 1: Foundation Contract, Candidate State, and Readiness Gate

**Files:**
- Create: `CODE/tw_g/g5_foundation.py`
- Create: `CODE/tw_g/tests/test_g5_foundation.py`

**Interfaces:**
- Input: candidate/evidence dictionaries.
- Output: `validate_candidate_row`, `freeze_inventory`, `canonical_inventory_hash`, `deduplicate_semantics`, `readiness_summary`.

- [ ] **Step 1: Write failing contract tests**

```python
import pytest

from CODE.tw_g.g5_foundation import freeze_inventory, readiness_summary, validate_candidate_row


def test_freeze_rejects_more_than_24_new_discoveries():
    rows = [
        {"candidate_id": f"NEW{i:02d}", "origin": "NEW_DISCOVERY", "family": "macro_leading", "access_class": "PUBLIC_FREE", "uses_2026": False}
        for i in range(25)
    ]
    with pytest.raises(ValueError, match="new discovery budget exceeded"):
        freeze_inventory(rows)


def test_freeze_rejects_more_than_four_new_discoveries_in_one_family():
    rows = [
        {"candidate_id": f"NEW{i}", "origin": "NEW_DISCOVERY", "family": "credit_liquidity", "access_class": "PUBLIC_FREE", "uses_2026": False}
        for i in range(5)
    ]
    with pytest.raises(ValueError, match="per-family new discovery budget exceeded"):
        freeze_inventory(rows)


def test_paid_route_is_ineligible():
    row = {"candidate_id": "X", "origin": "NEW_DISCOVERY", "family": "tail_risk", "access_class": "PAID_COMMERCIAL", "uses_2026": False}
    with pytest.raises(ValueError, match="paid commercial data"):
        validate_candidate_row(row)


def test_readiness_requires_eight_features_four_families_and_no_family_majority():
    families = ["credit", "credit", "internals", "internals", "positioning", "positioning", "macro", "macro"]
    rows = [
        {"candidate_id": f"C{i}", "family": family, "screen_status": "SCREEN_PASS", "replay_status": "DETERMINISTIC", "pit_status": "CERTIFIED", "uses_2026": False}
        for i, family in enumerate(families)
    ]
    assert readiness_summary(rows)["ready"] is True
```

- [ ] **Step 2: Verify tests fail before implementation**

```bash
pytest CODE/tw_g/tests/test_g5_foundation.py -q
```
Expected: import/function failures.

- [ ] **Step 3: Implement minimal contract**

```python
ACCESS_CLASSES = {"PUBLIC_FREE", "FREE_APPLICATION", "USER_SUPPLIED_FREE"}
NEW_DISCOVERY_LIMIT = 24
NEW_DISCOVERY_PER_FAMILY_LIMIT = 4
MIN_RETAINED_FEATURES = 8
MIN_RETAINED_FAMILIES = 4
MAX_FAMILY_SHARE = 0.50
```

`freeze_inventory()` must enforce unique stable IDs, allowed access classes, no 2026 flag, the two new-discovery budgets, deterministic sorting, and a canonical hash. `readiness_summary()` considers only rows with `pit_status=CERTIFIED`, `replay_status=DETERMINISTIC`, and `screen_status=SCREEN_PASS`.

- [ ] **Step 4: Verify focused tests pass**

```bash
pytest CODE/tw_g/tests/test_g5_foundation.py -q
```
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add CODE/tw_g/g5_foundation.py CODE/tw_g/tests/test_g5_foundation.py
git commit -m "feat: add G5 information foundation contract"
```

---

### Task 2: Stage 0 Inventory Assembly and Freeze

**Files:**
- Create: `CODE/tw_g/run_job56_g5_information_foundation.py`
- Modify: `CODE/tw_g/tests/test_g5_foundation.py`
- Produce: `RESULTS/JOB56_STAGE0_G5_INFORMATION_FREEZE_20260913.json`
- Produce/update: `RESULTS/JOB56_G5_INFORMATION_CANDIDATE_LEDGER_20260913.json`

**Interfaces:**
- Input: exact current TW-G3 evidence pointers and `RESULTS/JOB55_G5_SOURCE_PIT_CLOSURE_LEDGER_20260913.json`.
- Output: frozen inventory hash before any future-downside labels are opened.

- [ ] **Step 1: Add freeze-order test**

```python
import pytest

from CODE.tw_g.run_job56_g5_information_foundation import Job56Runner


def test_stage0_freeze_precedes_label_access(tmp_path):
    runner = Job56Runner(tmp_path)
    with pytest.raises(RuntimeError, match="inventory must be frozen"):
        runner.load_screening_labels()
```

- [ ] **Step 2: Verify failure**

```bash
pytest CODE/tw_g/tests/test_g5_foundation.py -q
```
Expected: FAIL because `Job56Runner` does not yet exist.

- [ ] **Step 3: Implement Stage 0 orchestration**

The runner must:
1. consume the dispatch ingress first and route the approved design/plan according to `CENTRAL/WORKSPACE_POLICY.md`; no main-side `DATA/Download/` dependency may remain;
2. seed concepts from current TW-G3 audited information plus exact JOB54/JOB55 concepts;
3. discover any new free-only concepts before label/outcome access, bounded to 24 total and 4 per provisional family;
4. classify origin as `TWG3_REQUALIFY`, `JOB54_55`, `NEW_DISCOVERY`, or `USER_SUPPLIED_FREE`;
5. freeze IDs, provisional family, economic thesis, expected risk direction, access class, and source-family route;
6. write a sorted inventory hash and Stage 0 artifact;
7. set an internal `inventory_frozen=True` state before label-loading methods can run.

Construct Stage 0 data programmatically:

```python
stage0 = {
    "task_id": TASK_ID,
    "period": "2017-01-01..2025-12-31",
    "uses_2026": False,
    "new_discovery_limit": NEW_DISCOVERY_LIMIT,
    "new_discovery_per_family_limit": NEW_DISCOVERY_PER_FAMILY_LIMIT,
    "candidate_count": len(frozen_rows),
    "inventory_sha256": canonical_inventory_hash(frozen_rows),
    "label_access_before_freeze": False,
}
```

- [ ] **Step 4: Run Stage 0 and focused tests**

```bash
pytest CODE/tw_g/tests/test_g5_foundation.py -q
python -m CODE.tw_g.run_job56_g5_information_foundation --root . --through-stage 0
```
Expected: PASS; no future-label file is read before inventory freeze; Stage 0 and central ledger are deterministic.

- [ ] **Step 5: Commit**

```bash
git add CODE/tw_g/run_job56_g5_information_foundation.py CODE/tw_g/tests/test_g5_foundation.py RESULTS/JOB56_STAGE0_G5_INFORMATION_FREEZE_20260913.json RESULTS/JOB56_G5_INFORMATION_CANDIDATE_LEDGER_20260913.json
git commit -m "research: freeze JOB56 G5 information inventory"
```

---

### Task 3: Source-Family Certification and Free-Route Enforcement

**Files:**
- Create: `CODE/tw_g/g5_sources.py`
- Create: `CODE/tw_g/tests/test_g5_sources.py`
- Modify: `CODE/tw_g/run_job56_g5_information_foundation.py`
- Produce: `RESULTS/JOB56_STAGE1_G5_SOURCE_EVIDENCE_20260913.json`
- May create accepted raw source files under: `DATA/raw/tw_g/g5_job56_20260913/<source_family>/`

**Interfaces:**
- Input: frozen Stage 0 ledger plus existing parsers/evidence in `CODE/tw_g/sources.py`, `CODE/tw_g/run_historical_foundation.py`, `DATA/SOURCE_MANIFEST.md`, and exact JOB55 evidence IDs.
- Output: reusable `SourceEvidence` records keyed by stable `evidence_id`.

- [ ] **Step 1: Write failing free-route tests**

```python
import pytest

from CODE.tw_g.g5_sources import certify_source_route


def test_public_free_route_can_proceed():
    result = certify_source_route({"access_class": "PUBLIC_FREE", "source_tier": "A", "provenance_complete": True, "local_bytes_available": True})
    assert result["eligible"] is True


def test_free_application_without_bytes_is_need_user():
    result = certify_source_route({"access_class": "FREE_APPLICATION", "source_tier": "A", "provenance_complete": True, "local_bytes_available": False})
    assert result["terminal_status"] == "NEED_USER"


def test_paid_commercial_route_is_rejected():
    with pytest.raises(ValueError, match="paid"):
        certify_source_route({"access_class": "PAID_COMMERCIAL", "source_tier": "A", "provenance_complete": True, "local_bytes_available": True})
```

- [ ] **Step 2: Verify failure**

```bash
pytest CODE/tw_g/tests/test_g5_sources.py -q
```
Expected: import/function failure.

- [ ] **Step 3: Implement normalized source evidence**

Every shared evidence record must include:

```python
SOURCE_EVIDENCE_FIELDS = (
    "evidence_id", "source_family", "source_id", "source_tier", "access_class",
    "source_reference", "upstream_identity", "retrieved_at", "raw_paths",
    "raw_sha256", "coverage_start", "coverage_end", "release_vintage_rule",
    "rights_note", "terminal_status", "reason",
)
```

Reuse existing official parsers/caches where semantics match; do not clone large parsing logic from `sources.py`. Acquire/certify each source family once and fan the same `evidence_id` to all consumers. `FREE_APPLICATION` or `USER_SUPPLIED_FREE` without auditable local bytes is `NEED_USER`, not fabricated coverage. Paid-only routes are `HARD_BLOCKED` under the approved policy.

- [ ] **Step 4: Run Stage 1 and tests**

```bash
pytest CODE/tw_g/tests/test_g5_sources.py CODE/tw_g/tests/test_g5_foundation.py -q
python -m CODE.tw_g.run_job56_g5_information_foundation --root . --through-stage 1
```
Expected: PASS; one evidence chain per source family; no purchase, paid credentials, anti-bot bypass, or 2026 use.

- [ ] **Step 5: Commit**

```bash
git add CODE/tw_g/g5_sources.py CODE/tw_g/tests/test_g5_sources.py CODE/tw_g/run_job56_g5_information_foundation.py RESULTS/JOB56_STAGE1_G5_SOURCE_EVIDENCE_20260913.json RESULTS/JOB56_G5_INFORMATION_CANDIDATE_LEDGER_20260913.json
git add DATA/raw/tw_g/g5_job56_20260913 2>/dev/null || true
git commit -m "research: certify JOB56 free G5 source families"
```

The conditional raw-data add is allowed only for task-created accepted raw files; do not create an empty directory.

---

### Task 4: PIT Materialization and Deterministic Replay

**Files:**
- Create: `CODE/tw_g/g5_materialize.py`
- Create: `CODE/tw_g/tests/test_g5_materialize.py`
- Modify: `CODE/tw_g/run_job56_g5_information_foundation.py`
- Produce: `DATA/derived/tw_g_job1/g5_information_foundation_20260913/`
- Produce: `RESULTS/JOB56_STAGE2_G5_PIT_MATERIALIZATION_20260913.json`

**Interfaces:**
- Input: source-certified observations with documented `observation_date`, `available_at`, value, source/evidence IDs, units and vintage treatment.
- Reuse: `CODE.tw_g.pit.asof_decision_panel`, `CODE.tw_g.pit.canonical_frame_sha256`, `CODE.tw_g.g_information.reject_2026`.
- Output: deterministic per-candidate decision panels and a combined replay manifest.

- [ ] **Step 1: Write failing PIT tests**

```python
import pandas as pd
import pytest

from CODE.tw_g.g5_materialize import materialize_candidate_panel


def test_observation_cannot_be_used_before_available_at():
    obs = pd.DataFrame({
        "candidate_id": ["X"], "sensor_id": ["X"],
        "observation_date": ["2024-01-02"],
        "available_at": ["2024-01-03T17:00:00+08:00"],
        "value": [1.0],
    })
    panel = materialize_candidate_panel(obs, ["2024-01-03", "2024-01-04"])
    assert pd.isna(panel.loc[panel.decision_date.eq(pd.Timestamp("2024-01-03")), "value"]).all()
    assert panel.loc[panel.decision_date.eq(pd.Timestamp("2024-01-04")), "value"].iloc[0] == 1.0


def test_2026_available_at_is_rejected():
    obs = pd.DataFrame({"candidate_id": ["X"], "sensor_id": ["X"], "available_at": ["2026-01-01T00:00:00+08:00"], "value": [1.0]})
    with pytest.raises(ValueError, match="2026"):
        materialize_candidate_panel(obs, ["2025-12-31"])
```

- [ ] **Step 2: Verify failure**

```bash
pytest CODE/tw_g/tests/test_g5_materialize.py -q
```
Expected: import/function failure.

- [ ] **Step 3: Implement deterministic materialization**

Normalize source-specific frames to:

```text
candidate_id, observation_date, publication_time, available_at,
value, source_id, evidence_id, vintage_id, units
```

Rules:
- reject any source/decision row dated 2026-01-01 or later;
- decision joins use documented `available_at`, never observation date;
- unresolved vintage/available-at stays unavailable/NA;
- retain source/evidence IDs in derived output;
- use the established 2017–2025 Taiwan decision calendar;
- write per-candidate canonical hashes and one combined manifest;
- replay twice during focused verification and require identical hashes.

- [ ] **Step 4: Run Stage 2 and replay verification**

```bash
pytest CODE/tw_g/tests/test_g5_materialize.py CODE/tw_g/tests/test_g5_sources.py -q
python -m CODE.tw_g.run_job56_g5_information_foundation --root . --through-stage 2
python -m CODE.tw_g.run_job56_g5_information_foundation --root . --through-stage 2 --verify-replay
```
Expected: PASS; each retained candidate is deterministic/PIT-certified or terminal `HARD_BLOCKED`/`NEED_USER`; hashes are stable; no 2026 date exists.

- [ ] **Step 5: Commit**

```bash
git add CODE/tw_g/g5_materialize.py CODE/tw_g/tests/test_g5_materialize.py CODE/tw_g/run_job56_g5_information_foundation.py DATA/derived/tw_g_job1/g5_information_foundation_20260913 RESULTS/JOB56_STAGE2_G5_PIT_MATERIALIZATION_20260913.json RESULTS/JOB56_G5_INFORMATION_CANDIDATE_LEDGER_20260913.json
git commit -m "research: materialize deterministic G5 information panels"
```

---

### Task 5: Semantic Deduplication and Economic-Family Rebuild

**Files:**
- Modify: `CODE/tw_g/g5_foundation.py`
- Modify: `CODE/tw_g/tests/test_g5_foundation.py`
- Modify: `CODE/tw_g/run_job56_g5_information_foundation.py`
- Produce: `RESULTS/JOB56_STAGE3_G5_SEMANTIC_DEDUP_20260913.json`

**Interfaces:**
- Input: PIT-certified/materialized candidates plus economic theses/crosswalks.
- Output: nonredundant candidates with final pre-screen economic-family IDs and explicit duplicate/relabel evidence.

- [ ] **Step 1: Add duplicate test**

```python
from CODE.tw_g.g5_foundation import deduplicate_semantics


def test_exact_semantic_relabel_does_not_get_two_votes():
    rows = [
        {"candidate_id": "A", "semantic_key": "foreign_flow_ratio_20d", "source_id": "S1", "source_tier": "A"},
        {"candidate_id": "B", "semantic_key": "foreign_flow_ratio_20d", "source_id": "S2", "source_tier": "B"},
    ]
    kept, rejected = deduplicate_semantics(rows)
    assert [row["candidate_id"] for row in kept] == ["A"]
    assert rejected[0]["status"] == "REJECTED_REDUNDANT"
```

- [ ] **Step 2: Verify failure**

```bash
pytest CODE/tw_g/tests/test_g5_foundation.py -q
```
Expected: FAIL before dedup implementation.

- [ ] **Step 3: Implement deterministic semantic/family rules**

Record `semantic_key`, crosswalk to TW-G3/JOB54/JOB55, final family, duplicate/relabel group, and retained representative rationale. Representative selection is based on source/PIT quality and semantic fidelity before predictive outcomes. Correlation may flag a review cluster but cannot alone define semantic duplication.

- [ ] **Step 4: Run Stage 3 and tests**

```bash
pytest CODE/tw_g/tests/test_g5_foundation.py -q
python -m CODE.tw_g.run_job56_g5_information_foundation --root . --through-stage 3
```
Expected: PASS; duplicate/relabel candidates cannot independently reach screening; every retained candidate has an interpretable family.

- [ ] **Step 5: Commit**

```bash
git add CODE/tw_g/g5_foundation.py CODE/tw_g/tests/test_g5_foundation.py CODE/tw_g/run_job56_g5_information_foundation.py RESULTS/JOB56_STAGE3_G5_SEMANTIC_DEDUP_20260913.json RESULTS/JOB56_G5_INFORMATION_CANDIDATE_LEDGER_20260913.json
git commit -m "research: rebuild G5 economic information families"
```

---

### Task 6: Low-Cost Chronological Screening and Final Family Freeze

**Files:**
- Create: `CODE/tw_g/g5_screen.py`
- Create: `CODE/tw_g/tests/test_g5_screen.py`
- Modify: `CODE/tw_g/run_job56_g5_information_foundation.py`
- Produce: `RESULTS/JOB56_STAGE4_G5_SCREENING_20260913.json`
- Produce: `RESULTS/JOB56_STAGE5_G5_FAMILY_FREEZE_20260913.json`

**Interfaces:**
- Input: Stage 3 deterministic decision panels plus frozen TAIEX close labels at `DATA/derived/tw_g_job48/taiex_close_2017_2025.csv`.
- Reuse: `build_forward_labels(..., horizons=(20, 60, 120))`, `spearman_correlation`, `fit_train_standardizer`.
- Output: per-fold/per-candidate screening metrics and a frozen retained family roster. No SafetyScore model.

- [ ] **Step 1: Write anti-leakage tests with a defined fixture**

```python
import pandas as pd

from CODE.tw_g.g5_screen import screen_candidate


def synthetic_candidate_frame_2017_2021():
    dates = pd.date_range("2017-01-03", "2021-12-31", freq="B")
    return pd.DataFrame({
        "decision_date": dates,
        "value": range(len(dates)),
        "forward_max_drawdown_20": [-0.01] * len(dates),
        "forward_max_drawdown_60": [-0.02] * len(dates),
        "forward_max_drawdown_120": [-0.03] * len(dates),
    })


def test_screening_fit_uses_prior_years_only():
    result = screen_candidate(synthetic_candidate_frame_2017_2021(), test_year=2021, expected_risk_direction=1)
    assert result["train_max_year"] == 2020
    assert result["test_year"] == 2021


def test_screening_never_returns_model_or_safety_score():
    result = screen_candidate(synthetic_candidate_frame_2017_2021(), test_year=2021, expected_risk_direction=1)
    assert "model" not in result
    assert "safety_score" not in result
```

- [ ] **Step 2: Verify failure**

```bash
pytest CODE/tw_g/tests/test_g5_screen.py -q
```
Expected: import/function failure.

- [ ] **Step 3: Implement frozen screening protocol**

After Stage 0 freeze, construct future-downside labels from TAIEX close for horizons `(20, 60, 120)`. Use expanding chronological OOS test years 2020–2025. Every fold fits transforms/normalization only on dates before its test year.

Permitted transform roster is fixed to:
- raw/level;
- trailing `delta_5`;
- trailing `delta_20`;
- robust training-only standardization;
- training-only percentile/rank transform when semantically meaningful.

No transform may be added after candidate outcomes are inspected.

Per candidate/fold, record:
- Spearman association with future max drawdown at 20/60/120 days;
- tail-risk lift/discrimination for drawdown `>=10%`, `>=15%`, `>=20%` where positives exist;
- expected-risk sign consistency;
- missingness/coverage;
- conservative one-session source-delay perturbation;
- single-year/event concentration.

Final structural statuses:
- `SCREEN_PASS`: expected direction is coherent, evidence appears across at least two horizons or one horizon plus tail-risk discrimination, result is not dependent on one test year/event, and a one-session source delay does not invert direction;
- `SCREEN_WEAK`: some signal exists but breadth/strength requirements fail;
- `SCREEN_UNSTABLE`: direction materially flips across chronological folds or is dominated by one event/year.

Do not choose correlation thresholds from observed maxima. JOB57 owns model-level quantitative hard floors.

- [ ] **Step 4: Run screening and final readiness**

```bash
pytest CODE/tw_g/tests/test_g5_screen.py CODE/tw_g/tests/test_g5_foundation.py -q
python -m CODE.tw_g.run_job56_g5_information_foundation --root . --through-stage 5
```
Expected: PASS. `readiness_summary()` uses only `SCREEN_PASS + CERTIFIED + DETERMINISTIC` candidates.

Foundation is READY only if all are true:
- at least 8 retained nonredundant screened features;
- at least 4 economic families;
- no family exceeds 50% of retained features;
- every retained feature has deterministic 2017–2025 replay and causal `available_at`;
- no retained feature uses 2026 or paid commercial data.

Otherwise recommendation is `G5_INFORMATION_FOUNDATION_INSUFFICIENT`; do not loosen the gate after observing the result.

- [ ] **Step 5: Commit**

```bash
git add CODE/tw_g/g5_screen.py CODE/tw_g/tests/test_g5_screen.py CODE/tw_g/run_job56_g5_information_foundation.py RESULTS/JOB56_STAGE4_G5_SCREENING_20260913.json RESULTS/JOB56_STAGE5_G5_FAMILY_FREEZE_20260913.json RESULTS/JOB56_G5_INFORMATION_CANDIDATE_LEDGER_20260913.json
git commit -m "research: screen and freeze G5 information families"
```

---

### Task 7: Terminal Synthesis, Authority Updates, and Verification

**Files:**
- Modify: `DATA/DATA_CATALOG.md` only for accepted durable G5 data.
- Modify: `DATA/SOURCE_MANIFEST.md` only for accepted durable source evidence.
- Modify: `CENTRAL/CURRENT_STATUS.md`
- Create: `RESULTS/JOB56_G5_INFORMATION_FOUNDATION_20260913.md`
- Finalize: `RESULTS/JOB56_G5_INFORMATION_CANDIDATE_LEDGER_20260913.json`

**Interfaces:**
- Input: Stage 0–5 artifacts/hashes.
- Output: exactly one terminal recommendation: `G5_INFORMATION_FOUNDATION_READY` or `G5_INFORMATION_FOUNDATION_INSUFFICIENT`.

- [ ] **Step 1: Add terminal invariant test**

The test loads the final result JSON/ledger and asserts:

```python
assert result["recommendation"] in {"G5_INFORMATION_FOUNDATION_READY", "G5_INFORMATION_FOUNDATION_INSUFFICIENT"}
assert result["uses_2026"] is False
assert result["g5_model_fit"] is False
assert result["g5_model_promoted"] is False
assert all(row["access_class"] != "PAID_COMMERCIAL" for row in retained_rows)
```

If recommendation is READY, also assert the 8-feature / 4-family / <=50%-share readiness gate.

- [ ] **Step 2: Run all focused TW-G tests before terminal docs**

```bash
pytest CODE/tw_g/tests/test_g5_foundation.py CODE/tw_g/tests/test_g5_sources.py CODE/tw_g/tests/test_g5_materialize.py CODE/tw_g/tests/test_g5_screen.py CODE/tw_g/tests/test_g_information.py CODE/tw_g/tests/test_g4_research.py CODE/tw_g/tests/test_g4_safety.py CODE/tw_g/tests/test_red_event_registry.py -q
```
Expected: PASS.

- [ ] **Step 3: Write terminal result and authority deltas**

`RESULTS/JOB56_G5_INFORMATION_FOUNDATION_20260913.md` must record task/completion status, exact recommendation, frozen inventory hash, final ledger hash, certified/materialized/screen-pass counts by family, unresolved `NEED_USER` routes and whether they matter to readiness, and explicit confirmation of no G5 model fit/promotion, no PnL/Job2, no paid data, and no 2026.

If READY, the first Next Gate is user authorization for JOB57 Safety Engine Tournament planning/dispatch. If INSUFFICIENT, record the exact insufficiency/reopen conditions and do not auto-start JOB57.

Update `DATA/DATA_CATALOG.md` and `DATA/SOURCE_MANIFEST.md` only for accepted durable evidence. Update `CENTRAL/CURRENT_STATUS.md` so current truth and first Next Gate match JOB56 and sync token `JOB56`.

- [ ] **Step 4: Run terminal verification**

```bash
pytest CODE/tw_g/tests -q
pytest tests/test_dispatch_content_compliance.py tests/test_dispatch_running_lock.py tests/test_gpt_dispatch_write_scope.py -q
```

Then run the repository-required rule audit, workspace hygiene, and Temporary Sweep procedures from the declared skills. Verify:
- main contains no `DATA/Download/` files;
- consumed ingress has no surviving canonical dependency;
- `CODE/tw_g/engine.py` hash is unchanged from JOB56 start;
- 2026 remains sealed;
- no G5 model-fit/promotion artifact exists;
- stage artifacts reference central ledger/evidence hashes instead of duplicating mutable state.

- [ ] **Step 5: Create the terminal checkpoint**

```bash
git add CODE/tw_g/g5_foundation.py CODE/tw_g/g5_sources.py CODE/tw_g/g5_materialize.py CODE/tw_g/g5_screen.py CODE/tw_g/run_job56_g5_information_foundation.py
git add CODE/tw_g/tests/test_g5_foundation.py CODE/tw_g/tests/test_g5_sources.py CODE/tw_g/tests/test_g5_materialize.py CODE/tw_g/tests/test_g5_screen.py
git add DATA/derived/tw_g_job1/g5_information_foundation_20260913 RESULTS/JOB56_* DATA/DATA_CATALOG.md DATA/SOURCE_MANIFEST.md CENTRAL/CURRENT_STATUS.md
git commit -m "JOB56 close G5 information foundation"
git status --short
```
Expected: task-owned changes committed and workspace clean, except explicitly permitted ignored/runtime files.

Push the terminal main checkpoint only after verification. Then publish the matching `gpt-dispatch` terminal ACK with lifecycle `COMPLETE`, `BLOCKED`, or `FAILED` and sync token `JOB56`; terminal ACK removes the consumed JOB56 design/plan ingress copies according to the Download-ingress contract.

## Terminal Acceptance Checklist

- [ ] Candidate inventory froze before predictive-label inspection.
- [ ] New discovery budget stayed at <=24 total and <=4 per provisional economic family.
- [ ] No failed candidate was replaced after predictive/source outcome inspection.
- [ ] All retained inputs are free-only and auditable; paid commercial routes are excluded.
- [ ] All retained inputs have source identity, PIT/vintage treatment, causal `available_at`, deterministic replay, and no 2026 data.
- [ ] Semantic duplicates/relabels cannot receive multiple votes.
- [ ] Low-cost screening is chronological and does not fit a SafetyScore/G5 model.
- [ ] READY gate is satisfied or task returns INSUFFICIENT without weakening it.
- [ ] TW-G3 canonical engine/formulas/weights/thresholds are unchanged.
- [ ] No Job2/PnL/NAV/allocation/sizing/Profit_Sum evidence influenced selection.
- [ ] `DATA/DATA_CATALOG.md`, `DATA/SOURCE_MANIFEST.md`, `CENTRAL/CURRENT_STATUS.md`, final ledger, and terminal result agree.
- [ ] Focused tests, terminal rule audit, workspace hygiene, and Temporary Sweep pass or precise blockers are recorded.

## Allowed Terminal Recommendation

Exactly one:
- `G5_INFORMATION_FOUNDATION_READY`
- `G5_INFORMATION_FOUNDATION_INSUFFICIENT`

## Job Lifecycle Completion Strings

Exactly one:
- `JOB56_G5_INFORMATION_FOUNDATION_COMPLETE`
- `JOB56_G5_INFORMATION_FOUNDATION_BLOCKED`
- `JOB56_G5_INFORMATION_FOUNDATION_FAILED`
