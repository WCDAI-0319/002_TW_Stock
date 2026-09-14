# Project-wide Forward PIT & Historical Reconstruction Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Establish one project-wide data trust policy, inventory every currently effective canonical data dependency (including all 69 G sensors), prove which free sources are prospectively PIT-certifiable from 2026 onward, and only then classify which 2017–2025 histories may be accepted as verified reconstruction.

**Architecture:** Keep source truth centralized under `DATA/` and validation logic under `CODE/research/`. A curated canonical dependency manifest records model/data semantics; a validator enforces status transitions and anti-leakage invariants; prospective source evidence is retained as immutable raw snapshots plus metadata/hashes; historical relaxation is a second-stage decision that cannot run until forward certification passes. Model-specific files consume the project-wide verdict rather than inventing local source standards.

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

### Task 1: Snapshot the affected authority and install the project-wide data trust contract

**Files:**
- Create: `DATA/PROJECT_DATA_TRUST_POLICY.md`
- Modify: `DATA/DATA_CATALOG.md`
- Modify: `DATA/SOURCE_MANIFEST.md`
- Modify: `CENTRAL/SPEC.md`
- Modify: `MODEL/MODULE_CONTRACTS.md`
- Create through backup workflow: `HISTORY/backup/<timestamp>-project-wide-forward-pit-audit/BACKUP_MANIFEST.md`
- Test: `tests/test_project_data_trust_policy.py`

**Interfaces:**
- Consumes: approved design spec and current `DATA/DATA_CATALOG.md` timing/PIT rules.
- Produces: one canonical policy with exact enums and transition rules used by every later task.

- [ ] **Step 1: Run the repository backup skill before editing canonical authority**

Back up every file listed above that already exists, preserving relative paths. Record purpose, change scope, mapping table, and original hashes in the timestamped backup manifest and backup history.

- [ ] **Step 2: Write the failing policy-contract test**

Create `tests/test_project_data_trust_policy.py` with checks equivalent to:

```python
from pathlib import Path

POLICY = Path("DATA/PROJECT_DATA_TRUST_POLICY.md")


def test_policy_defines_required_forward_states():
    text = POLICY.read_text(encoding="utf-8")
    for state in (
        "FORWARD_PIT_CERTIFIABLE",
        "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE",
        "FORWARD_PIT_NOT_CAPABLE",
        "PAID_ONLY_OR_EXTERNAL_DEPENDENCY",
        "NOT_REQUIRED",
    ):
        assert state in text


def test_policy_requires_forward_certification_before_historical_relaxation():
    text = POLICY.read_text(encoding="utf-8")
    assert "HISTORICAL_VERIFIED_RECONSTRUCTION" in text
    assert "FORWARD_ONLY_SHADOW" in text
    assert "FORWARD_PIT_CERTIFIABLE" in text
    assert "historical relaxation" in text.lower()


def test_policy_preserves_2026_holdout_and_free_only_boundary():
    text = POLICY.read_text(encoding="utf-8")
    assert "free-only" in text.lower()
    assert "2026" in text
    assert "strategy outcomes" in text.lower()
```

- [ ] **Step 3: Run the test and confirm it fails before policy creation**

Run:

```bash
pytest tests/test_project_data_trust_policy.py -q
```

Expected: FAIL because `DATA/PROJECT_DATA_TRUST_POLICY.md` does not yet exist.

- [ ] **Step 4: Write the canonical policy**

`DATA/PROJECT_DATA_TRUST_POLICY.md` must define:

- dependency roles: `DECISION_TIME`, `EXECUTION_ACCOUNTING`, `EVALUATION_ONLY`;
- forward statuses exactly as listed in Global Constraints;
- historical statuses at minimum `HISTORICAL_VERIFIED`, `HISTORICAL_VERIFIED_RECONSTRUCTION`, `HISTORICAL_FAIL`, `NOT_APPLICABLE`;
- operational result mapping, including `FORWARD_ONLY_SHADOW`;
- rule that only `FORWARD_PIT_CERTIFIABLE` may unlock historical relaxation;
- evidence requirements for immutable raw snapshot, source identity, acquisition time, publication/available-at semantics, schema/version/hash, revision behavior, outage/missing behavior;
- role-aware timing semantics;
- conservative historical timing exception for low-revision-risk daily market data;
- anti-leakage rules and 2026 outcome seal;
- free-only policy and paid-only terminal classification;
- project-wide scope plus the G69 exception.

