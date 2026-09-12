status: COMPLETE
task_id: JOB45-TWG3-FREE-ONLY-SEMANTIC-EQUIVALENT-RECOVERY-20260913
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 04f5b65413878d499cce32535721256b081aa69e
dispatch_parent_commit: 447ad187ce2f8e45e6e9052fa16d1e8a7bb10e42
mainline_job: JOB1
uses_2026_outcomes: false

use_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- RESULTS/JOB44_TWG3_ALL_ACTIONABLE_RECOVERY_SWEEP_20260913.md
- RESULTS/JOB44_TWG3_ACTIONABLE_QUEUE_20260913.json
- RESULTS/JOB44_TWG3_69_SLOT_INTERVAL_MATRIX_20260913.json
- RESULTS/JOB44_TWG3_SOURCE_FAMILY_ACTION_REGISTRY_20260913.json
- MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md
- MODEL/TW_G/TW_G3_INTEGRITY_REPAIR_CONTRACT.md
- MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv
- MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md
- DATA/Download/TWG3_FREE_ONLY_SEMANTIC_EQUIVALENT_RECOVERY_CONTRACT_20260913.md on gpt-dispatch (user-approved task delta)

target:
Reopen all 39 JOB44 HARD_BLOCKED TW-G3 rows under the user-approved semantic-equivalent substitution rule. Recover as many slots/intervals as possible using free sources while preserving each original slot's economic/market meaning, risk direction, pool role and weight. Execute all currently actionable free equivalent routes in this job; do not stop at exact-original unavailability or a provisional label.

delta:
- Ingest `DATA/Download/TWG3_FREE_ONLY_SEMANTIC_EQUIVALENT_RECOVERY_CONTRACT_20260913.md` and follow it as the exact task contract.
- Create canonical `MODEL/TW_G/TW_G3_SEMANTIC_EQUIVALENCE_POLICY.md` defining `EXACT_ORIGINAL`, `SEMANTIC_EQUIVALENT`, and `NEAR_PROXY_OR_DIFFERENT_CONSTRUCT`, including evidence/PIT/provenance/replay requirements and prohibition on outcome-selected definitions.
- Reopen every JOB44 `HARD_BLOCKED` row. The prior hard-block is not terminal because semantic equivalence is now an authorized reopen condition.
- Build a 39-row queue with `ACTIONABLE_NOW`, `CERTIFIED_EXACT`, `CERTIFIED_EQUIVALENT`, `HARD_BLOCKED_FREE_ONLY`, or `ACCESS_BLOCKED`.
- Targeted new free-source discovery is authorized because the semantic acceptance rule changed. Use source-family-first acquisition/normalization and fan out to all legitimate consumers.
- A substitute may be canonical only if it preserves construct identity, risk direction, compatible universe/population and timing, uses meaning-preserving deterministic transformations, has PIT/vintage/revision/provenance support, and deterministic replay.
- Different source/provider/formula implementation is allowed when the same construct is preserved. Near proxies or merely correlated constructs remain sidecars and cannot inherit slot identity/weight.
- Within-slot measurement implementation, unit conversion, rebasing, standardization, equivalent aggregation and publication-lag alignment may change when required for semantic equivalence and documented before performance inspection.
- Preserve slot identity, pool role, slot weights, pool budgets and G state/engine logic. No model redesign under JOB45.
- Use three independent domains plus coordinator when supported: A market/microstructure/P7, B fundamentals/macro/P4-P6, C semantic-equivalence/formula gaps. Coordinator alone promotes canonical state.
- If one candidate fails, record the rejection and continue to the next free equivalent candidate. Do not split residual actionable work into later jobs for convenience.
- Update source/integrity manifests, code and replay artifacts for certified substitutes; report before/after 69-slot state and P1-P7 date coverage.

boundaries:
- Total spend NT$0. No paid purchase, subscription, paid trial, checkout, payment, or paid-only source.
- Use public/authorized access only.
- Do not use returns, PnL, 2026 outcomes or Job2 results to choose sources, substitute definitions, formulas or mappings. Keep 2026 sealed as holdout during this work.
- No survivorship/revision/taxonomy look-ahead; missing values stay NA unless genuinely recovered.
- No slot-construct, slot-weight, pool-budget, G-threshold or G-engine changes under the semantic-equivalent label.
- Near proxies remain non-canonical.
- Perform scoped backup before canonical model/policy/manifest/code mutation as required by repository policy.
- Temporary Sweep/workspace hygiene before terminal checkpoint.

acceptance:
- All 39 JOB44 hard-blocked rows are adjudicated under semantic equivalence.
- Every currently actionable free exact/equivalent route is executed through certification or rejection; COMPLETE requires zero ACTIONABLE_NOW rows.
- Any promotion is explicitly `EXACT_ORIGINAL` or `SEMANTIC_EQUIVALENT` with semantic mapping, source lineage/provenance/hash, valid interval, PIT/vintage proof and deterministic replay.
- Near proxies remain research-only/sidecar.
- Publish the human result, 39-row final queue, equivalence registry, source-family registry, updated 69-slot interval/integrity matrix, canonical equivalence policy, justified manifest/code/data changes, replay evidence, before/after materialized count and P1-P7 coverage, remaining free-only blockers/reopen conditions, and zero-drift proof for weights/pool budgets/G engine.
- Focused rule audit/workspace hygiene pass or report precise blockers.
- Push terminal checkpoint to main and publish matching terminal dispatch ACK.

completion: JOB45_TWG3_FREE_ONLY_SEMANTIC_EQUIVALENT_RECOVERY_COMPLETE | JOB45_TWG3_FREE_ONLY_SEMANTIC_EQUIVALENT_RECOVERY_BLOCKED | JOB45_TWG3_FREE_ONLY_SEMANTIC_EQUIVALENT_RECOVERY_FAILED
