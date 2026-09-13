# JOB56 G5 Information Foundation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build and freeze a free-only, PIT-auditable, deterministic 2017–2025 G5 information foundation with rebuilt economic families, low-cost chronological screening, and a terminal READY/INSUFFICIENT decision, without fitting or promoting a G5 model.

**Architecture:** JOB56 is isolated from the canonical TW-G3 engine. It freezes a bounded information inventory before predictive inspection, batches source work by source family, certifies PIT/rights/available-at semantics, materializes deterministic decision-time panels, removes semantic/redundant duplicates, then runs low-cost chronological feature/family screening. One central machine-readable ledger owns candidate state; stage artifacts reference evidence IDs and hashes rather than duplicating narratives.

**Tech Stack:** Python 3.x, pandas, numpy where already available, Python stdlib (`dataclasses`, `enum`, `hashlib`, `json`, `pathlib`), existing `unittest`/pytest test harness, Git.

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
- Reuse the existing PIT primitives in `CODE/tw_g/pit.py`, G information helpers in `CODE/tw_g/g_information.py`, chronological rank helper in `CODE/tw_g/g4_research.py`, and label construction in `CODE/tw_g/red_event_registry.py` instead of duplicating them.
- At terminal, run focused tests plus repository rule audit, workspace hygiene, and Temporary Sweep required by the active skills. Push only the terminal main checkpoint, then publish the matching dispatch ACK.

## Planned File Structure

**Create**
- `CODE/tw_g/g5_foundation.py` — candidate schema, rights/source/PIT state machine, discovery budget, freeze hash, semantic/family helpers, readiness gate.
- `CODE/tw_g/g5_sources.py` — normalized source-route/evidence records and reusable source-family certification glue around existing parsers/acquisition artifacts.
- `CODE/tw_g/g5_materialize.py` — candidate observation normalization, decision-time panel materialization, deterministic replay manifest/hash construction.
- `CODE/tw_g/g5_screen.py` — frozen low-cost chronological screening; no SafetyScore model fitting.
- `CODE/tw_g/run_job56_g5_information_foundation.py` — JOB56 stage orchestration and compact artifact emission.
- `CODE/tw_g/tests/test_g5_foundation.py`
- `CODE/tw_g/tests/test_g5_sources.py`
- `CODE/tw_g/tests/test_g5_materialize.py`
- `CODE/tw_g/tests/test_g5_screen.py`
- `DATA/derived/tw_g_job1/g5_information_foundation_20260913/` — accepted 2017–2025 normalized observations, decision panels, manifests, and hashes.
- `RESULTS/JOB56_G5_INFORMATION_CANDIDATE_LEDGER_20260913.json`
- `RESULTS/JOB56_STAGE0_G5_INFORMATION_FREEZE_20260913.json`
- `RESULTS/JOB56_STAGE1_G5_SOURCE_EVIDENCE_20260913.json`
- `RESULTS/JOB56_STAGE2_G5_PIT_MATERIALIZATION_20260913.json`
- `RESULTS/JOB56_STAGE3_G5_SEMANTIC_DEDUP_20260913.json`
- `RESULTS/JOB56_STAGE4_G5_SCREENING_20260913.json`
- `RESULTS/JOB56_STAGE5_G5_FAMILY_FREEZE_20260913.json`
- `RESULTS/JOB56_G5_INFORMATION_FOUNDATION_20260913.md`

**Modify only when evidence is accepted and durable**
- `DATA/DATA_CATALOG.md` — add accepted G5 foundation data roles/timing/status.
- `DATA/SOURCE_MANIFEST.md` — add accepted raw/source identities, hashes, provenance and limitations.
- `CENTRAL/CURRENT_STATUS.md` — terminal JOB56 truth and first Next Gate.

**Must remain unchanged**
- `CODE/tw_g/engine.py`
- current TW-G3 canonical formulas, weights, thresholds, model behavior
- Job2/allocation/sizing/NAV/performance modules

---

### Task 1: Foundation Contract, Candidate State, and Readiness Gate

**Files:**
- Create: `CODE/tw_g/g5_foundation.py`
- Create: `CODE/tw_g/tests/test_g5_foundation.py`

**Interfaces:**
- Consumes: dictionaries representing candidate concepts and evidence metadata.
- Produces: `CandidateState`, `validate_candidate_row(row)`, `freeze_inventory(rows)`, `canonical_inventory_hash(rows)`, `assign_family(rows)`, `readiness_summary(rows)`.

