# Project-wide Forward PIT & Historical Reconstruction Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Establish one project-wide data-trust policy, inventory every currently effective canonical data dependency including all 69 G sensors, prove which free sources are prospectively PIT-certifiable from 2026 onward, and only then classify which 2017–2025 histories may be accepted as verified reconstruction.

**Architecture:** Keep project-wide data truth under `DATA/` and reusable validation logic under `CODE/research/`. A curated dependency manifest records model/data semantics; a source registry records prospective evidence and blockers; validators enforce status transitions and anti-leakage invariants; model-specific contracts consume the project-wide verdict rather than inventing separate standards. Historical relaxation is a second-stage decision and cannot run until forward certification passes.

**Tech Stack:** Python 3, `pytest`, CSV/JSON/Markdown manifests, existing repository governance scripts/skills, official/free source endpoints or downloadable artifacts only.

**Spec:** `TEMPORARY/superpowers/specs/2026-09-14-project-wide-forward-pit-historical-reconstruction-design.md` on `gpt-dispatch`.

## Global Constraints

- Free-only policy. Do not purchase, subscribe, request paid quotes, accept paid-service terms, or use paid-only data as a formal route.
- The sealed 2026 strategy holdout remains sealed. Source/provenance/schema evidence may be inspected; 2026 strategy outcomes must not be inspected or used for selection/tuning.
- All 69 G sensors must appear individually in the audit even if current F1 does not consume them.
- Audit all currently effective/frozen canonical indicators and dependencies across Monster50, Rapid20, G, Crash/Recovery, execution/accounting, and official evaluation/benchmarking. Do not expand scope merely because a future ROADMAP idea exists.
- Historical relaxation is permitted only after the corresponding dependency reaches `FORWARD_PIT_CERTIFIABLE`.
- `FORWARD_PIT_CAPABLE_PENDING_EVIDENCE` cannot unlock historical relaxation or current formal model use.
- Forward-certified + historical-fail dependencies are `FORWARD_ONLY_SHADOW` and may only accumulate prospective evidence for a future model/version.
- Historical data that passes the relaxed gate is `HISTORICAL_VERIFIED_RECONSTRUCTION`, never retroactively `PIT_CERTIFIED`.
- Low-revision-risk daily close-derived data may use a conservative rule such as `day t close -> earliest usable at t+1` when exact historical publication timestamps cannot be reconstructed.
- Do not infer corporate-action entitlement terms, historical universe/industry state, or missing source truth from downstream performance.
- Future labels/outcomes, MFE/MAE, realized PnL, or censor flags must not leak into decision-time inputs or parameter selection.
- Use existing backup, data, research, rule-audit, and workspace-hygiene skills as applicable. Validate every required skill path before execution.
- Canonical authority changes are written on `main`; GPT control-plane material remains confined to gpt-dispatch-owned paths.

---

### Task 1: Snapshot affected authority and install the project-wide data-trust contract

**Files:**
- Create: `DATA/PROJECT_DATA_TRUST_POLICY.md`
- Modify: `DATA/DATA_CATALOG.md`
- Modify: `DATA/SOURCE_MANIFEST.md`
- Modify: `CENTRAL/SPEC.md`
- Modify: `MODEL/MODULE_CONTRACTS.md`
- Create through backup workflow: `HISTORY/backup/<execution-timestamp>-project-wide-forward-pit-audit/BACKUP_MANIFEST.md`
- Test: `tests/test_project_data_trust_policy.py`

**Interfaces:**
- Consumes: approved design spec and current timing/PIT authority in `DATA/DATA_CATALOG.md`.
- Produces: one canonical project-wide source-tier policy used by all later tasks.

- [ ] **Step 1: Run backup before authority edits**

Use the repository backup skill to copy every existing file listed above into one timestamped backup directory while preserving relative paths. Record purpose, change scope, path mapping, original hashes, and the entry in `HISTORY/backup/backup_history.md`.

- [ ] **Step 2: Write the failing policy-contract test**

Create `tests/test_project_data_trust_policy.py`:

```python
from pathlib import Path

POLICY = Path("DATA/PROJECT_DATA_TRUST_POLICY.md")


def test_policy_defines_required_forward_states():
    text = POLICY.read_text(encoding="utf-8")
    required = {
        "FORWARD_PIT_CERTIFIABLE",
        "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE",
        "FORWARD_PIT_NOT_CAPABLE",
        "PAID_ONLY_OR_EXTERNAL_DEPENDENCY",
        "NOT_REQUIRED",
    }
    assert required <= set(text.replace("`", "").split())


def test_policy_requires_certification_before_historical_relaxation():
    text = POLICY.read_text(encoding="utf-8")
    assert "HISTORICAL_VERIFIED_RECONSTRUCTION" in text
    assert "FORWARD_ONLY_SHADOW" in text
    assert "Only FORWARD_PIT_CERTIFIABLE" in text