- [ ] **Step 5: Synchronize existing authority without duplicating rules**

Update `DATA/DATA_CATALOG.md`, `DATA/SOURCE_MANIFEST.md`, `CENTRAL/SPEC.md`, and `MODEL/MODULE_CONTRACTS.md` to point to `DATA/PROJECT_DATA_TRUST_POLICY.md` as the project-wide source-tier authority. Preserve existing specialized contracts unless they directly contradict the new policy; where they conflict, explicitly mark the project-wide policy as higher-level authority and retain specialized path-level stricter rules such as corporate-action fail-closed behavior.

- [ ] **Step 6: Run the policy tests**

Run:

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

### Task 2: Add the canonical dependency-manifest schema and validator

**Files:**
- Create: `DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv`
- Create: `DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv`
- Create: `CODE/research/project_data_audit.py`
- Test: `tests/test_project_data_audit.py`

**Interfaces:**
- Consumes: `DATA/PROJECT_DATA_TRUST_POLICY.md` enums and current model authority files.
- Produces: validated dependency rows and source rows that later tasks can classify.

- [ ] **Step 1: Write failing schema/transition tests**

Create tests using temporary CSVs and public functions that will exist in `CODE/research/project_data_audit.py`:

```python
from CODE.research.project_data_audit import (
    load_dependency_manifest,
    load_source_registry,
    validate_dependency_manifest,
    classify_operational_state,
)


def test_pending_forward_cannot_unlock_historical_reconstruction(tmp_path):
    # construct one valid dependency row whose forward status is pending
    # and historical status is HISTORICAL_VERIFIED_RECONSTRUCTION
    # validator must reject the illegal transition
    ...


def test_forward_certified_historical_fail_maps_to_shadow():
    assert classify_operational_state(
        "FORWARD_PIT_CERTIFIABLE", "HISTORICAL_FAIL"
    ) == "FORWARD_ONLY_SHADOW"


def test_g_manifest_requires_exactly_69_unique_sensor_ids(tmp_path):
    # feed 68 G sensor rows and assert validation error
    ...
```

Use concrete fixture row dictionaries in the test; do not use placeholder fields.

- [ ] **Step 2: Run targeted tests and confirm failure**

```bash
pytest tests/test_project_data_audit.py -q
```

Expected: FAIL because module/functions do not exist.

- [ ] **Step 3: Implement the manifest validator**

`CODE/research/project_data_audit.py` must define exact enums/constants and functions:

```python
FORWARD_STATUSES = {
    "FORWARD_PIT_CERTIFIABLE",
    "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE",
    "FORWARD_PIT_NOT_CAPABLE",
    "PAID_ONLY_OR_EXTERNAL_DEPENDENCY",
    "NOT_REQUIRED",
}

HISTORICAL_STATUSES = {
    "HISTORICAL_VERIFIED",
    "HISTORICAL_VERIFIED_RECONSTRUCTION",
    "HISTORICAL_FAIL",
    "NOT_APPLICABLE",
}


def load_dependency_manifest(path): ...
def load_source_registry(path): ...
def validate_dependency_manifest(rows, sources): ...
def classify_operational_state(forward_status, historical_status): ...
def validate_g69(rows): ...
def write_derived_matrices(rows, sources, output_dir): ...
```

Dependency manifest columns must include at least:

`dependency_id,module,component,name,role,is_derived,upstream_dependency_ids,current_authority_path,current_use_state,forward_source_ids,forward_status,historical_status,semantic_continuity_status,operational_state,notes`

Source registry columns must include at least:

`source_id,provider,product_or_endpoint,access_class,frequency,required_fields,units,coverage,publication_semantics,revision_risk,raw_snapshot_capable,acquisition_timestamp_capable,published_timestamp_capable,available_at_rule,schema_version_evidence,missing_outage_rule,automation_feasibility,evidence_path,forward_status,exact_blocker`

Reject duplicate IDs, unknown enums, missing authority paths, illegal dependency references, historical relaxation before forward certification, and inconsistent operational states.

- [ ] **Step 4: Seed empty-header canonical CSVs with no false classifications**

Create both canonical CSVs with exact headers. At this task stage, rows may be absent; do not pre-classify sources before the inventory/evidence work.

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
- Consumes authority from `CENTRAL/SPEC.md`, `CENTRAL/ROADMAP.md` only for current-state interpretation, `MODEL/MODULE_CONTRACTS.md`, `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml`, `MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json`, `MODEL/Monster50/MONSTER50_CURRENT_DEFINITION.md`, `MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md`, `MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv`, and current Crash/Recovery authority references found from those canonical files.
- Produces a complete current dependency graph with authority citations; future-only ROADMAP ideas are excluded.