- [ ] **Step 1: Write the failing contract tests**

```python
from CODE.tw_g.g5_foundation import freeze_inventory, readiness_summary, validate_candidate_row


def test_freeze_rejects_more_than_24_new_discoveries():
    rows = [
        {"candidate_id": f"NEW{i:02d}", "origin": "NEW_DISCOVERY", "family": "macro_leading", "access_class": "PUBLIC_FREE"}
        for i in range(25)
    ]
    with pytest.raises(ValueError, match="new discovery budget exceeded"):
        freeze_inventory(rows)


def test_freeze_rejects_more_than_four_new_discoveries_in_one_family():
    rows = [
        {"candidate_id": f"NEW{i}", "origin": "NEW_DISCOVERY", "family": "credit_liquidity", "access_class": "PUBLIC_FREE"}
        for i in range(5)
    ]
    with pytest.raises(ValueError, match="per-family new discovery budget exceeded"):
        freeze_inventory(rows)


def test_paid_route_is_ineligible():
    row = {
        "candidate_id": "X",
        "origin": "NEW_DISCOVERY",
        "family": "tail_risk",
        "access_class": "PAID_COMMERCIAL",
        "uses_2026": False,
    }
    with pytest.raises(ValueError, match="paid commercial data"):
        validate_candidate_row(row)


def test_readiness_requires_eight_features_four_families_and_no_family_majority():
    rows = []
    for i, family in enumerate(["credit", "credit", "internals", "internals", "positioning", "positioning", "macro", "macro"]):
        rows.append({"candidate_id": f"C{i}", "family": family, "screen_status": "SCREEN_PASS", "replay_status": "DETERMINISTIC", "pit_status": "CERTIFIED", "uses_2026": False})
    result = readiness_summary(rows)
    assert result["ready"] is True
```

- [ ] **Step 2: Run focused tests and verify failure**

Run:
```bash
pytest CODE/tw_g/tests/test_g5_foundation.py -q
```
Expected: import/function failures because `g5_foundation.py` does not exist yet.

- [ ] **Step 3: Implement the minimal contract**

Use explicit enums/constants, not free-form status strings scattered across the runner:

```python
ACCESS_CLASSES = {"PUBLIC_FREE", "FREE_APPLICATION", "USER_SUPPLIED_FREE"}
PIT_TERMINAL = {"CERTIFIED", "HARD_BLOCKED", "NEED_USER"}
SCREEN_TERMINAL = {"SCREEN_PASS", "SCREEN_WEAK", "SCREEN_UNSTABLE", "REJECTED_REDUNDANT", "HARD_BLOCKED", "NEED_USER"}
NEW_DISCOVERY_LIMIT = 24
NEW_DISCOVERY_PER_FAMILY_LIMIT = 4
MIN_RETAINED_FEATURES = 8
MIN_RETAINED_FAMILIES = 4
MAX_FAMILY_SHARE = 0.50
```

`freeze_inventory()` must enforce unique stable IDs, allowed access classes, no 2026 flag, the two new-discovery budgets, and deterministic sorting before hashing. `readiness_summary()` returns counts, family shares, blockers, and `ready` based only on certified deterministic `SCREEN_PASS` rows.

- [ ] **Step 4: Run the focused tests and verify pass**

Run:
```bash
pytest CODE/tw_g/tests/test_g5_foundation.py -q
```
Expected: PASS.

- [ ] **Step 5: Commit the contract unit**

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
- Produce/update working state: `RESULTS/JOB56_G5_INFORMATION_CANDIDATE_LEDGER_20260913.json`

**Interfaces:**
- Consumes exact evidence pointers from current TW-G3 integrity/source manifests and `RESULTS/JOB55_G5_SOURCE_PIT_CLOSURE_LEDGER_20260913.json`.
- Produces a frozen candidate inventory hash before any future-downside labels are opened for screening.

- [ ] **Step 1: Add a test proving labels cannot be loaded before freeze**

```python
def test_stage0_freeze_precedes_label_access(tmp_path):
    runner = Job56Runner(tmp_path)
    with pytest.raises(RuntimeError, match="inventory must be frozen"):
        runner.load_screening_labels()
```

- [ ] **Step 2: Run test and confirm failure**

