# Monster50 Source and Generator Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a fresh Run Two Monster50 research pipeline that keeps the future +50% outcome in a historical label builder only and produces PIT-safe Select/Entry candidates from separately certified inputs.

**Architecture:** Separate the pipeline into label truth, decision-time feature snapshots, deployable candidate generation, and evaluation-only frontier reporting. Every boundary uses allowlists and rejects future labels, 2026 records, legacy D20 fields, and downstream performance fields before Select/Entry.

**Tech Stack:** Python standard library, pandas, unittest, JSON/CSV manifests.

**Spec:** `CENTRAL/CODEX_INPUT.md` (`JOB_1_MONSTER50_SOURCE_ACQUISITION_FRESH_GENERATOR_AND_CONCEPT_REBUILD_20260909`)

## Global Constraints

- Development period is `2017-01-01` through `2025-12-31`; 2026 is sealed until Job 5.
- Run One is read-only; D20 Type1/taxonomy/multiplier remains legacy-only.
- The historical +50%/one-month result is permitted only in label truth and evaluation, never live Select/Entry input.
- No formal/live model claim, formal scanner, or Job 2 transition occurs in this plan.
- Raw market, dated membership, and corporate-action inputs require PIT certification before formal candidate promotion.

---

## File Structure

- `MODEL/Monster50/MONSTER50_RESEARCH_LABEL_CONTRACT.md`: frozen meaning of the research label and unresolved evidence alternatives.
- `CODE/monster50/research_label.py`: creates historical labels from declared price convention only.
- `CODE/monster50/feature_snapshot.py`: creates allowed decision-time technical snapshots and strips prohibited fields.
- `CODE/monster50/select_entry_generator.py`: creates non-ranked candidate rows from an explicit, fixed rule configuration.
- `CODE/monster50/source_provenance.py`: validates materialized source manifests and reports source status without promoting them.
- `tests/test_monster50_research_label.py`, `tests/test_monster50_feature_snapshot.py`, `tests/test_monster50_select_entry_generator.py`, `tests/test_monster50_source_provenance.py`: unit and contamination guards.
- `RESULTS/JOB_1_MONSTER50_SOURCE_AND_GENERATOR_PLAN.md`: source status, recovery route, and implementation checkpoint record.
- `RESULTS/JOB_1_MONSTER50_RETURN_COUNT_FRONTIER.md`: evaluation-only report generated only after upstream sources are certified.

### Task 1: Freeze the Research Label Contract

**Files:**
- Create: `MODEL/Monster50/MONSTER50_RESEARCH_LABEL_CONTRACT.md`
- Create: `RESULTS/JOB_1_MONSTER50_SOURCE_AND_GENERATOR_PLAN.md`

**Interfaces:**
- Consumes: targeted Run One D31/D36 label evidence and `CENTRAL/CODEX_INPUT.md`.
- Produces: `label_horizon_sessions`, `return_reference`, `corporate_action_convention`, and label-only boundary for later code.

- [ ] **Step 1: Document the candidate conventions**

Record a 20-trading-session high-versus-decision-close label as the initial development convention and distinguish it from calendar-month or 40-session diagnostic alternatives.

- [ ] **Step 2: Record the unresolved source condition**

Require the convention to remain `RESEARCH_LABEL_ONLY_PENDING_PRICE_CERTIFICATION` until raw/adjusted price provenance is certified.

- [ ] **Step 3: Commit documentation checkpoint**

```bash
git add MODEL/Monster50/MONSTER50_RESEARCH_LABEL_CONTRACT.md RESULTS/JOB_1_MONSTER50_SOURCE_AND_GENERATOR_PLAN.md
git commit -m "Freeze Monster50 research label contract"
```

### Task 2: Add a Historical Label Builder

**Files:**
- Create: `tests/test_monster50_research_label.py`
- Create: `CODE/monster50/research_label.py`

**Interfaces:**
- Consumes: `build_mother_labels(prices: pandas.DataFrame, horizon_sessions: int = 20, threshold: float = 0.5) -> pandas.DataFrame`.
- Produces: `date`, `code`, `label_max_forward_return`, `label_hit_50pct`, `label_first_hit_session`; output is marked `research_label_only=True`.

- [ ] **Step 1: Write a failing test**

```python
def test_builds_a_20_session_label_without_returning_future_prices():
    rows = build_mother_labels(frame)
    assert rows.loc[0, "label_hit_50pct"] is True
    assert "high" not in rows.columns
```

- [ ] **Step 2: Run the isolated test and confirm failure**

```bash
python -m unittest tests.test_monster50_research_label -v
```

- [ ] **Step 3: Implement minimal label-only logic**

Use only each date's close and subsequent high values; reject dates after 2025, missing prices, non-positive reference closes, and unrecognized price-convention values.

- [ ] **Step 4: Run isolated and full tests**

```bash
python -m unittest tests.test_monster50_research_label -v
python -m unittest discover -v
```

- [ ] **Step 5: Commit**

```bash
git add CODE/monster50/research_label.py tests/test_monster50_research_label.py
git commit -m "Add Monster50 historical label builder"
```

### Task 3: Create Decision-Time Feature Snapshots and Leakage Guards