def test_policy_preserves_free_only_and_2026_outcome_seal():
    text = POLICY.read_text(encoding="utf-8").lower()
    assert "free-only" in text
    assert "2026 strategy outcomes" in text
    assert "must not" in text
```

- [ ] **Step 3: Run the test and verify red state**

```bash
pytest tests/test_project_data_trust_policy.py -q
```

Expected: FAIL because `DATA/PROJECT_DATA_TRUST_POLICY.md` does not exist.

- [ ] **Step 4: Write `DATA/PROJECT_DATA_TRUST_POLICY.md`**

The file must define:

- roles `DECISION_TIME`, `EXECUTION_ACCOUNTING`, `EVALUATION_ONLY`;
- forward states exactly from the Global Constraints;
- historical states `HISTORICAL_VERIFIED`, `HISTORICAL_VERIFIED_RECONSTRUCTION`, `HISTORICAL_FAIL`, `NOT_APPLICABLE`;
- operational state `FORWARD_ONLY_SHADOW`;
- the exact sentence `Only FORWARD_PIT_CERTIFIABLE may unlock historical relaxation.`;
- prospective evidence requirements: source identity, immutable retained raw artifact, retrieval timestamp, publication/available-at semantics, schema/version, hash, revision/overwrite behavior, missing/outage behavior;
- role-aware timing rules;
- conservative historical timing exception for low-revision-risk daily market data;
- free-only rule, anti-leakage rules, and 2026 outcome seal;
- all-current-dependency scope plus mandatory G69 audit.

- [ ] **Step 5: Synchronize existing authority by reference**

Update `DATA/DATA_CATALOG.md`, `DATA/SOURCE_MANIFEST.md`, `CENTRAL/SPEC.md`, and `MODEL/MODULE_CONTRACTS.md` to name `DATA/PROJECT_DATA_TRUST_POLICY.md` as project-wide source-tier authority. Preserve stricter model/path-specific rules, especially corporate-action fail-closed behavior. Do not duplicate the full policy into each file.

- [ ] **Step 6: Run policy tests**

```bash
pytest tests/test_project_data_trust_policy.py -q
```

Expected: PASS.

- [ ] **Step 7: Commit Task 1**

```bash
git add DATA/PROJECT_DATA_TRUST_POLICY.md DATA/DATA_CATALOG.md DATA/SOURCE_MANIFEST.md CENTRAL/SPEC.md MODEL/MODULE_CONTRACTS.md tests/test_project_data_trust_policy.py HISTORY/backup
git commit -m "gov: add project-wide forward PIT data trust policy"
```

---

### Task 2: Add canonical dependency/source schemas and validation logic

**Files:**
- Create: `DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv`
- Create: `DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv`
- Create: `CODE/research/project_data_audit.py`
- Test: `tests/test_project_data_audit.py`

**Interfaces:**
- Consumes: enums/rules from `DATA/PROJECT_DATA_TRUST_POLICY.md`.
- Produces: validated dependency/source rows and derived operational-state logic.

- [ ] **Step 1: Write failing validator tests**

Create `tests/test_project_data_audit.py` with concrete rows:

```python
import csv
from pathlib import Path
import pytest

from CODE.research.project_data_audit import (
    classify_operational_state,
    load_dependency_manifest,
    load_source_registry,
    validate_dependency_manifest,
    validate_g69,
)

DEPENDENCY_FIELDS = [
    "dependency_id", "module", "component", "name", "role", "is_derived",
    "upstream_dependency_ids", "current_authority_path", "current_use_state",
    "forward_source_ids", "forward_status", "historical_status",
    "semantic_continuity_status", "operational_state", "notes",
]
SOURCE_FIELDS = [
    "source_id", "provider", "product_or_endpoint", "access_class", "frequency",
    "required_fields", "units", "coverage", "publication_semantics", "revision_risk",
    "raw_snapshot_capable", "acquisition_timestamp_capable",
    "published_timestamp_capable", "available_at_rule", "schema_version_evidence",
    "missing_outage_rule", "automation_feasibility", "evidence_path",
    "forward_status", "exact_blocker",
]