```bash
pytest CODE/tw_g/tests/test_g5_foundation.py -q
```
Expected: FAIL because `Job56Runner` / freeze ordering does not yet exist.

- [ ] **Step 3: Implement Stage 0 orchestration**

The runner must:
1. consume the dispatch ingress first and relocate/canonicalize the approved design/plan according to `CENTRAL/WORKSPACE_POLICY.md`; no main-side `DATA/Download/` dependency may remain;
2. seed candidate concepts from the current TW-G3 audited information inventory plus exact JOB54/JOB55 concepts;
3. add only genuinely new free-only concepts discovered before any label/outcome inspection, under the 24 total / 4 per provisional-family budget;
4. classify origin as `TWG3_REQUALIFY`, `JOB54_55`, `NEW_DISCOVERY`, or `USER_SUPPLIED_FREE`;
5. freeze IDs, provisional economic family, economic thesis, candidate direction hypothesis, access class, and source-family route;
6. write one canonical sorted inventory hash and the Stage 0 artifact;
7. only after the freeze hash exists may later stages load TAIEX future-downside labels.

The Stage 0 JSON must include at least:

```json
{
  "task_id": "JOB56-G5-INFORMATION-FOUNDATION-20260913",
  "period": "2017-01-01..2025-12-31",
  "uses_2026": false,
  "new_discovery_limit": 24,
  "new_discovery_per_family_limit": 4,
  "candidate_count": 0,
  "inventory_sha256": "<computed>",
  "label_access_before_freeze": false
}
```

The `candidate_count` and hash are computed from the actual frozen roster; never hand-edit them.

- [ ] **Step 4: Run Stage 0 and focused tests**

```bash
pytest CODE/tw_g/tests/test_g5_foundation.py -q
python -m CODE.tw_g.run_job56_g5_information_foundation --root . --through-stage 0
```
Expected: tests PASS; Stage 0 writes the frozen ledger and inventory artifact; no 2026 row and no future label file is read before freeze.

- [ ] **Step 5: Commit the frozen inventory machinery**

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
- May create accepted raw source folders under: `DATA/raw/tw_g/g5_job56_20260913/<source_family>/`

**Interfaces:**
- Consumes frozen candidate ledger from Stage 0 and existing parsers/evidence in `CODE/tw_g/sources.py`, `CODE/tw_g/run_historical_foundation.py`, `DATA/SOURCE_MANIFEST.md`, and exact JOB55 evidence IDs.
- Produces normalized `SourceEvidence` records keyed by stable `evidence_id`, reused by every consumer candidate.

- [ ] **Step 1: Write rights/source-certification tests**

```python
from CODE.tw_g.g5_sources import certify_source_route


def test_public_free_route_can_proceed():
    result = certify_source_route({"access_class": "PUBLIC_FREE", "source_tier": "A", "provenance_complete": True})
    assert result["eligible"] is True


def test_free_application_route_is_need_user_only_when_bytes_are_not_available():
    result = certify_source_route({"access_class": "FREE_APPLICATION", "source_tier": "A", "provenance_complete": True, "local_bytes_available": False})
    assert result["terminal_status"] == "NEED_USER"


def test_paid_commercial_route_is_rejected_even_if_complete():
    with pytest.raises(ValueError, match="paid"):
        certify_source_route({"access_class": "PAID_COMMERCIAL", "source_tier": "A", "provenance_complete": True})
```

- [ ] **Step 2: Run focused source tests and verify failure**

```bash
pytest CODE/tw_g/tests/test_g5_sources.py -q
```
Expected: import/function failure.

- [ ] **Step 3: Implement batched source evidence handling**

`g5_sources.py` must define a normalized evidence record containing:

```python
{
    "evidence_id": str,
    "source_family": str,
    "source_id": str,
    "source_tier": str,
    "access_class": str,
    "source_reference": str,
    "upstream_identity": str,
    "retrieved_at": str,
    "raw_paths": list[str],
    "raw_sha256": list[str],
    "coverage_start": str | None,
    "coverage_end": str | None,
    "release_vintage_rule": str,
    "rights_note": str,
    "terminal_status": str,
    "reason": str,
}
```

Reuse existing official parsers/caches whenever semantics match. Do not clone large parsing logic out of `sources.py`. For source families shared by several candidates, acquire/certify once and fan out the same `evidence_id` to all consumers.

