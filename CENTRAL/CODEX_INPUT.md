status: COMPLETE
task_id: JOB43-TWG3-P5-P7-DEEP-RECOVERY-20260913
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 0ca262822a2cd2728623bee9aa153726c75c1a3a
dispatch_parent_commit: 90ff5fdb1013ee80e4737c98d987fb00ed65ab6b
mainline_job: JOB1
uses_2026_outcomes: false

use_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- RESULTS/JOB42_TWG3_EVIDENCE_TIER_DUAL_TRACK_RECOVERY_20260913.md
- RESULTS/JOB42_TWG3_EVIDENCE_TIER_DUAL_TRACK_REGISTRY_20260913.json
- MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md
- MODEL/TW_G/TW_G3_INTEGRITY_REPAIR_CONTRACT.md
- MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv
- MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md
- DATA/Download/TWG3_P5_P7_DEEP_RECOVERY_EXECUTION_CONTRACT_20260913.md on gpt-dispatch (GPT-approved task delta)

target:
Execute the concrete actionable recovery routes left by JOB42, prioritizing the two zero-coverage pools P5 and P7 plus P6.6 NCU consumer-confidence recovery. Do actual free acquisition/export, provenance/PIT/vintage/universe validation, normalization, fan-out, materialization and deterministic replay where possible. Do not stop merely at PROVISIONAL_RESEARCH_ONLY while another authorized free validation step remains.

delta:
- Ingest `DATA/Download/TWG3_P5_P7_DEEP_RECOVERY_EXECUTION_CONTRACT_20260913.md` and follow it as the exact task-specific contract.
- Start from JOB42 reopen conditions; no broad re-discovery and no repeated source search per sensor.
- P5 scope: P5.1-P5.9. Work MOPS/TWSE OpenAPI/monthly-revenue and MOEA release chains through actual acquisition/export, as-filed/first-publication/revision/PIT validation, source-family normalization and fan-out. Exact-semantic fail-closed slots stay fail-closed unless original semantics and PIT history are truly recovered.
- P7 scope: P7.1-P7.10. Work TWSE/TPEx historical query/export and other already-recorded candidates through actual bounded export/acquisition, survivorship-safe cross-market universe, point-in-time shares/market-cap/industry/lifecycle joins, release timing, PIT validation and replay. Reuse audited listing/lifecycle/industry chains.
- P6.6 scope: work the NCU RCTED CCI candidate through complete monthly manifest, publication timing, methodology/revision audit and the required original companion component.
- `ACTIONABLE_PROVISIONAL` is not terminal. For each candidate, continue through available free authorized steps until certified/materialized or a precise non-actionable blocker is demonstrated. If one route fails, record closure and continue to the next actionable route.
- Use source-family-first acquisition/normalization, then fan out to every legitimate in-scope consumer. Fill same-family shortened valid intervals when justified.
- Use three isolated domains plus coordinator when supported: P7 market/universe; P5 fundamentals/macro; semantic/P6.6 recovery. Coordinator alone owns canonical promotion, source independence/PIT gate, replay and final integration.
- Publish human result, machine-readable action/source registry, P5/P7/P6.6 before-after matrices, any justified manifest/source updates, replay evidence, pool/date coverage, and exact reopen conditions.

boundaries:
- Total spend NT$0. No paid purchase, quote, subscription, paid trial, checkout or payment.
- No unauthorized access or anti-bot bypass.
- Follow `OFFICIAL_PREFERRED + VERIFIED_NON_OFFICIAL_FALLBACK`; no new proxy inheritance.
- Preserve all 69 slots, original weights, pool budgets, formulas, thresholds and G engine behavior.
- No source/formula/semantic choice from returns, PnL, 2026 outcomes or Job2.
- No Job2, allocation, sizing, NAV, optimization, release/performance work, Monster50/Rapid20 redesign.
- Missing required observations remain NA; never relabel acquisition gaps as structural ineligibility to inflate coverage.
- If continuation requires spend, semantic/formula/weight/engine change, Job2/2026/performance access, anti-bot bypass/unauthorized credentials, or resolution of conflicting canonical authority, stop for user input. Ordinary uncertainty is not a stop condition while another free authorized validation step exists.
- Backup is required only when `CENTRAL/WORKSPACE_POLICY.md`/Backup Skill says the planned mutation requires it; ordinary data/results/model-content research must not broaden that trigger.
- Temporary Sweep/workspace hygiene before terminal checkpoint.

acceptance:
- Every JOB42 actionable provisional route in P5/P7/P6.6 is either worked through all available free authorized validation steps to certification/materialization or closed with a precise non-actionable blocker.
- No candidate remains generically provisional merely because acquisition/export/date-grid/PIT/revision/universe/replay work was left undone.
- No source-family duplicate discovery/acquisition/parsing per sensor.
- Any promotion has exact semantics, source lineage, provenance/hash, valid interval, PIT/vintage proof and deterministic replay.
- Report P5 and P7 slot-level and decision-date coverage before/after even if delta is zero.
- Frozen G architecture/weights/thresholds/engine show zero intentional drift.
- Focused verification/workspace hygiene pass or report precise blockers.
- Push terminal checkpoint to main and publish terminal dispatch ACK.

completion: JOB43_TWG3_P5_P7_DEEP_RECOVERY_EXECUTION_COMPLETE | JOB43_TWG3_P5_P7_DEEP_RECOVERY_EXECUTION_BLOCKED | JOB43_TWG3_P5_P7_DEEP_RECOVERY_EXECUTION_FAILED