- [ ] **Step 1: Write failing completeness tests**

Tests must assert:

```python
def test_g69_inventory_has_69_unique_sensor_rows(): ...
def test_every_dependency_has_existing_authority_path(): ...
def test_every_derived_dependency_has_resolved_upstream_ids(): ...
def test_no_hypothetical_roadmap_only_dependency_is_marked_current(): ...
def test_required_current_modules_are_present():
    # assert at least Monster50, Rapid20, TW_G, Crash, Recovery,
    # execution/accounting, and evaluation/benchmark ownership groups
    ...
```

- [ ] **Step 2: Build the inventory manually from canonical authority, not repository-wide keyword heuristics**

For each current dependency, record the exact authority file and whether it is a decision-time, execution/accounting, or evaluation-only dependency. Every derived indicator must list upstream dependency IDs until the chain reaches raw source families.

For G, use `MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv` as the enumeration anchor and require exactly 69 unique sensor IDs. Do not omit sensors merely because F1 currently ignores them.

For Monster50, include Universe, Select, Entry, Profit, Exit, corporate-action/accounting, industry/lifecycle/trading-calendar dependencies, and benchmark/evaluation dependencies that are actually current.

For Rapid20, include the full current challenger dependency chain while its current definition remains active.

For Crash/Recovery and any other currently frozen/effective indicators, include only dependencies supported by current canonical authority; do not activate later Job2 concepts merely because the roadmap mentions them.

- [ ] **Step 3: Record inventory evidence**

`inventory_evidence.md` must list every authority file read, its commit/blob/hash where available, which dependency IDs it justified, and any ambiguity. An ambiguity must become an exact blocker rather than an inferred dependency.

- [ ] **Step 4: Generate graph and G69 matrix through the validator**

Run:

```bash
python -m CODE.research.project_data_audit \
  --dependencies DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv \
  --sources DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv \
  --output-dir DATA/derived/project_data_audit \
  --inventory-only
```

Expected: exit 0 and generated `active_dependency_graph.csv` and `g69_dependency_matrix.csv`.

- [ ] **Step 5: Run completeness tests**

```bash
pytest tests/test_project_data_inventory.py tests/test_project_data_audit.py -q
```

Expected: PASS, including exact G sensor count 69.

- [ ] **Step 6: Commit Task 3**

```bash
git add DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv DATA/derived/project_data_audit tests/test_project_data_inventory.py
git commit -m "data: inventory active dependencies and all G69 sensors"
```

---

### Task 4: Build prospective PIT evidence capture and validation

**Files:**
- Create: `CODE/research/pit_evidence.py`
- Create: `tests/test_pit_evidence.py`
- Create/Populate as evidence exists: `DATA/raw/forward_pit/<source_id>/<capture_id>/raw.*`
- Create/Populate: `DATA/raw/forward_pit/<source_id>/<capture_id>/source_manifest.json`
- Modify: `DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv`

**Interfaces:**
- Consumes source families referenced by current dependency rows.
- Produces immutable evidence bundles and source-level forward status candidates.

- [ ] **Step 1: Write failing evidence-bundle tests**

Create tests for a helper API:

```python
from CODE.research.pit_evidence import (
    sha256_file,
    validate_source_manifest,
    assess_forward_evidence,
)


def test_manifest_requires_capture_time_and_hash(tmp_path): ...
def test_single_successful_capture_is_not_automatically_certifiable(tmp_path): ...
def test_paid_source_is_rejected_under_free_only_policy(tmp_path): ...
def test_hash_mismatch_fails_closed(tmp_path): ...
```

- [ ] **Step 2: Run tests and confirm failure**

```bash
pytest tests/test_pit_evidence.py -q
```

Expected: FAIL because helper module does not exist.

- [ ] **Step 3: Implement evidence helpers**

`source_manifest.json` must carry at least:

```json
{
  "source_id": "...",
  "provider": "...",
  "product_or_endpoint": "...",
  "retrieved_at": "ISO-8601 with offset",
  "source_time": null,
  "publication_time": null,
  "available_at_rule": "...",
  "schema_version": "...",
  "raw_file": "raw.json",
  "sha256": "...",
  "revision_observation": "...",
  "license_or_access_class": "FREE_PUBLIC",
  "notes": "..."
}
```