For `FREE_APPLICATION` / user-supplied routes, do not fabricate bytes or claim coverage. If the source is not locally available during execution, mark affected candidates `NEED_USER` with exact reopen condition. Paid-only routes become `HARD_BLOCKED` under the approved free-only policy.

- [ ] **Step 4: Run Stage 1 and focused tests**

```bash
pytest CODE/tw_g/tests/test_g5_sources.py CODE/tw_g/tests/test_g5_foundation.py -q
python -m CODE.tw_g.run_job56_g5_information_foundation --root . --through-stage 1
```
Expected: PASS; every source-family route has a reusable evidence ID; no purchase, anti-bot bypass, credentialed paid route, or 2026 retrieval is used.

- [ ] **Step 5: Commit source certification work**

```bash
git add CODE/tw_g/g5_sources.py CODE/tw_g/tests/test_g5_sources.py CODE/tw_g/run_job56_g5_information_foundation.py RESULTS/JOB56_STAGE1_G5_SOURCE_EVIDENCE_20260913.json RESULTS/JOB56_G5_INFORMATION_CANDIDATE_LEDGER_20260913.json DATA/raw/tw_g/g5_job56_20260913
git commit -m "research: certify JOB56 free G5 source families"
```

If no accepted raw files were created, omit `DATA/raw/tw_g/g5_job56_20260913` from `git add`; do not create an empty directory just to satisfy the plan.

---

### Task 4: PIT Materialization and Deterministic Replay

**Files:**
- Create: `CODE/tw_g/g5_materialize.py`
- Create: `CODE/tw_g/tests/test_g5_materialize.py`
- Modify: `CODE/tw_g/run_job56_g5_information_foundation.py`
- Produce: `DATA/derived/tw_g_job1/g5_information_foundation_20260913/`
- Produce: `RESULTS/JOB56_STAGE2_G5_PIT_MATERIALIZATION_20260913.json`

**Interfaces:**
- Consumes source-certified observations with documented `observation_date`, `available_at`, value, source/evidence IDs and revision treatment.
- Reuses `CODE.tw_g.pit.asof_decision_panel` and `canonical_frame_sha256`.
- Produces deterministic per-candidate decision-time panels and one combined manifest with replay hashes.

- [ ] **Step 1: Write fail-closed PIT and replay tests**

```python
from CODE.tw_g.g5_materialize import materialize_candidate_panel


def test_observation_cannot_be_used_before_available_at():
    obs = pd.DataFrame({
        "candidate_id": ["X"],
        "sensor_id": ["X"],
        "observation_date": ["2024-01-02"],
        "available_at": ["2024-01-03T17:00:00+08:00"],
        "value": [1.0],
    })
    panel = materialize_candidate_panel(obs, ["2024-01-03", "2024-01-04"])
    assert pd.isna(panel.loc[panel.decision_date.eq(pd.Timestamp("2024-01-03")), "value"]).all()
    assert panel.loc[panel.decision_date.eq(pd.Timestamp("2024-01-04")), "value"].iloc[0] == 1.0


def test_2026_is_rejected():
    obs = pd.DataFrame({"candidate_id": ["X"], "sensor_id": ["X"], "available_at": ["2026-01-01T00:00:00+08:00"], "value": [1.0]})
    with pytest.raises(ValueError, match="2026"):
        materialize_candidate_panel(obs, ["2025-12-31"])
```

- [ ] **Step 2: Run materialization tests and confirm failure**

```bash
pytest CODE/tw_g/tests/test_g5_materialize.py -q
```
Expected: import/function failure.

- [ ] **Step 3: Implement deterministic materialization**

Normalize all source-specific frames to a common long schema:

```text
candidate_id, observation_date, publication_time, available_at,
value, source_id, evidence_id, vintage_id, units
```

Rules:
- reject any source or decision row dated 2026-01-01 or later;
- use documented `available_at`, never observation date, for decision joins;
- unresolved vintage/available-at rows remain unavailable/NA rather than guessed;
- preserve raw source/evidence IDs in derived panels;
- use the 2017–2025 Taiwan decision calendar already established in the TW-G foundation;
- write per-candidate panel hashes and a combined deterministic manifest;
- run replay twice in the focused check and require equal canonical hashes.

- [ ] **Step 4: Run Stage 2 and deterministic replay check**

