status: BLOCKED
task_id: JOB64R-MONSTER50-SOURCE-FOUNDATION-CLOSURE-20260914
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 45bf1ae4fb8474975d585d9b852e75c2f0e0f2ed
dispatch_parent_commit: a4a13888babb48b39f0678e18a9a768f8c42a583
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB64R

use_skills: SKILLS/data/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md

authority:
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/ROADMAP.md
- CENTRAL/WORKSPACE_POLICY.md
- MODEL/MODULE_CONTRACTS.md
- MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json
- MODEL/Monster50/MONSTER50_CA_PATH_CONVENTION.md
- DATA/DATA_CATALOG.md
- DATA/SOURCE_MANIFEST.md
- RESULTS/JOB61R_MONSTER50_SOURCE_GENERATOR_GATE_20260914.md
- RESULTS/GOV63R_GOVERNANCE_DRIFT_YIELD_GUARDS_20260914.md

target:
Close only the two Monster50 source-foundation blockers identified by JOB61R, without designing or selecting any D31/D36 formula. The two independent source units are: (A) full-period decision-time raw market/0050 provenance and PIT certification; (B) official corporate-action entitlement completion/replay for the 111 currently missing events under the already-approved CA convention.

execution_order:
- Reuse retained canonical/raw evidence first. Do not reacquire or reinterpret data that already satisfies the exact contract.
- Treat market/0050 and CA entitlement recovery as independent bounded source units; they may be investigated independently, then integrated under one terminal gate.
- Accepted durable raw/cleaned/source-manifest progress from either unit may be retained even if the other unit remains blocked, provided provenance/PIT/replay checks pass and partial status is explicit.

A_market_0050_foundation:
- Required period: 2017-01-01 through 2025-12-31 only.
- Required fields/semantics are those owned by the current Monster50 dependency manifest and data catalog: versioned stock OHLCV plus 0050 benchmark close with decision-time availability sufficient for the existing Select/Entry feature contract.
- Establish exact source route, schema, universe/market coverage, available_at rule, revision risk, hashes/provenance, and deterministic normalization/replay.
- Existing proxy-only data may be used for comparison/diagnosis but may not be promoted by assertion. Promotion requires the canonical PIT gate to pass.
- Prefer existing approved/authoritative source policy. Do not silently import a TW-G-specific fallback rule into Monster50 unless the canonical Monster50/data authority already permits it.
- If an exact compliant source cannot be obtained under current legal/free/accessible boundaries, return the precise external/source gap rather than launching an open-ended campaign.

B_CA_entitlement_foundation:
- Reuse the approved MONSTER50_CA_PATH_CONVENTION unchanged.
- Start from the exact 111 events currently missing required entitlement terms; do not reopen already valid events without a concrete conflict.
- For listed/OTC events, use the authoritative historical source routes specified by the CA convention where accessible, preserving market-specific provenance.
- Materialize required event fields/terms, hashes, source route, retrieved_at, normalization version, and accounting status; recompute/reconcile the official reference-price formula where inputs exist.
- Supported simple events must replay through explicit shares+cash accounting. Complex/ambiguous/source-conflict events remain fail-closed under the existing statuses; do not invent terms or force a simple-event formula.
- Re-run the scoped CA reconciliation/replay needed to quantify remaining source-missing/conflict/complex paths and whether formal CA-safe coverage is achieved.

source_acquisition_boundary:
- This job authorizes only bounded acquisition needed for the exact market/0050 and 111-CA-event foundations above.
- No broad source-family campaign, no paid purchase, no user outreach/inquiry, no anti-DDoS bypass, and no unrelated dataset recovery unless separately authorized.
- If an official route is blocked/incomplete, record exact evidence and lawful reopen condition.
- 2026 remains sealed and must not be accessed for outcomes, tuning, ranking, tie-breaking, or source validation.

forbidden:
- Do not design, choose, optimize, or implement D31/D36 formula-selection logic. That is a separate later gate.
- Do not tune Select/Entry/Profit/Exit, G/F1, Crash/Recovery, allocation, sizing, NAV, Rapid20, or portfolio performance.
- Do not use downstream performance or labels to infer missing source truth.
- Do not weaken PIT, available_at, CA fail-closed, or source-provenance rules to obtain a pass.

acceptance:
- Market/0050 unit ends with an explicit PASS or exact BLOCKED_EXTERNAL/SOURCE gap, supported by source/provenance/PIT/replay evidence.
- CA unit accounts for all 111 starting missing events with explicit terminal classifications; any recovered events are source-backed and replay-validated, and remaining failures are exact rather than aggregate-only.
- DATA_CATALOG / SOURCE_MANIFEST / canonical data paths are updated only for evidence that actually passes their ownership rules.
- Partial valid progress is retained with exact residual counts if terminal status is blocked.
- JOB61R's D31/D36 formula blocker remains untouched and visible as the next non-source gate once source foundations are ready.
- CURRENT_STATUS remains concise/replace-not-append and names only operative residuals plus the next gate.
- Workspace hygiene and relevant data checks pass or exact blockers are recorded.
- Terminal recommendation is exactly one of:
  MONSTER50_SOURCE_FOUNDATIONS_READY
  MONSTER50_SOURCE_FOUNDATIONS_BLOCKED_BY_EXACT_EXTERNAL_GAP

outputs:
- RESULTS/JOB64R_MONSTER50_SOURCE_FOUNDATION_CLOSURE_20260914.md
- Compact machine-readable source/residual manifest if needed.
- Update DATA/SOURCE_MANIFEST.md, DATA/DATA_CATALOG.md, canonical data artifacts, and CENTRAL/CURRENT_STATUS.md only as warranted by validated results.

completion: JOB64R_MONSTER50_SOURCE_FOUNDATION_CLOSURE_COMPLETE | JOB64R_MONSTER50_SOURCE_FOUNDATION_CLOSURE_BLOCKED | JOB64R_MONSTER50_SOURCE_FOUNDATION_CLOSURE_FAILED