**Files:**
- Create: `tests/test_monster50_feature_snapshot.py`
- Create: `CODE/monster50/feature_snapshot.py`

**Interfaces:**
- Consumes: `build_feature_snapshot(prices: pandas.DataFrame, lookback_sessions: int = 20) -> pandas.DataFrame`.
- Produces: `date`, `code`, `close`, `ret10`, `ret20`, `vol20`, `volume_ratio_5_20`; it rejects all fields in `FORBIDDEN_SELECT_ENTRY_COLUMNS`.

- [ ] **Step 1: Write a failing test for decision-time features**

```python
def test_snapshot_rejects_future_label_columns_and_2026_rows():
    with self.assertRaisesRegex(ValueError, "future-derived"):
        build_feature_snapshot(frame_with_label)
```

- [ ] **Step 2: Run the isolated test and confirm failure**

```bash
python -m unittest tests.test_monster50_feature_snapshot -v
```

- [ ] **Step 3: Implement the allowlisted snapshot**

Sort by `code,date`, calculate rolling features from same-or-earlier observations only, and reject `label_*`, MFE/MAE, PnL/NAV, D20, revenue radar, and 2026 fields before calculation.

- [ ] **Step 4: Run isolated and full tests**

```bash
python -m unittest tests.test_monster50_feature_snapshot -v
python -m unittest discover -v
```

- [ ] **Step 5: Commit**

```bash
git add CODE/monster50/feature_snapshot.py tests/test_monster50_feature_snapshot.py
git commit -m "Add PIT-safe Monster50 feature snapshots"
```

### Task 4: Add Fixed-Rule Select/Entry Candidate Generation

**Files:**
- Create: `tests/test_monster50_select_entry_generator.py`
- Create: `CODE/monster50/select_entry_generator.py`

**Interfaces:**
- Consumes: `generate_candidates(snapshot: pandas.DataFrame, rule: dict[str, float]) -> pandas.DataFrame`.
- Produces: candidate rows derived exclusively from snapshot allowlist fields and the declared rule hash; no outcome ranking or parameter search.

- [ ] **Step 1: Write a failing test for a fixed rule**

```python
def test_generator_uses_declared_features_without_label_or_d20_inputs():
    rows = generate_candidates(snapshot, {"min_ret20": 0.1, "max_vol20": 0.08})
    assert rows["rule_id"].eq("M50-R2-FIXED-001").all()
```

- [ ] **Step 2: Run the isolated test and confirm failure**

```bash
python -m unittest tests.test_monster50_select_entry_generator -v
```

- [ ] **Step 3: Implement the fixed-rule generator**

Validate exact supported rule keys, reject unknown or forbidden input columns, emit no labels, and produce an immutable canonical JSON rule hash.

- [ ] **Step 4: Run isolated and full tests**

```bash
python -m unittest tests.test_monster50_select_entry_generator -v
python -m unittest discover -v
```

- [ ] **Step 5: Commit**

```bash
git add CODE/monster50/select_entry_generator.py tests/test_monster50_select_entry_generator.py
git commit -m "Add fixed-rule Monster50 candidate generator"
```

### Task 5: Add Source-Provenance Validation and Final Job 1 Report

**Files:**
- Create: `tests/test_monster50_source_provenance.py`
- Create: `CODE/monster50/source_provenance.py`
- Modify: `MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json`
- Modify: `RESULTS/JOB_1_MONSTER50_SOURCE_AND_GENERATOR_PLAN.md`
- Modify: current Job 1 status and handoff files.

**Interfaces:**
- Consumes: `validate_source_manifest(manifest: dict[str, object]) -> dict[str, object]`.
- Produces: fail-closed `PIT_CERTIFIED` or a field-level blocker list, never inferred certification.

- [ ] **Step 1: Write a failing provenance test**

```python
def test_source_manifest_requires_raw_hash_and_available_at_before_certification():
    result = validate_source_manifest({"source_url": "https://example.test"})
    assert result["status"] == "BLOCKED"
    assert "source_sha256" in result["missing_fields"]
```

- [ ] **Step 2: Run the isolated test and confirm failure**

```bash
python -m unittest tests.test_monster50_source_provenance -v
```

- [ ] **Step 3: Implement fail-closed source validation**

Require URL, raw response hash, retrieval time, period, price convention, availability rule, and PIT status. Leave current dependencies blocked unless actual materialized evidence satisfies all fields.

- [ ] **Step 4: Update reports and run verification**

```bash
python -m unittest discover -v
git diff --check
```

- [ ] **Step 5: Commit and push checkpoint**

```bash
git add CODE/monster50/source_provenance.py tests/test_monster50_source_provenance.py MODEL/Monster50 RESULTS CENTRAL DATA HANDOFF.md
git commit -m "Add Monster50 source and generator safeguards"
git push origin main
```

## Self-Review

- All user deliverables map to Tasks 1-5; the return/count frontier is deferred until Task 5 confirms that source certification permits development evaluation.
- The task sequence prevents label data from entering snapshot or generator interfaces.
- No task requires D20 lineage, Run One writes, 2026, or a formal scanner claim.