```bash
pytest CODE/tw_g/tests/test_g5_materialize.py CODE/tw_g/tests/test_g5_sources.py -q
python -m CODE.tw_g.run_job56_g5_information_foundation --root . --through-stage 2
python -m CODE.tw_g.run_job56_g5_information_foundation --root . --through-stage 2 --verify-replay
```
Expected: PASS; every materially retained candidate is either deterministic/PIT-certified or terminal `HARD_BLOCKED`/`NEED_USER`; replay hashes are stable; no 2026 date exists.

- [ ] **Step 5: Commit materialization**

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
- Consumes only PIT-certified/materialized candidates and their economic theses/crosswalks.
- Produces a nonredundant set with final pre-screen economic-family IDs and explicit duplicate/relabel evidence.

- [ ] **Step 1: Add semantic-duplicate tests**

```python
from CODE.tw_g.g5_foundation import deduplicate_semantics


def test_exact_semantic_relabel_does_not_get_two_votes():
    rows = [
        {"candidate_id": "A", "semantic_key": "foreign_flow_ratio_20d", "source_id": "S1"},
        {"candidate_id": "B", "semantic_key": "foreign_flow_ratio_20d", "source_id": "S2"},
    ]
    kept, rejected = deduplicate_semantics(rows)
    assert len(kept) == 1
    assert rejected[0]["status"] == "REJECTED_REDUNDANT"
```

- [ ] **Step 2: Run test and confirm failure**

```bash
pytest CODE/tw_g/tests/test_g5_foundation.py -q
```
Expected: FAIL because semantic deduplication is not implemented.

- [ ] **Step 3: Implement deterministic semantic/family rules**

Use the economic phenomenon as the primary key, not source name. Record:
- `semantic_key`;
- crosswalk to TW-G3 / JOB54 / JOB55 where applicable;
- `family`;
- duplicate/relabel group;
- retained representative rationale based on source/PIT quality first, not predictive outcome;
- `REJECTED_REDUNDANT` for duplicates before any predictive screening.

Do not infer duplicate status from downstream correlation alone. Correlation may flag a review cluster, but semantic identity/source meaning decides whether two variables are duplicates.

- [ ] **Step 4: Run Stage 3 and tests**

```bash
pytest CODE/tw_g/tests/test_g5_foundation.py -q
python -m CODE.tw_g.run_job56_g5_information_foundation --root . --through-stage 3
```
Expected: PASS; duplicate/relabel candidates cannot independently reach screening; all retained candidates have an interpretable economic family.

- [ ] **Step 5: Commit dedup/family rebuild**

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
- Consumes the Stage 3 retained deterministic decision panels plus the already-frozen official TAIEX close label panel at `DATA/derived/tw_g_job48/taiex_close_2017_2025.csv`.
- Reuses `build_forward_labels(..., horizons=(20, 60, 120))` and `spearman_correlation`.
- Produces per-fold/per-candidate screening metrics and a frozen retained family roster. It does not produce a SafetyScore model.

- [ ] **Step 1: Write anti-leakage and screening tests**

```python
from CODE.tw_g.g5_screen import screen_candidate


def test_screening_fit_uses_prior_years_only():
    frame = synthetic_candidate_frame_2017_2021()
    result = screen_candidate(frame, test_year=2021)
    assert result["train_end"] == "2020-12-31"
    assert result["test_year"] == 2021


def test_screening_never_returns_model_or_safety_score():
    result = screen_candidate(synthetic_candidate_frame_2017_2021(), test_year=2021)
    assert "model" not in result
    assert "safety_score" not in result
```

- [ ] **Step 2: Run screening tests and confirm failure**

```bash
pytest CODE/tw_g/tests/test_g5_screen.py -q
```
Expected: import/function failure.

- [ ] **Step 3: Implement the frozen screening protocol**

After Stage 0 freeze, construct labels from TAIEX closes for horizons `(20, 60, 120)`. Screening is expanding chronological OOS for test years 2020–2025. Every fold fits normalization/transform parameters only on dates before the test year.

Permitted transform roster is frozen and small:
- raw/level;
- trailing `delta_5`;
- trailing `delta_20`;
- robust training-only standardization;
- training-only percentile/rank transform when meaningful for the series.

No open-ended transform generation is allowed after outcomes are seen.

