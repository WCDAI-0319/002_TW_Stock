status: COMPLETE
task_id: JOB44-TWG3-ALL-ACTIONABLE-RECOVERY-SWEEP-20260913
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 09dcb0e0d6587f94e132f66f0e83da9766f7b1f3
dispatch_parent_commit: 8e1435d3a738974fe3e19f55afa0db9ab6732342
mainline_job: JOB1
uses_2026_outcomes: false

use_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- RESULTS/JOB43_TWG3_P5_P7_DEEP_RECOVERY_EXECUTION_20260913.md
- RESULTS/JOB43_TWG3_P5_P7_DEEP_RECOVERY_ACTION_REGISTRY_20260913.json
- RESULTS/JOB42_TWG3_EVIDENCE_TIER_DUAL_TRACK_REGISTRY_20260913.json
- MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md
- MODEL/TW_G/TW_G3_INTEGRITY_REPAIR_CONTRACT.md
- MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv
- MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md
- DATA/Download/TWG3_ALL_ACTIONABLE_RECOVERY_SWEEP_CONTRACT_20260913.md on gpt-dispatch (GPT-approved task delta)

target:
Execute one global TW-G3 recovery sweep over every currently unresolved or shortened-history dependency. Cover all 25 source gaps, all 11 semantic repair slots, and every concrete partial-history gap among the 33 materialized slots. Continue all free, authorized, contract-compatible work until the global actionable queue is empty; do not split by pool into later jobs and do not stop at a provisional label.

delta:
- Ingest `DATA/Download/TWG3_ALL_ACTIONABLE_RECOVERY_SWEEP_CONTRACT_20260913.md` and follow it as the exact task-specific contract.
- Build a machine-readable global queue across the 69 slots/intervals with work-state `ACTIONABLE_NOW`, `HARD_BLOCKED`, `NEED_USER`, or `CERTIFIED`.
- `PROVISIONAL_RESEARCH_ONLY` is not a terminal work-state. If any free authorized acquisition/archive/date-grid/PIT/vintage/universe/semantic-spec/cross-check/normalization/replay step remains, execute it now.
- Start from JOB42/JOB43 evidence and exact missing proofs; do not restart generic discovery or repeat source-family work per sensor. Target precise missing evidence, including public archival/historical PDF/archived official-page/institutional/Tier B-C evidence allowed by the source policy.
- Domain A owns P1/P2/P3/P7 market and microstructure gaps/partial intervals; expand authentic TWSE/TPEx historical routes as far as free authorized access permits and reuse audited listing/lifecycle/industry chains.
- Domain B owns P4/P5/P6 fundamentals, macro and release/vintage gaps/partial intervals; where current tables are retrospective, actively seek contemporaneous publication/version evidence before hard-blocking.
- Domain C owns exact-semantic/spec recovery for P1.6, P3.9, P4.4b, P5.2, P5.4, P5.6, P5.7, P5.9, P6.6, P6.8, P7.10; no outcome-based formula choice and no sidecar promotion without exact original recovery.
- Use three isolated domains plus coordinator when supported. Coordinator owns the global queue, source/upstream deduplication, PIT/vintage gate, canonical promotion, interval accounting, deterministic replay, and proof that terminal COMPLETE has zero ACTIONABLE_NOW rows.
- A failed route/family never stops the job while another actionable item exists. Record precise closure and continue.
- Publish one human result, global actionable queue JSON, source-family registry, 69-slot before/after interval matrix, justified manifest/source updates, replay evidence for promotions, P1-P7 slot/date coverage, and exact reopen conditions.

boundaries:
- Total spend NT$0; no purchase, quote, subscription, paid trial, checkout, or paid account.
- No unauthorized access or anti-bot/anti-DDoS bypass.
- Follow `OFFICIAL_PREFERRED + VERIFIED_NON_OFFICIAL_FALLBACK`; no new proxy inheritance.
- Preserve all 69 slots, weights, pool budgets, formulas, thresholds and G engine behavior.
- No source/formula/semantic choice from returns, PnL, 2026 outcomes or Job2.
- No Job2, allocation, sizing, NAV, optimization, alpha tuning, release/performance work, Monster50/Rapid20 redesign.
- Missing required observations remain NA unless actually recovered; never relabel acquisition gaps as structural ineligibility to inflate coverage.
- Only NEED_USER if continuation requires spend; semantic/formula/weight/threshold/engine change; Job2/2026/performance; bypass/unauthorized access; or irreconcilable canonical-authority conflict. Continue every other actionable item first.
- Backup only when current policy/Backup Skill actually requires it; ordinary data/model-content research must not broaden that trigger.
- Temporary Sweep/workspace hygiene before terminal checkpoint.

acceptance:
- All 25 source gaps, all 11 semantic gaps, and all concrete shortened-history gaps appear in the global queue and receive terminal classification.
- Every ACTIONABLE_NOW item is worked through all available free authorized steps; no generic provisional work-state remains at COMPLETE.
- Source-family-first processing prevents duplicate discovery/acquisition/parsing per sensor.
- Any promotion has exact semantics, source lineage/provenance/hash, valid interval, PIT/vintage proof, required independence/cross-check, and deterministic replay.
- All P1-P7 pools report before/after slot and decision-date/interval coverage.
- Frozen architecture/weights/thresholds/engine show zero intentional drift.
- COMPLETE requires zero ACTIONABLE_NOW rows in the machine-readable queue.
- Push terminal checkpoint to main and publish matching terminal dispatch ACK.

completion: JOB44_TWG3_ALL_ACTIONABLE_RECOVERY_SWEEP_COMPLETE | JOB44_TWG3_ALL_ACTIONABLE_RECOVERY_SWEEP_BLOCKED | JOB44_TWG3_ALL_ACTIONABLE_RECOVERY_SWEEP_FAILED
