status: BLOCKED
task_id: JOB37-TWG-FREE-ONLY-SENSOR-RECOVERY-20260912
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 2797517e19403c1411c81f6d4c19d0f26b7353ef
dispatch_parent_commit: 1cc981b705672837e427c315d365d5e2190b96be
use_skills: SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md
mainline_job: JOB1
uses_2026_outcomes: false

authority: explicit user authorization to dispatch Job37 / TW-G FREE_ONLY sensor recovery after governance closure and Job34 blocked checkpoint.
target: recover as many of the 40 pending frozen TW-G sensor contracts as possible using only official, public, free sources, while preserving exact PIT/source semantics and the frozen 69-sensor contract. Do not optimize or redefine G.

delta:
- Stage 0: validate the retained Job34 raw cache, resume manifest, hashes, schema-valid counts, deterministic replay evidence, and WAF proof before any new acquisition. Reuse valid retained data; do not silently rebuild mismatches.
- Build one canonical 40-sensor x source-family dependency matrix from CODE/tw_g/materialize.py and the Job34 blocked-checkpoint evidence. Record lineage, formula, required source family, upstream dependencies, period/frequency, available_at rule, retained coverage, acquisition/materialization state, blocker evidence, and whether user contract decision is required.
- Work source-first, not sensor-first. Use three research/acquisition lanes under one coordinator: (A) TWSE/TPEx/TAIFEX market families including MI_INDEX, MI_QFIIS, T86, BWIBBU, quotes, market value; (B) MOPS/company-financial PIT chain including monthly revenue and XBRL; (C) macro/official families including ALFRED/FRED/OFR/FSC/CBC/MOEA/NDC/DGBAS/MOF. Parallel workers may research/acquire independent sources, but canonical normalization/materialization/replay is coordinator-owned to avoid shared-state collisions.
- Classify each source route only as RETAINED_VALID, OFFICIAL_FREE_EXACT, OFFICIAL_FREE_EXACT_ALTERNATE_ROUTE, TEMPORARILY_TECHNICALLY_BLOCKED, EXACT_FREE_SOURCE_NOT_FOUND, or SOURCE_EXISTS_BUT_PIT_NOT_DEFENSIBLE.
- Alternate routes are allowed only when official/free and semantically exact for the frozen source contract. Do not substitute third-party/vendor/proxy data for exact frozen semantics.
- TWSE Anti-DDoS boundary is hard: no challenge bypass, CAPTCHA workaround, IP rotation, aggressive retry, or circumvention. Search only lawful official/public/free alternate routes or archives; otherwise preserve blocker evidence.
- Prefer finishing retained/cached-but-unparsed source families before re-researching them. Do not duplicate acquisition already present and hash-valid.
- For every recovered source family preserve raw provenance/hash, schema validation, publication/available_at logic, normalized PIT panel, sensor formula lineage, date-level output, and tests.
- Pending/unverifiable observations remain date-level NA. No inference, synthetic fill, favorable-state imputation, denominator substitution, or downstream-performance back-solving.
- After source-family recovery, materialize only against frozen contracts, then rerun the complete frozen 69-sensor replay across the existing 2,194 decision dates. Partial sensor-only replay is insufficient for canonical promotion.
- Produce one primary human-readable Job37 result plus a compact machine-readable recovery/dependency manifest. Update DATA_CATALOG/SOURCE_MANIFEST/CURRENT_STATUS only for facts this task actually establishes and according to their ownership rules.
- Perform the required Temporary Sweep before formal Job37 closure/canonical promotion. Preserve unique evidence.

boundaries:
- Run One is read-only.
- Job2 remains unauthorized.
- 2026 remains sealed; do not use or expose 2026 strategy outcomes.
- Monster50, Rapid20, TW-G formulas/thresholds/weights/lineage/NA semantics remain frozen.
- Preserve Job34 raw cache/evidence and BLOCKED_CHECKPOINT_NON_CANONICAL status until the acceptance gate is actually met.
- Do not run allocation, sizing, NAV, optimization, release, performance, or portfolio work.
- Do not weaken PIT/source standards to raise coverage.
- If exact frozen contract cannot be satisfied with official/public/free evidence, stop that contract at a decision boundary and put it in the user contract-decision queue; do not self-authorize a contract change.
- Ordinary checks/fixes do not checkpoint, push, or stop the RUNNING task. Continue until a genuine terminal state under the do-job lifecycle.

acceptance:
- Resume integrity validated against Job34 evidence before reuse/acquisition.
- Every pending sensor has an explicit source-family disposition and PIT/materialization status.
- Every recovered sensor has reproducible provenance/hash/available_at evidence and passes relevant tests.
- Complete 69-sensor deterministic replay and acceptance gates are rerun before any canonical promotion claim.
- If all 69 contracts become certified/materialized under frozen contracts, terminal may be JOB37_COMPLETE.
- If meaningful recovery succeeds but one or more exact/free frozen contracts require user judgment, terminal must be JOB37_PARTIAL_RECOVERY_AWAITING_CONTRACT_DECISION with a concise decision queue; do not guess.
- Evidence-backed unrecoverable external/technical blocker may terminate JOB37_BLOCKED. Execution/integrity failure may terminate JOB37_FAILED.

completion: JOB37_COMPLETE | JOB37_PARTIAL_RECOVERY_AWAITING_CONTRACT_DECISION | JOB37_BLOCKED | JOB37_FAILED