Per candidate/fold, record:
- Spearman association with future max drawdown at 20/60/120 days;
- tail-risk lift or discrimination for realized drawdown `>=10%`, `>=15%`, `>=20%` where the fold has positive examples;
- expected-risk direction/sign consistency;
- missingness/coverage;
- source-delay perturbation result using a conservative one-session extra delay;
- single-year/event concentration.

Final screening status is deterministic:
- `SCREEN_PASS`: information is directionally coherent in the predeclared risk direction, has usable evidence across at least two horizons or one horizon plus tail-risk discrimination, is not dependent on one single test year/event, and survives the one-session source-delay check without sign inversion;
- `SCREEN_WEAK`: evidence exists but fails breadth/strength requirements;
- `SCREEN_UNSTABLE`: direction materially flips across chronological folds or result is dominated by one event/year.

Do not set numeric correlation cutoffs by inspecting candidate maxima. Stage 4 must publish the observed metrics and apply the above structural gates; JOB57 later owns model-level quantitative hard floors.

- [ ] **Step 4: Run screening and final readiness calculation**

```bash
pytest CODE/tw_g/tests/test_g5_screen.py CODE/tw_g/tests/test_g5_foundation.py -q
python -m CODE.tw_g.run_job56_g5_information_foundation --root . --through-stage 5
```
Expected: PASS. `readiness_summary()` evaluates only `SCREEN_PASS + CERTIFIED + DETERMINISTIC` candidates.

The foundation is `READY` only when all are true:
- at least 8 retained nonredundant screened features;
- at least 4 economic families represented;
- no single family exceeds 50% of retained features;
- every retained feature has deterministic 2017–2025 replay and causal `available_at` semantics;
- no retained feature uses 2026 or paid commercial data.

Otherwise the terminal recommendation is `G5_INFORMATION_FOUNDATION_INSUFFICIENT`. Do not loosen the readiness gate after seeing the result.

- [ ] **Step 5: Commit screening/family freeze**

```bash
git add CODE/tw_g/g5_screen.py CODE/tw_g/tests/test_g5_screen.py CODE/tw_g/run_job56_g5_information_foundation.py RESULTS/JOB56_STAGE4_G5_SCREENING_20260913.json RESULTS/JOB56_STAGE5_G5_FAMILY_FREEZE_20260913.json RESULTS/JOB56_G5_INFORMATION_CANDIDATE_LEDGER_20260913.json
git commit -m "research: screen and freeze G5 information families"
```

---

### Task 7: Terminal Synthesis, Authority Updates, and Verification

**Files:**
- Modify: `DATA/DATA_CATALOG.md` only for accepted durable G5 data.
- Modify: `DATA/SOURCE_MANIFEST.md` only for accepted durable G5 source evidence.
- Modify: `CENTRAL/CURRENT_STATUS.md`
- Create: `RESULTS/JOB56_G5_INFORMATION_FOUNDATION_20260913.md`
- Finalize: `RESULTS/JOB56_G5_INFORMATION_CANDIDATE_LEDGER_20260913.json`

**Interfaces:**
- Consumes Stage 0–5 artifacts and hashes.
- Produces exactly one terminal recommendation: `G5_INFORMATION_FOUNDATION_READY` or `G5_INFORMATION_FOUNDATION_INSUFFICIENT`.

- [ ] **Step 1: Add terminal invariant tests**

Add a focused test that loads final artifacts and asserts:

```python
assert result["recommendation"] in {"G5_INFORMATION_FOUNDATION_READY", "G5_INFORMATION_FOUNDATION_INSUFFICIENT"}
assert result["uses_2026"] is False
assert result["g5_model_fit"] is False
assert result["g5_model_promoted"] is False
assert all(row["access_class"] != "PAID_COMMERCIAL" for row in retained_rows)
```

If recommendation is READY, additionally assert the 8-feature / 4-family / <=50%-share gate from Task 6.

- [ ] **Step 2: Run all TW-G focused tests before terminal docs**

```bash
pytest CODE/tw_g/tests/test_g5_foundation.py CODE/tw_g/tests/test_g5_sources.py CODE/tw_g/tests/test_g5_materialize.py CODE/tw_g/tests/test_g5_screen.py CODE/tw_g/tests/test_g_information.py CODE/tw_g/tests/test_g4_research.py CODE/tw_g/tests/test_g4_safety.py CODE/tw_g/tests/test_red_event_registry.py -q
```
Expected: PASS.