def write_csv(path: Path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def source_row():
    return {
        "source_id": "SRC1", "provider": "TWSE", "product_or_endpoint": "free_endpoint",
        "access_class": "FREE_PUBLIC", "frequency": "DAILY", "required_fields": "close",
        "units": "TWD", "coverage": "TW", "publication_semantics": "after_close",
        "revision_risk": "LOW", "raw_snapshot_capable": "YES",
        "acquisition_timestamp_capable": "YES", "published_timestamp_capable": "NO",
        "available_at_rule": "t_close_then_t_plus_1", "schema_version_evidence": "documented",
        "missing_outage_rule": "FAIL_CLOSED", "automation_feasibility": "YES",
        "evidence_path": "DATA/raw/forward_pit/SRC1/sample/source_manifest.json",
        "forward_status": "FORWARD_PIT_CERTIFIABLE", "exact_blocker": "",
    }


def dependency_row():
    return {
        "dependency_id": "DEP1", "module": "Monster50", "component": "Entry",
        "name": "close", "role": "DECISION_TIME", "is_derived": "NO",
        "upstream_dependency_ids": "", "current_authority_path": "MODEL/MODULE_CONTRACTS.md",
        "current_use_state": "CURRENT", "forward_source_ids": "SRC1",
        "forward_status": "FORWARD_PIT_CERTIFIABLE",
        "historical_status": "HISTORICAL_VERIFIED_RECONSTRUCTION",
        "semantic_continuity_status": "CONSERVATIVE_EQUIVALENT",
        "operational_state": "CURRENT_RESEARCH_ELIGIBLE", "notes": "",
    }


def test_forward_certified_historical_fail_maps_to_shadow():
    assert classify_operational_state(
        "FORWARD_PIT_CERTIFIABLE", "HISTORICAL_FAIL"
    ) == "FORWARD_ONLY_SHADOW"


def test_pending_forward_cannot_unlock_historical_reconstruction(tmp_path):
    dep = dependency_row()
    dep["forward_status"] = "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE"
    source = source_row()
    source["forward_status"] = "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE"
    dep_path = tmp_path / "deps.csv"
    src_path = tmp_path / "sources.csv"
    write_csv(dep_path, DEPENDENCY_FIELDS, [dep])
    write_csv(src_path, SOURCE_FIELDS, [source])
    with pytest.raises(ValueError, match="historical relaxation requires FORWARD_PIT_CERTIFIABLE"):
        validate_dependency_manifest(load_dependency_manifest(dep_path), load_source_registry(src_path))


def test_g_manifest_requires_exactly_69_unique_sensor_ids():
    rows = []
    for index in range(68):
        row = dependency_row()
        row["dependency_id"] = f"G_SENSOR_{index + 1:02d}"
        row["module"] = "TW_G"
        row["component"] = "G_SENSOR"
        rows.append(row)
    with pytest.raises(ValueError, match="expected 69 unique G sensors"):
        validate_g69(rows)
```

- [ ] **Step 2: Run targeted tests and verify red state**

```bash
pytest tests/test_project_data_audit.py -q
```

Expected: FAIL because `CODE.research.project_data_audit` does not exist.

- [ ] **Step 3: Implement `CODE/research/project_data_audit.py`**

Implement these public functions:

```python
def load_dependency_manifest(path):
    """Return list[dict[str, str]] from canonical dependency CSV."""


def load_source_registry(path):
    """Return dict[str, dict[str, str]] keyed by source_id."""


def validate_dependency_manifest(rows, sources):
    """Raise ValueError on invalid enums, refs, transitions, or authority paths."""


def classify_operational_state(forward_status, historical_status):
    """Return CURRENT_RESEARCH_ELIGIBLE, FORWARD_ONLY_SHADOW, BLOCKED, or NOT_REQUIRED."""


def validate_g69(rows):
    """Require exactly 69 unique TW_G/G_SENSOR rows."""


def write_derived_matrices(rows, sources, output_dir):
    """Write canonical audit matrices deterministically."""
```

Use exact forward statuses:

```python
FORWARD_STATUSES = {
    "FORWARD_PIT_CERTIFIABLE",
    "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE",
    "FORWARD_PIT_NOT_CAPABLE",
    "PAID_ONLY_OR_EXTERNAL_DEPENDENCY",
    "NOT_REQUIRED",
}
```

Reject duplicate IDs, missing authority paths, unknown dependency/source IDs, illegal historical relaxation, and inconsistent operational-state fields.

- [ ] **Step 4: Create header-only canonical CSVs**

Create `DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv` with the `DEPENDENCY_FIELDS` order above and `DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv` with the `SOURCE_FIELDS` order above. Do not invent classifications before the inventory/evidence tasks.

- [ ] **Step 5: Run tests**

```bash
pytest tests/test_project_data_audit.py -q
```

Expected: PASS.

- [ ] **Step 6: Commit Task 2**

```bash
git add DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv CODE/research/project_data_audit.py tests/test_project_data_audit.py
git commit -m "data: add project-wide dependency audit schema"
```

---

### Task 3: Inventory every currently effective dependency and all G69 sensors

**Files:**
- Modify: `DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv`
- Create: `DATA/derived/project_data_audit/g69_dependency_matrix.csv`
- Create: `DATA/derived/project_data_audit/active_dependency_graph.csv`
- Create: `DATA/derived/project_data_audit/inventory_evidence.md`
- Test: `tests/test_project_data_inventory.py`

**Interfaces:**
- Consumes canonical authority from `CENTRAL/SPEC.md`, `MODEL/MODULE_CONTRACTS.md`, `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml`, `MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json`, `MODEL/Monster50/MONSTER50_CURRENT_DEFINITION.md`, `MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md`, `MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv`, and `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md`.
- Produces a complete current dependency graph. Crash/Recovery ownership is taken from `MODEL/MODULE_CONTRACTS.md` and `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md`; do not invent a separate authority file.

- [ ] **Step 1: Write completeness tests**

Create `tests/test_project_data_inventory.py`:

```python
from pathlib import Path
from CODE.research.project_data_audit import load_dependency_manifest, validate_g69

MANIFEST = Path("DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv")


def rows():
    return load_dependency_manifest(MANIFEST)


def test_g69_inventory_has_69_unique_sensor_rows():
    validate_g69(rows())


def test_every_current_dependency_has_existing_authority_path():
    for row in rows():
        if row["current_use_state"] == "CURRENT":
            assert Path(row["current_authority_path"]).exists(), row["dependency_id"]


def test_every_derived_dependency_has_upstream_ids():
    for row in rows():
        if row["is_derived"] == "YES":
            assert row["upstream_dependency_ids"].strip(), row["dependency_id"]


def test_required_current_module_groups_are_present():
    modules = {row["module"] for row in rows() if row["current_use_state"] == "CURRENT"}
    required = {"Monster50", "Rapid20", "TW_G", "Crash", "Recovery", "Execution", "Evaluation"}
    assert required <= modules
```

- [ ] **Step 2: Run tests and verify they fail against the empty manifest**

```bash
pytest tests/test_project_data_inventory.py -q
```

Expected: FAIL because no dependency rows exist.

- [ ] **Step 3: Build the inventory from canonical authority only**

Populate `DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv` manually from the files listed in Interfaces. Every row must identify its exact authority path and role.

Rules:

- G: enumerate exactly all 69 rows anchored to `MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv`; F1 usage does not exempt any sensor.
- Monster50: include current Universe, Select, Entry, Profit, Exit, corporate-action/accounting, industry/lifecycle/trading-calendar, and actually-used benchmark/evaluation dependencies.
- Rapid20: include the full current challenger chain while `MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md` remains active.
- Crash/Recovery: include only currently frozen/effective inputs justified by `MODEL/MODULE_CONTRACTS.md` and the TW-G historical foundation contract.
- Execution and Evaluation: include the data that changes executable paths/accounting or official comparison.
- Future ROADMAP-only ideas remain out of scope.
- Derived indicators must trace through `upstream_dependency_ids` until reaching raw inputs.

- [ ] **Step 4: Record inventory provenance**

Create `inventory_evidence.md` with a table containing `authority_path`, `blob_or_sha`, `dependency_ids_justified`, and `notes`. If an authority conflict exists, record the conflict and mark the affected dependency blocked; do not choose silently.

- [ ] **Step 5: Generate deterministic inventory outputs**

Add a CLI to `project_data_audit.py` and run:

```bash
python -m CODE.research.project_data_audit --dependencies DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv --sources DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv --output-dir DATA/derived/project_data_audit --inventory-only
```

Expected: exit 0; `active_dependency_graph.csv` and `g69_dependency_matrix.csv` are generated.

- [ ] **Step 6: Run completeness tests**

```bash
pytest tests/test_project_data_inventory.py tests/test_project_data_audit.py -q
```

Expected: PASS with exactly 69 unique G sensor rows.

- [ ] **Step 7: Commit Task 3**

```bash
git add DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv DATA/derived/project_data_audit tests/test_project_data_inventory.py CODE/research/project_data_audit.py
git commit -m "data: inventory active dependencies and all G69 sensors"
```

---

### Task 4: Build prospective PIT evidence capture and validation

**Files:**
- Create: `CODE/research/pit_evidence.py`
- Create: `tests/test_pit_evidence.py`
- Create/populate: `DATA/raw/forward_pit/<source_id>/<capture_id>/raw.*`
- Create/populate: `DATA/raw/forward_pit/<source_id>/<capture_id>/source_manifest.json`
- Modify: `DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv`

**Interfaces:**
- Consumes distinct raw source families referenced by the current dependency manifest.
- Produces immutable evidence bundles and source-level forward status candidates.

- [ ] **Step 1: Write failing evidence tests**

Create `tests/test_pit_evidence.py`:

```python
import json
from pathlib import Path
import pytest

from CODE.research.pit_evidence import assess_forward_evidence, sha256_file, validate_source_manifest


def write_raw_and_manifest(tmp_path: Path, captures: int = 1):
    manifests = []
    for index in range(captures):
        capture = tmp_path / f"capture-{index + 1}"
        capture.mkdir()
        raw = capture / "raw.json"
        raw.write_text('{"value": 1}', encoding="utf-8")
        manifest = {
            "source_id": "SRC1",
            "provider": "TWSE",
            "product_or_endpoint": "free_endpoint",
            "retrieved_at": f"2026-09-{14 + index:02d}T18:00:00+08:00",
            "source_time": f"2026-09-{14 + index:02d}",
            "publication_time": None,
            "available_at_rule": "after_close_then_next_open",
            "schema_version": "v1",
            "raw_file": "raw.json",
            "sha256": sha256_file(raw),
            "revision_observation": "no overwrite observed",
            "license_or_access_class": "FREE_PUBLIC",
            "notes": "test fixture",
        }
        path = capture / "source_manifest.json"
        path.write_text(json.dumps(manifest), encoding="utf-8")
        manifests.append(path)
    return manifests


def test_manifest_requires_retrieved_at_and_hash(tmp_path):
    paths = write_raw_and_manifest(tmp_path)
    data = json.loads(paths[0].read_text(encoding="utf-8"))
    del data["retrieved_at"]
    paths[0].write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="retrieved_at"):
        validate_source_manifest(paths[0])