`assess_forward_evidence()` must never return `FORWARD_PIT_CERTIFIABLE` merely because one capture exists. It must evaluate frequency-appropriate repeated evidence or a source contract that proves immutable/versioned publication behavior, plus raw retention, timing semantics, schema, revision/overwrite handling, and outage/missing behavior.

- [ ] **Step 4: Probe every distinct free source family required by the active dependency manifest**

Use official/free routes first. Reuse an already-retained source bundle only if it demonstrates the same prospective source semantics; do not mistake historical endpoint access for prospective PIT proof.

For each source family, capture raw bytes/data plus `source_manifest.json`. If login, payment, inaccessible anti-bot route, unstable overwrite-only behavior, or missing required fields prevents proof, record the exact blocker and classify appropriately rather than substituting an unapproved vendor.

Do not inspect 2026 strategy outcomes while doing source probes.

- [ ] **Step 5: Re-observe revision/overwrite behavior where frequency permits**

For daily sources, compare multiple trading-session captures and at least one re-fetch of an earlier observation where feasible. For monthly/quarterly/event sources, use already-available publication/version documentation plus bounded repeated observations; if insufficient evidence exists today, keep `FORWARD_PIT_CAPABLE_PENDING_EVIDENCE` rather than prematurely certifying.

- [ ] **Step 6: Update source registry with evidence paths and exact status**

Every source row must cite its retained evidence path or exact blocker. `PAID_ONLY_OR_EXTERNAL_DEPENDENCY` is terminal under free-only policy unless a separate free route exists.

- [ ] **Step 7: Run evidence tests and registry validation**

```bash
pytest tests/test_pit_evidence.py tests/test_project_data_audit.py -q
python -m CODE.research.project_data_audit \
  --dependencies DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv \
  --sources DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv \
  --output-dir DATA/derived/project_data_audit \
  --forward-only
```

Expected: PASS/exit 0; no historical relaxation yet.

- [ ] **Step 8: Commit Task 4**

```bash
git add CODE/research/pit_evidence.py tests/test_pit_evidence.py DATA/raw/forward_pit DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv
git commit -m "data: capture prospective PIT source evidence"
```

---

### Task 5: Assign forward status to every dependency and produce the G69 forward audit

**Files:**
- Modify: `DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv`
- Create: `DATA/derived/project_data_audit/forward_pit_eligibility.csv`
- Create: `DATA/derived/project_data_audit/g69_forward_pit_eligibility.csv`
- Create: `DATA/derived/project_data_audit/free_only_blockers.csv`
- Create: `DATA/derived/project_data_audit/prospective_capture_plan.csv`
- Test: `tests/test_forward_pit_classification.py`

**Interfaces:**
- Consumes validated source registry/evidence.
- Produces one forward verdict for every dependency, including every G sensor.

- [ ] **Step 1: Write failing classification tests**

Tests must prove:

```python
def test_every_current_dependency_has_nonblank_forward_status(): ...
def test_every_g69_sensor_has_forward_status(): ...
def test_paid_only_dependency_cannot_be_marked_certifiable(): ...
def test_dependency_inherits_blocker_when_required_raw_source_is_blocked(): ...
def test_pending_evidence_remains_pending_not_certified(): ...
```

- [ ] **Step 2: Propagate source status through derived lineage**

A derived indicator is forward-certifiable only when all required raw inputs and timing semantics needed for that indicator are certifiable and its transformation does not introduce future information. Optional/evaluation-only dependencies must be role-classified rather than mechanically blocking a decision-time model.

- [ ] **Step 3: Generate the forward matrices**

```bash
python -m CODE.research.project_data_audit \
  --dependencies DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv \
  --sources DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv \
  --output-dir DATA/derived/project_data_audit \
  --forward-only
```

Require:

- one row per active dependency in `forward_pit_eligibility.csv`;
- exactly 69 unique G sensor rows in `g69_forward_pit_eligibility.csv`;
- every blocked/free-only failure in `free_only_blockers.csv` with exact reason;
- every certifiable/pending source in `prospective_capture_plan.csv` with cadence and evidence requirements.

- [ ] **Step 4: Run classification tests**

```bash
pytest tests/test_forward_pit_classification.py tests/test_project_data_audit.py -q
```

Expected: PASS.

- [ ] **Step 5: Commit Task 5**

```bash
git add DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv DATA/derived/project_data_audit tests/test_forward_pit_classification.py
git commit -m "data: classify project-wide forward PIT capability"
```

