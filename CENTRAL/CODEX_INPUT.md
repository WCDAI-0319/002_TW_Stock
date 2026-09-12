status: COMPLETE
task_id: JOB41-TWG3-FREE-ONLY-OFFICIAL-SOURCE-RECOVERY-20260913
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: b112f23b6544bfff05aab4372cbc9f4d0f80a3cd
dispatch_parent_commit: 89bd3a0d3a70a35f1518e1374d739f48d8865f11
mainline_job: JOB1
uses_2026_outcomes: false

use_skills: SKILLS/backup/SKILL.md, SKILLS/cleanup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/profit_sum/SKILL.md, SKILLS/release/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- RESULTS/JOB39_TWG3_SOURCE_FAMILY_EXHAUSTION_20260913.json
- RESULTS/JOB40_TWSE_OFFICIAL_MINIMUM_BUNDLE_FEASIBILITY_20260913.md
- MODEL/TW_G/TW_G3_INTEGRITY_REPAIR_CONTRACT.md
- MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv
- MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md
- DATA/Download/TWG3_FREE_ONLY_OFFICIAL_SOURCE_RECOVERY_CONTRACT_20260913.md on gpt-dispatch (GPT-approved task delta)

target:
Perform one final FREE-ONLY, official-source, source-family-first recovery pass for unresolved TW_G3 2017-2025 source/PIT history. Reuse JOB39/JOB40 closure evidence; search only genuinely new free official routes. If a qualifying route is found, carry it through acquisition, PIT certification, fan-out to all legitimate consumers in that family, replay, and durable closure in this same task.

delta:
- Ingest `DATA/Download/TWG3_FREE_ONLY_OFFICIAL_SOURCE_RECOVERY_CONTRACT_20260913.md` and follow it as the exact task-specific contract.
- User decision is NT$0. Do not buy, subscribe, request a paid trial, accept/send quotes, send the JOB40 inquiry, or reopen paid Data E-Shop feasibility.
- JOB39 family exhaustion records are the anti-repeat baseline. Do not re-search previously exhausted endpoints/files merely because a different sensor depends on them.
- Reopen a family only for a genuinely new free official bulk/open-data/API/archive route or version, newly supplied official evidence, or a future explicit user authorization matching the recorded reopen condition.
- TWSE/TPEx is priority: search only new free official routes outside the already blocked MI_INDEX/T86 path and outside paid E-Shop. If one qualifies, process all legitimate TWSE/TPEx consumers together; do not repeat provider research per sensor.
- Apply the same rule to TAIFEX, MOPS/XBRL, MOEA/MOF, FSC, CBC, DGBAS and US public families. Commercial/structured original-semantic gaps remain `COMMERCIAL_REQUIRED` unless a genuinely new free official original-semantic source is found.
- A discovered route is not enough. Validate authoritative provenance, free reproducible access, frozen semantics, 2017-2025 coverage/valid interval, PIT/release timing, and retention provenance. If valid, acquire/normalize once and fan out all legitimate family consumers before closure.
- For each reopened family write durable machine-readable closure evidence with route(s) assessed, consumers, artifacts/hashes, valid intervals, unresolved gaps, closure_state and reopen_condition.
- Use `EXHAUSTED_NO_NEW_FREE_ROUTE` to prevent future repeated search when no qualifying new route exists.
- Preserve missing rows as NA and semantic fail-closed boundaries from JOB38. Do not weaken contracts to improve coverage.

boundaries:
- Official FREE sources only for canonical recovery. Unofficial mirrors may not become source truth.
- No paid products, quote, subscription, payment, paid account or paid trial; total acquisition spend NT$0.
- Do not bypass Anti-DDoS/anti-bot controls.
- Preserve all 69 slots, weights, pool budgets, formulas, thresholds, semantic contracts and G engine behavior.
- P2.3/P6.7 remain the only approved proxy inheritances; sidecar/semantic-break series may not occupy original slots unless original semantics are truly recovered.
- Do not intentionally modify CODE/tw_g/engine.py. If an edit appears necessary, stop and report first.
- No 2026 outcomes or downstream PnL/performance in source decisions.
- No Job2, Monster50/Rapid20 alpha changes, allocation, sizing, NAV, optimization, release or performance work.
- Do not convert acquisition gaps into structural ineligibility merely to raise coverage.

acceptance:
- JOB39/JOB40 evidence is reused rather than repeated.
- Every reopened family has an explicit reopen reason and is handled source-family-first with no A/B/C sensor-by-sensor repeated discovery/acquisition/parsing.
- Every newly found qualifying free official route is completed through acquisition, PIT certification and fan-out in the same task.
- Families with no qualifying new route receive durable `EXHAUSTED_NO_NEW_FREE_ROUTE` or another precise terminal closure with reopen condition.
- Updated TW_G3 source/PIT artifacts, if any, preserve frozen semantics, exact valid intervals and NA for missing history.
- Frozen G engine/weights show zero intentional drift.
- Required scoped Backup exists before mutation; applicable focused tests/replay, workspace hygiene and Rule Audit pass or report only precise external blockers.
- Push terminal checkpoint to main and publish terminal dispatch ACK.

completion: JOB41_TWG3_FREE_ONLY_OFFICIAL_SOURCE_RECOVERY_COMPLETE | JOB41_TWG3_FREE_ONLY_OFFICIAL_SOURCE_RECOVERY_BLOCKED | JOB41_TWG3_FREE_ONLY_OFFICIAL_SOURCE_RECOVERY_FAILED
