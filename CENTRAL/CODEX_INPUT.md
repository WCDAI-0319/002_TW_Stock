status: COMPLETE
task_id: JOB38-TWG3-INTEGRITY-REPAIR-20260912
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 177baec428f4be2b2c99cc26f3df03bef4b67d80
dispatch_parent_commit: 16016ccc67d25be518f50e4c77d6f8357198d1d9
mainline_job: JOB1
uses_2026_outcomes: false

use_skills: SKILLS/backup/SKILL.md, SKILLS/cleanup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/profit_sum/SKILL.md, SKILLS/release/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md
- DATA/derived/tw_g_job1/historical_daily_foundation_job37b_20260912/sensor_source_certification_matrix.csv
- DATA/Download/TW_G3_INTEGRITY_REPAIR_CONTRACT_20260912.md on gpt-dispatch (GPT-approved task delta; ingest/promote to canonical main documentation before implementation)
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md
- CODE/tw_g/sources.py
- CODE/tw_g/materialize.py
- CODE/tw_g/run_historical_foundation.py
- CODE/tw_g/engine.py only as frozen behavior reference; do not intentionally modify
- tests/test_tw_g_sources.py
- tests/test_tw_g_materialize.py
- tests/test_tw_g_engine.py
- tests/test_tw_g_pit.py

target:
Repair semantic/source/PIT integrity of the existing tuned 69-slot TW-G without redesigning or retuning G. TW_G3 is an integrity-clean version of the existing architecture, not a new Core-only model.

delta:
- First ingest DATA/Download/TW_G3_INTEGRITY_REPAIR_CONTRACT_20260912.md and promote its approved delta into a canonical MODEL/TW_G integrity contract/manifest owner following repo conventions. Do not treat gpt-dispatch as canonical model truth after promotion.
- Preserve all 69 original sensor slots and original weights. Add/maintain two independent per-slot statuses: semantic integrity and source/PIT integrity. Semantic completeness and data completeness must never be collapsed into one status.
- Add a machine-readable 69-slot integrity manifest carrying at least: pool, sensor_id, original_semantics, original_weight, current_series_id, lineage_kind, semantic_integrity, source_pit_integrity, valid_from, valid_to, repair_action, evidence/source pointer.
- Default rule: any sensor not explicitly listed in the approved exception registry keeps original semantics/formula/weight; work is source/PIT completion only.
- Restore/fail-close semantic-break slots exactly as approved: P3.9, P4.4b, P5.2, P5.4, P5.6, P5.7. Current replacement series may remain sidecar evidence where useful but must not silently occupy the original tuned slot.
- Preserve explicitly allowed proxy inheritance for P2.3 and P6.7, with source/PIT certification tracked separately.
- Keep P5.9, P6.8, P7.10 current near-proxy series as sidecar only unless original semantics are reproducibly recovered; otherwise original slot remains fail-closed NA.
- Repair/clarify P1.6, P1.16, P6.6, P7.6 exactly per approved contract: recover P1.6 exact semantics or fail-close; narrow P1.16 semantic label without retuning formula; repair P6.6 toward original consumer semantics without retuning; record P7.6 hedge-contamination limitation without redesigning its frozen formula.
- Add focused regression tests before/with implementation so semantic-break replacements cannot inherit original slots without explicit approval and frozen engine invariants remain unchanged.
- After semantic integrity is protected, continue historical 2017-2025 PIT completion by bounded dependency/source-family units. Use focused verification between units; reserve full-system/full-ledger replay for phase/terminal gates or dependency-required cases.
- For every missing interval distinguish STRUCTURAL_NOT_ELIGIBLE from ACQUISITION_OR_MATERIALIZATION_GAP. Do not shrink coverage denominators merely because current materialization begins late.
- Produce a terminal audit that reports: 69-slot semantic status, source/PIT valid intervals, structural vs acquisition gaps, approved proxies, sidecar proxies, unresolved fail-closed slots, materialized counts, and explicit zero-drift proof for frozen G behavior.

boundaries:
- This is explicit authorization for a new Job1 TW-G integrity-repair task after the prior Job37B user stop; it is not authorization to resume Job37B indiscriminately.
- Do not use 2026 outcomes or any downstream PnL/performance to select sources, replacements, formulas, thresholds, weights, or repair actions.
- Do not reduce the model to 28/27/26 Core sensors. Do not add a Stage Engine or new family scoring layer.
- Do not retune sensor weights, pool budgets, PoolRisk, percentiles, coverage/confidence, velocity/acceleration, Yellow/Orange/Red, Pressure, Single-Pool Collapse, Cross-Pool Fast Red, P1xP3 coupling, or Recovery Wave 2.
- Do not intentionally modify CODE/tw_g/engine.py. If a nonbehavioral edit becomes unavoidable, stop and report before doing it.
- Do not change Monster50, Rapid20 alpha logic, allocation, NAV, release logic, or Job2. Job2 remains unauthorized; 2026 remains sealed.
- Do not convert acquisition gaps into structural ineligibility to inflate coverage.
- Do not delete prior Job37B evidence; retain provenance for accepted and sidecar series.
- Follow current executor PENDING/Continue/Stop governance. Use bounded source-family units; parallelism only for genuinely independent scopes with no shared write contention.

acceptance:
- Required scoped Backup exists before mutation.
- Canonical TW_G3 integrity contract exists on main and matches the approved dispatch delta.
- Machine-readable integrity manifest covers 69/69 original slots with separate semantic and source/PIT statuses.
- P3.9/P4.4b/P5.2/P5.4/P5.6/P5.7 semantic breaks are restored to original semantics or fail-closed NA; unapproved replacements do not occupy original tuned slots.
- P2.3 and P6.7 approved proxy inheritance is explicit and traceable.
- P5.9/P6.8/P7.10 near proxies remain sidecar unless original semantics are recovered.
- P1.6/P1.16/P6.6/P7.6 treatment matches the approved integrity contract without model retuning.
- Historical PIT repair reports real valid intervals and distinguishes structural from acquisition/materialization gaps.
- Frozen 69-slot weights and G engine behavior are unchanged; invariant/snapshot tests prove zero intentional drift.
- Focused TW-G tests pass; applicable workspace hygiene and Rule Audit pass with no unresolved conflict introduced by this task.
- Final result separates semantic completeness from data completeness and does not claim contract-complete == data-complete.
- Push terminal checkpoint to main and publish terminal dispatch ACK.

completion: JOB38_TWG3_INTEGRITY_REPAIR_COMPLETE | JOB38_TWG3_INTEGRITY_REPAIR_BLOCKED | JOB38_TWG3_INTEGRITY_REPAIR_FAILED
