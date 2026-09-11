# Current Status

CURRENT_RESEARCH_JOB: `Job 1 — source/PIT closure before formal Core Trade Model continuation`

ACTIVE_TASK: `Job37 / TW-G FREE_ONLY source recovery`

ACTIVE_BLOCKER: `Required historical PIT source panels are still incomplete for the active TW-G/Rapid20 source gates. Missing or uncertified inputs remain NA/fail-closed; no downstream performance may be used to infer source truth.`

ACTIVE_AUTHORIZATION: `Resume only FREE_ONLY source recovery/materialization and verification needed to close the active Job 1 source gates. No frozen model change, no alpha tuning, no Job 2, and no 2026 strategy-outcome access.`

NEXT_GATE: `Either (a) materialize and certify the required free PIT-compliant source evidence sufficiently to pass the relevant source gates, or (b) publish a durable BLOCKED state with exact unresolved source requirements. Ordinary successful checks continue without a stop or re-arm.`

## Exact pointers

- TW-G engine/source contract: `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md`
- Cross-module contract: `MODEL/MODULE_CONTRACTS.md`
- Job sequence/gates: `CENTRAL/ROADMAP.md`
- Stable data semantics: `DATA/DATA_CATALOG.md`
- Source provenance registry: `DATA/SOURCE_MANIFEST.md`
- Active TW-G recovery evidence: `RESULTS/ACTIVE/JOB1_TWG_46_SENSOR_MATERIALIZATION_CLOSURE_BLOCKED_20260911.md`
- Active Rapid20 blocker evidence: `RESULTS/ACTIVE/JOB1_RAPID20_PIT_SOURCE_CERTIFICATION_BLOCKED_20260911.md`
- Active Monster50 dependency reference: `RESULTS/ACTIVE/JOB_1_CURRENT_MONSTER50_DEPENDENCY_RECONCILIATION.md`
- Retained Run One/TW-G ingress evidence: `HISTORY/ingress/tw_g_gpt_handoff_20260910/`

Machine hashes/inventories are not part of default recovery; tools may read the exact archived machine evidence referenced by the active recovery summary when verification requires it.

## Hard boundaries

- Run One remains read-only.
- Job 2 remains unauthorized until explicit user approval.
- 2026 holdout remains sealed.
- PIT/source discipline and FREE_ONLY constraints remain mandatory.
- Frozen formulas, weights, thresholds, caps, NA semantics, and research conclusions are unchanged.
- Job34 local retained raw cache/evidence must not be deleted or overwritten; when present its working cache remains under `DATA/raw/tw_g/acquisition_breaker_20260911/` and its durable provenance remains traceable through the pointers above.

`Job37` is a control/recovery transaction label, not a new numbered research stage. Governance/maintenance tasks do not consume research Job numbers.