def test_single_capture_is_not_automatically_certifiable(tmp_path):
    paths = write_raw_and_manifest(tmp_path, captures=1)
    assert assess_forward_evidence(paths, frequency="DAILY") != "FORWARD_PIT_CERTIFIABLE"


def test_paid_access_fails_free_only_policy(tmp_path):
    paths = write_raw_and_manifest(tmp_path)
    data = json.loads(paths[0].read_text(encoding="utf-8"))
    data["license_or_access_class"] = "PAID"
    paths[0].write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="free-only"):
        validate_source_manifest(paths[0])


def test_hash_mismatch_fails_closed(tmp_path):
    paths = write_raw_and_manifest(tmp_path)
    data = json.loads(paths[0].read_text(encoding="utf-8"))
    data["sha256"] = "0" * 64
    paths[0].write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="hash mismatch"):
        validate_source_manifest(paths[0])
```

- [ ] **Step 2: Run tests and verify red state**

```bash
pytest tests/test_pit_evidence.py -q
```

Expected: FAIL because the helper module does not exist.

- [ ] **Step 3: Implement evidence helpers**

Create `CODE/research/pit_evidence.py` with:

```python
def sha256_file(path):
    """Return lowercase SHA-256 hex digest."""


def validate_source_manifest(path):
    """Validate required metadata, free-only access, raw file existence, and hash."""