- [ ] **Step 3: Write the terminal result and authority deltas**

`RESULTS/JOB56_G5_INFORMATION_FOUNDATION_20260913.md` must state:
- task/completion status;
- exact terminal recommendation;
- frozen inventory hash and final ledger hash;
- certified/materialized/screen-pass counts by economic family;
- unresolved `NEED_USER` routes and whether they are material to readiness;
- explicit confirmation: no G5 model fit, no promotion, no PnL/Job2, no paid data, no 2026;
- if READY: first Next Gate is JOB57 Safety Engine Tournament plan/dispatch, still requiring the normal cross-job user gate;
- if INSUFFICIENT: exact insufficiency and reopen condition; do not auto-start JOB57.

Update `DATA/DATA_CATALOG.md` and `DATA/SOURCE_MANIFEST.md` only with accepted durable evidence. Do not add provisional/failed routes as if certified. Update `CENTRAL/CURRENT_STATUS.md` so its first Next Gate matches the terminal recommendation and token `JOB56`.

- [ ] **Step 4: Run terminal verification**

Run:
```bash
pytest CODE/tw_g/tests -q
pytest tests/test_dispatch_content_compliance.py tests/test_dispatch_running_lock.py tests/test_gpt_dispatch_write_scope.py -q
```
Then run the repository-required rule audit, workspace hygiene, and Temporary Sweep procedures from the declared skills. Verify:
- main contains no `DATA/Download/` files;
- consumed ingress has no surviving canonical dependency;
- `CODE/tw_g/engine.py` hash is unchanged from JOB56 start;
- 2026 remains sealed;
- no G5 model fit/promotion artifact exists;
- stage artifacts reference central ledger/evidence hashes instead of duplicating mutable state.

- [ ] **Step 5: Create the terminal checkpoint**

```bash
git add CODE/tw_g DATA/derived/tw_g_job1/g5_information_foundation_20260913 RESULTS/JOB56_* DATA/DATA_CATALOG.md DATA/SOURCE_MANIFEST.md CENTRAL/CURRENT_STATUS.md
git commit -m "JOB56 close G5 information foundation"
git status --short
```
Expected: task-owned changes committed and workspace clean or only explicitly permitted ignored/runtime files remain.

Push the terminal main checkpoint only after verification. Then publish the matching `gpt-dispatch` terminal ACK with lifecycle `COMPLETE`, `BLOCKED`, or `FAILED` and sync token `JOB56`; terminal ACK must remove the consumed JOB56 design/plan ingress copies according to the Download-ingress contract.

## Terminal Acceptance Checklist

JOB56 is complete only if all applicable items are true:

- [ ] Candidate inventory was frozen before predictive label inspection.
- [ ] New discovery budget stayed at <=24 total and <=4 per provisional economic family.
- [ ] No failed candidate was replaced after predictive/source outcome inspection.
- [ ] All retained inputs are free-only and auditable; paid commercial routes are excluded.
- [ ] All retained inputs have source identity, PIT/vintage treatment, causal `available_at`, deterministic replay, and no 2026 data.
- [ ] Semantic duplicates/relabels cannot receive multiple votes.
- [ ] Low-cost screening is chronological and does not fit a SafetyScore/G5 model.
- [ ] Final retained foundation satisfies READY gate, or the task explicitly returns INSUFFICIENT without weakening it.
- [ ] TW-G3 canonical engine/formulas/weights/thresholds are unchanged.
- [ ] No Job2/PnL/NAV/allocation/sizing/Profit_Sum evidence influenced selection.
- [ ] `DATA/DATA_CATALOG.md`, `DATA/SOURCE_MANIFEST.md`, `CENTRAL/CURRENT_STATUS.md`, final ledger, and terminal result agree.
- [ ] Focused tests, terminal audit, workspace hygiene, and Temporary Sweep pass or precise blockers are recorded.

## Allowed Terminal Recommendation

Exactly one:
- `G5_INFORMATION_FOUNDATION_READY`
- `G5_INFORMATION_FOUNDATION_INSUFFICIENT`

## Job Lifecycle Completion Strings

Exactly one:
- `JOB56_G5_INFORMATION_FOUNDATION_COMPLETE`
- `JOB56_G5_INFORMATION_FOUNDATION_BLOCKED`
- `JOB56_G5_INFORMATION_FOUNDATION_FAILED`