---

### Task 6: Evaluate historical reconstruction only for forward-certifiable dependencies

**Files:**
- Modify: `DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv`
- Create: `DATA/derived/project_data_audit/historical_reconstruction_eligibility.csv`
- Create: `DATA/derived/project_data_audit/semantic_continuity.csv`
- Create: `DATA/derived/project_data_audit/historical_censoring_and_gaps.csv`
- Test: `tests/test_historical_reconstruction_gate.py`

**Interfaces:**
- Consumes Task 5 forward classifications plus existing historical data/catalog/manifests.
- Produces historical status and operational state without relabeling reconstruction as PIT-certified.

- [ ] **Step 1: Write failing historical-gate tests**

```python
def test_historical_relaxation_requires_forward_certifiable(): ...
def test_low_revision_daily_close_can_use_next_day_conservative_rule(): ...
def test_missing_ca_terms_cannot_be_reconstructed_or_inferred(): ...
def test_forward_certified_historical_fail_is_shadow_only(): ...
def test_historical_reconstruction_never_equals_pit_certified(): ...
```

- [ ] **Step 2: Audit historical evidence dependency-by-dependency**

For each dependency already `FORWARD_PIT_CERTIFIABLE`, evaluate:

- independently verifiable source/source family;
- claimed period/universe coverage;
- schema/units;
- deterministic replay and retained hash;
- no future-derived fields;
- conservative timing rule if exact historical publication timestamps are unavailable;
- semantic equivalence or explicit transform to the prospective source;
- revision risk;
- known missing/censored rows.

Do not spend historical archaeology on forward-failed or paid-only dependencies unless needed to explain an already-used historical result.

- [ ] **Step 3: Apply stricter path-level rules where semantics require it**

Corporate-action terms, historical listing/industry membership, and similar high-semantic-risk inputs remain fail-closed where missing. Do not infer entitlement terms. Record censored path counts and concentration explicitly.

- [ ] **Step 4: Produce semantic-continuity and historical matrices**

Every historically accepted row must state whether mapping is `EXACT`, `CONSERVATIVE_EQUIVALENT`, or `FAIL`. `CONSERVATIVE_EQUIVALENT` must include the rule used, such as `t close -> t+1 earliest use`.

- [ ] **Step 5: Run historical tests and full manifest validation**

```bash
pytest tests/test_historical_reconstruction_gate.py tests/test_project_data_audit.py -q
python -m CODE.research.project_data_audit \
  --dependencies DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv \
  --sources DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv \
  --output-dir DATA/derived/project_data_audit \
  --full
```

Expected: exit 0; no illegal historical relaxation.

- [ ] **Step 6: Commit Task 6**

```bash
git add DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv DATA/derived/project_data_audit tests/test_historical_reconstruction_gate.py
git commit -m "data: classify historical verified reconstruction eligibility"
```

---

### Task 7: Synchronize model-specific source gates to the project-wide verdict

**Files:**
- Modify as required by actual audit verdicts: `MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json`
- Modify as required: `MODEL/Monster50/MONSTER50_CURRENT_DEFINITION.md`
- Modify as required: `MODEL/Monster50/MONSTER50_FREE_ONLY_RESEARCH_BOUNDARY.md`
- Modify as required: `MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md`
- Modify as required: `MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md`
- Modify as required: `MODEL/TW_G/TW_G3_SEMANTIC_EQUIVALENCE_POLICY.md`
- Modify as required: `MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv`
- Modify as required: current Crash/Recovery authority files identified in Task 3
- Test: `tests/test_model_data_gate_alignment.py`

**Interfaces:**
- Consumes final project-wide dependency verdicts.
- Produces model-specific authority that references, rather than contradicts, project-wide policy.

- [ ] **Step 1: Write failing alignment tests**

Tests must assert that any model-specific dependency marked formal/current has a corresponding project-wide row whose operational state permits that use, and that G69 model rows match the project-wide G69 audit.

- [ ] **Step 2: Replace obsolete binary `PIT_CERTIFIED or blocked` assumptions only where the new policy authorizes it**

Do not mechanically promote historical data. Model-specific status must distinguish:

- true forward certification;
- `HISTORICAL_VERIFIED_RECONSTRUCTION`;
- `FORWARD_ONLY_SHADOW`;
- pending/blocked/free-only failure.

Preserve stricter model-specific rules where needed, especially corporate-action path censoring and anti-leakage rules.