def assess_forward_evidence(manifest_paths, frequency):
    """Return a forward status using repeated evidence/source-contract rules."""
```

Required `source_manifest.json` fields are exactly those used by the test fixture. A single successful fetch must not by itself yield `FORWARD_PIT_CERTIFIABLE`.

Certification may rely on either:

1. frequency-appropriate repeated retained captures that demonstrate timing/schema/revision behavior; or
2. a documented official source contract proving immutable/versioned publication semantics plus retained live capture confirming the route and schema.

Otherwise return `FORWARD_PIT_CAPABLE_PENDING_EVIDENCE`, `FORWARD_PIT_NOT_CAPABLE`, or `PAID_ONLY_OR_EXTERNAL_DEPENDENCY` as warranted.

- [ ] **Step 4: Probe each distinct source family under free-only policy**

For each source referenced by the dependency inventory:

- prefer official/free provider routes;
- preserve raw response/file bytes in `DATA/raw/forward_pit/<source_id>/<capture_id>/`;
- write `source_manifest.json` with offset-aware retrieval time;
- record publication/available-at semantics and revision/overwrite evidence;
- inspect 2026 source/provenance evidence only, never 2026 strategy outcomes;
- if payment/login/inaccessible anti-bot/missing required fields blocks proof, record the exact blocker instead of substituting an unapproved vendor.

- [ ] **Step 5: Re-observe sources according to frequency**

For daily sources, use multiple trading-session captures and at least one re-fetch of an earlier observation when possible. For monthly/quarterly/event sources, use official version/publication documentation plus available retained live observations. If evidence is not yet sufficient, retain `FORWARD_PIT_CAPABLE_PENDING_EVIDENCE`; do not promote optimistically.

- [ ] **Step 6: Populate the source registry**

Every registry row must contain an evidence path or exact blocker. A paid-only route is not formal under free-only policy unless a separate free route exists and passes independently.

- [ ] **Step 7: Run tests and forward-only validation**

```bash
pytest tests/test_pit_evidence.py tests/test_project_data_audit.py -q
python -m CODE.research.project_data_audit --dependencies DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv --sources DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv --output-dir DATA/derived/project_data_audit --forward-only
```

Expected: tests PASS and CLI exits 0 without performing historical relaxation.

- [ ] **Step 8: Commit Task 4**

```bash
git add CODE/research/pit_evidence.py tests/test_pit_evidence.py DATA/raw/forward_pit DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv
git commit -m "data: capture prospective PIT source evidence"
```

---

### Task 5: Assign forward status to every dependency and all 69 G sensors

**Files:**
- Modify: `DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv`
- Create: `DATA/derived/project_data_audit/forward_pit_eligibility.csv`
- Create: `DATA/derived/project_data_audit/g69_forward_pit_eligibility.csv`
- Create: `DATA/derived/project_data_audit/free_only_blockers.csv`
- Create: `DATA/derived/project_data_audit/prospective_capture_plan.csv`
- Test: `tests/test_forward_pit_classification.py`

**Interfaces:**
- Consumes validated source registry/evidence.
- Produces one forward verdict for every current dependency and every G sensor.

- [ ] **Step 1: Write forward-classification tests**

Create `tests/test_forward_pit_classification.py`:

```python
from pathlib import Path
from CODE.research.project_data_audit import load_dependency_manifest, validate_g69

