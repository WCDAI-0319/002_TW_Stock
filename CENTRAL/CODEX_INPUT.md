status: COMPLETE
task_id: JOB42-TWG3-EVIDENCE-TIER-DUAL-TRACK-RECOVERY-20260913
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: cbc2c7ca3157fa18e05483c0004fcb48a3a0cc87
dispatch_parent_commit: 3f38bd30c181d0cd5836a9a1a681d3305acdbb2b
mainline_job: JOB1
uses_2026_outcomes: false

use_skills: SKILLS/backup/SKILL.md, SKILLS/cleanup-research-artifacts/SKILL.md, SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/profit_sum/SKILL.md, SKILLS/release/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- RESULTS/JOB41_TWG3_FREE_ONLY_OFFICIAL_SOURCE_RECOVERY_20260913.md
- RESULTS/JOB41_TWG3_FREE_ONLY_OFFICIAL_SOURCE_CLOSURE_20260913.json
- MODEL/TW_G/TW_G3_INTEGRITY_REPAIR_CONTRACT.md
- MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv
- MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md
- DATA/Download/TWG3_EVIDENCE_TIER_DUAL_TRACK_RECOVERY_CONTRACT_20260913.md on gpt-dispatch (GPT-approved task delta)

target:
Replace the prior official-only source gate with the approved evidence-tier policy for this task, then execute dual-track recovery: (A) the 25 original-semantics source-gap slots plus same-family shortened valid intervals, and (B) the 11 semantic fail-closed slots using exact-original-semantics recovery only. Preserve the tuned 69-slot G architecture and keep spend at NT$0.

delta:
- Ingest `DATA/Download/TWG3_EVIDENCE_TIER_DUAL_TRACK_RECOVERY_CONTRACT_20260913.md` and follow it as the exact task-specific contract.
- Canonical source policy for JOB42 is `OFFICIAL_PREFERRED + VERIFIED_NON_OFFICIAL_FALLBACK`: Tier A official; Tier B auditable high-quality institutional/vendor/archive; Tier C high-quality third party requiring two genuinely independent evidence chains; Tier D research-only.
- Official overlap is used when available but is not a prerequisite when no official historical series exists. Do not count two mirrors sharing one upstream feed as independent evidence.
- Track A covers the 25 source-gap slots listed in the contract. Work source-family-first: certify/acquire/normalize once, then fan out to every legitimate consumer. While a family is open, fill shortened valid intervals of already-materialized slots when supported by the same certified source.
- Track B covers the 11 semantic gaps listed in the contract. Recover only exact original meaning. Sidecars/similar indicators may not inherit original slot identity or weight. P1.6 may be restored only if prior design evidence makes the exact swing/breakout semantics unique without outcome-based choice.
- Use three isolated research domains plus coordinator integration when supported: market/microstructure; fundamentals/macro; semantic recovery; coordinator owns independence/PIT certification, canonical promotion, replay and final manifest integration.
- Publish source certification, recovery matrices, updated integrity state where justified, deterministic replay, before/after slot-level and date-level coverage, and durable closure/reopen conditions.

boundaries:
- Total spend NT$0. No paid purchase, quote, subscription, paid trial, checkout or payment.
- No unauthorized access or anti-bot bypass.
- Preserve all 69 slots, weights, pool budgets, formulas, thresholds and G engine behavior. No new proxy inheritance.
- No source/formula choice based on downstream returns, PnL, 2026 outcomes or Job2 results.
- No Job2, allocation, sizing, NAV, optimization, alpha tuning, Monster50/Rapid20 redesign, release or performance research.
- Missing observations remain NA; do not relabel acquisition gaps as structural ineligibility to inflate coverage.
- Required scoped Backup before canonical mutation; Temporary Sweep/workspace hygiene before terminal checkpoint.
- Cleanup is not authorized by this dispatch. `SKILLS/cleanup-research-artifacts/SKILL.md` is inherited only as workflow context and may execute only after a separate explicit cleanup approval.

acceptance:
- All 25 source gaps are assessed once by source family; all 11 semantic gaps are audited against exact original semantics.
- Any Tier B/C canonical promotion satisfies the contract's PIT/provenance/independence/replay gates.
- No common-upstream double counting; no similar-proxy promotion into semantic-break slots.
- Newly promoted data has hashes, source lineage, valid intervals and deterministic replay.
- Report both slot counts and decision-date/valid-interval coverage before/after, including partial-history gaps among already-materialized slots.
- Frozen architecture/weights/thresholds/engine show zero intentional drift.
- Focused verification, workspace hygiene and Rule Audit pass or report precise blockers only.
- Push terminal checkpoint to main and publish terminal dispatch ACK.

completion: JOB42_TWG3_EVIDENCE_TIER_DUAL_TRACK_RECOVERY_COMPLETE | JOB42_TWG3_EVIDENCE_TIER_DUAL_TRACK_RECOVERY_BLOCKED | JOB42_TWG3_EVIDENCE_TIER_DUAL_TRACK_RECOVERY_FAILED