- [ ] **Step 3: Keep existing research evidence but correct authority wording**

JOB67R and prior research evidence remain evidence for what they actually did. They do not become formal merely because historical standards changed. Do not delete prior results.

- [ ] **Step 4: Run model alignment tests plus existing relevant suites**

```bash
pytest tests/test_model_data_gate_alignment.py \
       tests/test_monster50_corporate_action_source.py \
       tests/test_monster50_ca_accounting.py \
       tests/test_monster50_d31_d36_research_protocol.py -q
```

Also run existing TW-G/Rapid20 tests discovered for the modified authority/code paths.

Expected: PASS.

- [ ] **Step 5: Commit Task 7**

```bash
git add MODEL tests/test_model_data_gate_alignment.py
git commit -m "model: align source gates with project-wide PIT policy"
```

---

### Task 8: Produce terminal audit report, sync CURRENT_STATUS, and verify governance

**Files:**
- Create: `RESULTS/PROJECT_WIDE_FORWARD_PIT_HISTORICAL_RECONSTRUCTION_AUDIT_20260914.md`
- Create: `RESULTS/PROJECT_WIDE_FORWARD_PIT_HISTORICAL_RECONSTRUCTION_AUDIT_20260914.json`
- Modify: `CENTRAL/CURRENT_STATUS.md`
- Modify if exact blockers changed: `CENTRAL/KNOWN_BLOCKERS.json`
- Modify if authority navigation needs it: `README.md`

**Interfaces:**
- Consumes all audit matrices and model-specific alignment.
- Produces terminal evidence and the exact next gate for model research.

- [ ] **Step 1: Generate a concise audit summary with counts**

The result must report at minimum:

- total current dependencies audited;
- exactly 69 G sensor verdicts, with counts by forward status and historical status;
- counts for Monster50, Rapid20, Crash/Recovery, execution/accounting, and evaluation dependencies;
- all `FORWARD_PIT_CERTIFIABLE` dependencies;
- all pending-evidence dependencies and the exact prospective evidence still required;
- all free-only blockers/paid-only dependencies;
- all `HISTORICAL_VERIFIED_RECONSTRUCTION` dependencies;
- all `FORWARD_ONLY_SHADOW` dependencies;
- any current model research lane that may now resume;
- any lane that remains blocked;
- explicit statement that no 2026 strategy outcomes were inspected or used.

- [ ] **Step 2: Update CURRENT_STATUS using replace-not-append discipline**

Keep it concise. State the new project-wide data-trust authority, headline counts, the exact canonical artifact paths, and the next research gate. Do not turn CURRENT_STATUS into a copy of the full audit report.

- [ ] **Step 3: Run complete focused test suite**

Run:

```bash
pytest tests/test_project_data_trust_policy.py \
       tests/test_project_data_audit.py \
       tests/test_project_data_inventory.py \
       tests/test_pit_evidence.py \
       tests/test_forward_pit_classification.py \
       tests/test_historical_reconstruction_gate.py \
       tests/test_model_data_gate_alignment.py -q
```

Then run all existing tests touching files changed in Task 7.

Expected: PASS.

- [ ] **Step 4: Run repository rule audit and workspace hygiene**

Use the existing `rule_audit` and `workspace-hygiene` skills. Confirm no unresolved governance violations, no temporary research debris in canonical locations, and no gpt-dispatch ownership violation.

- [ ] **Step 5: Verify no 2026 strategy outcome contamination**

Search changed/generated files and execution logs for any use of 2026 outcome/performance fields. Source timestamps, source schemas, and provenance evidence are allowed; strategy results/returns used for model selection are not.

- [ ] **Step 6: Commit terminal evidence and status sync**

```bash
git add RESULTS CENTRAL/CURRENT_STATUS.md CENTRAL/KNOWN_BLOCKERS.json README.md
git commit -m "audit: complete project-wide forward PIT feasibility review"
```

- [ ] **Step 7: Final verification before terminal claim**

Confirm:

- all focused tests pass with fresh output;
- project-wide manifest validates;
- G count is exactly 69;
- every current dependency has a forward verdict;
- no historical relaxation exists without `FORWARD_PIT_CERTIFIABLE`;
- all forward-certified/historical-fail rows are `FORWARD_ONLY_SHADOW`;
- free-only policy is intact;
- 2026 outcome seal is intact;
- `CENTRAL/CURRENT_STATUS.md` names the exact next gate;
- main checkpoint is committed and pushed before COMPLETE is reported.