MANIFEST = Path("DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv")


def current_rows():
    return [row for row in load_dependency_manifest(MANIFEST) if row["current_use_state"] == "CURRENT"]


def test_every_current_dependency_has_forward_status():
    allowed = {
        "FORWARD_PIT_CERTIFIABLE",
        "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE",
        "FORWARD_PIT_NOT_CAPABLE",
        "PAID_ONLY_OR_EXTERNAL_DEPENDENCY",
        "NOT_REQUIRED",
    }
    for row in current_rows():
        assert row["forward_status"] in allowed, row["dependency_id"]


def test_every_g69_sensor_has_forward_status():
    validate_g69(current_rows())
    for row in current_rows():
        if row["module"] == "TW_G" and row["component"] == "G_SENSOR":
            assert row["forward_status"].strip(), row["dependency_id"]


def test_paid_only_dependency_is_not_current_research_eligible():
    for row in current_rows():
        if row["forward_status"] == "PAID_ONLY_OR_EXTERNAL_DEPENDENCY":
            assert row["operational_state"] == "BLOCKED"


def test_pending_dependency_is_not_current_research_eligible():
    for row in current_rows():
        if row["forward_status"] == "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE":
            assert row["operational_state"] == "BLOCKED"
```

- [ ] **Step 2: Propagate source status through derived lineage**

A derived decision-time indicator is forward-certifiable only when all required upstream raw inputs are certifiable and the transformation obeys timing rules. Evaluation-only rows are role-classified and must not mechanically block decision-time use unless they are actually required upstream.

- [ ] **Step 3: Generate forward matrices**

```bash
python -m CODE.research.project_data_audit --dependencies DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv --sources DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv --output-dir DATA/derived/project_data_audit --forward-only
```

The command must produce:

- `forward_pit_eligibility.csv`: one row per current dependency;
- `g69_forward_pit_eligibility.csv`: exactly 69 unique G sensor rows;
- `free_only_blockers.csv`: every blocked/paid-only route with exact reason;
- `prospective_capture_plan.csv`: every certifiable or pending source with capture cadence and remaining evidence requirement.

- [ ] **Step 4: Run classification tests**

```bash
pytest tests/test_forward_pit_classification.py tests/test_project_data_audit.py tests/test_project_data_inventory.py -q
```

Expected: PASS.

- [ ] **Step 5: Commit Task 5**

```bash
git add DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv DATA/derived/project_data_audit tests/test_forward_pit_classification.py
git commit -m "data: classify project-wide forward PIT capability"
```

---

### Task 6: Evaluate historical reconstruction only after forward certification

**Files:**
- Modify: `DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv`
- Create: `DATA/derived/project_data_audit/historical_reconstruction_eligibility.csv`
- Create: `DATA/derived/project_data_audit/semantic_continuity.csv`
- Create: `DATA/derived/project_data_audit/historical_censoring_and_gaps.csv`
- Test: `tests/test_historical_reconstruction_gate.py`

**Interfaces:**
- Consumes Task 5 forward verdicts plus historical catalog/manifests already retained by the repo.
- Produces historical status and final operational state without relabeling reconstruction as PIT-certified.

- [ ] **Step 1: Write historical-gate tests**

Create `tests/test_historical_reconstruction_gate.py`:

```python
from pathlib import Path
from CODE.research.project_data_audit import load_dependency_manifest

MANIFEST = Path("DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv")


def rows():
    return load_dependency_manifest(MANIFEST)


def test_reconstructed_history_only_exists_after_forward_certification():
    for row in rows():
        if row["historical_status"] == "HISTORICAL_VERIFIED_RECONSTRUCTION":
            assert row["forward_status"] == "FORWARD_PIT_CERTIFIABLE", row["dependency_id"]


def test_forward_certified_historical_fail_is_shadow_only():
    for row in rows():
        if row["forward_status"] == "FORWARD_PIT_CERTIFIABLE" and row["historical_status"] == "HISTORICAL_FAIL":
            assert row["operational_state"] == "FORWARD_ONLY_SHADOW", row["dependency_id"]


def test_reconstruction_is_never_labeled_pit_certified():
    for row in rows():
        if row["historical_status"] == "HISTORICAL_VERIFIED_RECONSTRUCTION":
            assert "PIT_CERTIFIED" not in row["historical_status"]


def test_semantic_continuity_is_explicit_for_reconstructed_history():
    allowed = {"EXACT", "CONSERVATIVE_EQUIVALENT"}
    for row in rows():
        if row["historical_status"] == "HISTORICAL_VERIFIED_RECONSTRUCTION":
            assert row["semantic_continuity_status"] in allowed, row["dependency_id"]
```

- [ ] **Step 2: Audit historical evidence only for `FORWARD_PIT_CERTIFIABLE` dependencies**

Check independently verifiable source family, period/universe coverage, schema/units, deterministic replay, retained hash, future-field isolation, timing assumption, semantic mapping, revision risk, and known missing/censored rows.

Stop historical archaeology for forward-failed or paid-only dependencies unless required to explain a result already present in canonical evidence.

- [ ] **Step 3: Apply role/risk-specific historical rules**

- Low-revision daily close-derived data may use `t close -> t+1 earliest usable` when exact historical publication time is unavailable and semantics match.
- Corporate-action terms, historical listing/industry membership, and other high-semantic-risk fields remain fail-closed where missing.
- Missing entitlement terms must not be inferred.
- Record censor counts and concentration explicitly.

- [ ] **Step 4: Generate historical matrices**

Use semantic statuses `EXACT`, `CONSERVATIVE_EQUIVALENT`, or `FAIL`. Every `CONSERVATIVE_EQUIVALENT` row must record the exact conservative rule in notes/evidence.

Run:

```bash
python -m CODE.research.project_data_audit --dependencies DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv --sources DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv --output-dir DATA/derived/project_data_audit --full
```

Expected: exit 0 and generation of all three historical matrices.

- [ ] **Step 5: Run historical tests**

```bash
pytest tests/test_historical_reconstruction_gate.py tests/test_project_data_audit.py -q
```

Expected: PASS.

- [ ] **Step 6: Commit Task 6**

```bash
git add DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv DATA/derived/project_data_audit tests/test_historical_reconstruction_gate.py
git commit -m "data: classify historical verified reconstruction eligibility"
```

---

### Task 7: Align model-specific source gates with the project-wide verdict

**Files:**
- Modify: `MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json`
- Modify: `MODEL/Monster50/MONSTER50_CURRENT_DEFINITION.md`
- Modify: `MODEL/Monster50/MONSTER50_FREE_ONLY_RESEARCH_BOUNDARY.md`
- Modify: `MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md`
- Modify: `MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md`
- Modify: `MODEL/TW_G/TW_G3_SEMANTIC_EQUIVALENCE_POLICY.md`
- Modify: `MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv`
- Modify: `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md`
- Modify: `MODEL/MODULE_CONTRACTS.md`
- Test: `tests/test_model_data_gate_alignment.py`

**Interfaces:**
- Consumes final project-wide dependency verdicts.
- Produces model-specific contracts that reference and obey the project-wide source standard.

- [ ] **Step 1: Write alignment tests**

Create `tests/test_model_data_gate_alignment.py` with machine-readable checks against `DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv` and exact text checks that each model authority references `DATA/PROJECT_DATA_TRUST_POLICY.md`.

Use this concrete reference test:

```python
from pathlib import Path

AUTHORITY_FILES = [
    Path("MODEL/Monster50/MONSTER50_CURRENT_DEFINITION.md"),
    Path("MODEL/Monster50/MONSTER50_FREE_ONLY_RESEARCH_BOUNDARY.md"),
    Path("MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md"),
    Path("MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md"),
    Path("MODEL/TW_G/TW_G3_SEMANTIC_EQUIVALENCE_POLICY.md"),
    Path("MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md"),
    Path("MODEL/MODULE_CONTRACTS.md"),
]


def test_model_authorities_reference_project_data_policy():
    for path in AUTHORITY_FILES:
        text = path.read_text(encoding="utf-8")
        assert "DATA/PROJECT_DATA_TRUST_POLICY.md" in text, str(path)
```

Also parse the Monster50 JSON and TW-G CSV to assert no row claims formal historical PIT solely because it is reconstructed.

- [ ] **Step 2: Update model-specific authority from actual audit verdicts**

Replace obsolete binary assumptions only where the new project-wide policy allows it. Distinguish true forward certification, reconstructed historical acceptance, forward-only shadow, pending evidence, and blocked/free-only failure.

Do not automatically promote JOB67R or any older research result. Preserve existing stricter corporate-action censoring and anti-leakage rules.

- [ ] **Step 3: Keep Crash/Recovery authority centralized**

Update `MODEL/MODULE_CONTRACTS.md` and `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md` only. Do not create a new Crash/Recovery authority file in this task.

- [ ] **Step 4: Run alignment and regression tests**

```bash
pytest tests/test_model_data_gate_alignment.py tests/test_monster50_corporate_action_source.py tests/test_monster50_ca_accounting.py tests/test_monster50_d31_d36_research_protocol.py -q
```

Then list existing tests under `tests/` whose filenames contain `tw_g`, `rapid20`, `crash`, or `recovery` and run every such existing test. Record the exact test command/output in terminal evidence.

Expected: PASS.

- [ ] **Step 5: Commit Task 7**

```bash
git add MODEL tests/test_model_data_gate_alignment.py
git commit -m "model: align source gates with project-wide PIT policy"
```

---

### Task 8: Produce terminal audit evidence, sync current status, and verify governance

**Files:**
- Create: `RESULTS/PROJECT_WIDE_FORWARD_PIT_HISTORICAL_RECONSTRUCTION_AUDIT_20260914.md`
- Create: `RESULTS/PROJECT_WIDE_FORWARD_PIT_HISTORICAL_RECONSTRUCTION_AUDIT_20260914.json`
- Modify: `CENTRAL/CURRENT_STATUS.md`
- Modify: `CENTRAL/KNOWN_BLOCKERS.json`
- Modify only if recovery navigation changes: `README.md`

**Interfaces:**
- Consumes all audit matrices and aligned model contracts.
- Produces terminal evidence and the exact next gate for resumed model work.

- [ ] **Step 1: Generate terminal audit report with exact counts**

The Markdown and JSON reports must include:

- total current dependencies audited;
- exactly 69 G sensor verdicts and counts by forward/historical state;
- Monster50, Rapid20, Crash, Recovery, Execution, and Evaluation counts;
- every `FORWARD_PIT_CERTIFIABLE` dependency;
- every pending-evidence dependency and the exact proof still required;
- every free-only blocker/paid-only dependency;
- every `HISTORICAL_VERIFIED_RECONSTRUCTION` dependency;
- every `FORWARD_ONLY_SHADOW` dependency;
- which current research lanes may resume;
- which remain blocked;
- explicit statement that no 2026 strategy outcomes were inspected or used.

- [ ] **Step 2: Sync `CENTRAL/CURRENT_STATUS.md` using replace-not-append discipline**

Keep only current truth: new project-wide policy path, headline audit counts, exact canonical artifact paths, and next gate. Do not duplicate the full report.

- [ ] **Step 3: Sync `CENTRAL/KNOWN_BLOCKERS.json`**

Replace stale source blockers with exact current blocker IDs/statuses from `free_only_blockers.csv`; retain unrelated blockers unchanged.

- [ ] **Step 4: Run focused project-wide tests**

```bash
pytest tests/test_project_data_trust_policy.py tests/test_project_data_audit.py tests/test_project_data_inventory.py tests/test_pit_evidence.py tests/test_forward_pit_classification.py tests/test_historical_reconstruction_gate.py tests/test_model_data_gate_alignment.py -q
```

Run every existing TW-G/Rapid20/Crash/Recovery regression test identified in Task 7 and all existing Monster50 source/accounting/protocol tests touched by authority changes.

Expected: PASS with fresh output.

- [ ] **Step 5: Run rule audit and workspace hygiene**

Use repository `rule_audit` and `workspace-hygiene` skills. Require zero unresolved governance violations attributable to this change, no temporary research debris in canonical paths, and no ownership violation.

- [ ] **Step 6: Verify the 2026 outcome seal**

Inspect changed/generated files and execution logs. Source timestamps, schemas, raw source values, and provenance evidence are allowed. No 2026 strategy return, trade outcome, MFE/MAE, hit label, or model-performance value may have influenced selection/tuning/classification.

- [ ] **Step 7: Commit terminal evidence and status sync**

```bash
git add RESULTS CENTRAL/CURRENT_STATUS.md CENTRAL/KNOWN_BLOCKERS.json README.md
git commit -m "audit: complete project-wide forward PIT feasibility review"
```

If `README.md` did not need a navigation change, omit it from `git add`.

- [ ] **Step 8: Final verification before COMPLETE**

Verify with fresh evidence:

- focused tests and affected regressions pass;
- project-wide manifest validator exits 0;
- G sensor count is exactly 69;
- every current dependency has a forward verdict;
- no historical relaxation exists without `FORWARD_PIT_CERTIFIABLE`;
- all forward-certified/historical-fail rows are `FORWARD_ONLY_SHADOW`;
- free-only policy remains intact;
- 2026 strategy outcome seal remains intact;
- `CENTRAL/CURRENT_STATUS.md` states an exact next gate;
- main checkpoint is committed and pushed before terminal COMPLETE is reported.
