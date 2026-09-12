status: BLOCKED
task_id: JOB39-TWG3-SOURCE-FAMILY-EXHAUSTIVE-RECOVERY-20260913
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: c63cb68d834110d26cef54695ab05b6366eb70d0
dispatch_parent_commit: d83711342e1af33e6e9f00c750e6fb29df0604cd
mainline_job: JOB1
uses_2026_outcomes: false

use_skills: SKILLS/backup/SKILL.md, SKILLS/cleanup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/profit_sum/SKILL.md, SKILLS/release/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- MODEL/TW_G/TW_G3_INTEGRITY_REPAIR_CONTRACT.md
- MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv
- MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md
- DATA/Download/TW_G3_SOURCE_FAMILY_EXHAUSTIVE_RECOVERY_CONTRACT_20260913.md on gpt-dispatch (GPT-approved execution delta; ingest/promote the durable source-family closure rules/results to canonical main owners as appropriate)
- retained TW-G raw/cache/provenance and Job37/37B/38 evidence only as narrow reuse/evidence pointers; do not resume prior jobs indiscriminately

target:
Exhaustively recover and certify TW_G3 2017-2025 source/PIT coverage by source/provider family, not sensor-by-sensor. For every source family, inventory all 69-slot consumers first, reuse/acquire/parse once, fan out to every legitimate sensor, then close the family with durable exhaustion evidence so later jobs do not repeat the same source research.

delta:
- Ingest the approved source-family contract from gpt-dispatch/DATA/Download and use it as the task-specific execution contract.
- Build the exact source-family -> sensor/sidecar/backfill map from the current 69-slot integrity manifest plus existing source/materialization code before acquisition.
- Do not scope only to the 25 PENDING rows. Also inspect COMPLETE/PARTIAL rows with shortened valid intervals and classify each short interval as legitimate warm-up/structural eligibility or acquisition/materialization gap using positive evidence.
- Execute one bounded work unit per provider/source family. Within a family, inventory all endpoints/date holes/fields and retained cache first; then acquire missing history in a coordinated pass, normalize reusable source tables once, and fan out all legitimate sensors before leaving the family.
- Required family coverage includes at minimum: TWSE/TPEx; TAIFEX; MOPS/XBRL/company filings; MOEA; FSC; CBC; DGBAS; US public macro/rates/credit providers (FRED/ALFRED/Fed/Treasury/OFR, plus separate CBOE/Nasdaq provider families as applicable); and one commercial/structured-feed original-semantic exhaustion unit.
- TWSE/TPEx must consolidate the known Anti-DDoS issue at family level. First enumerate all required endpoints/date holes across its consumers and retained MI_INDEX/T86/MI_MARGN/listing/market-value/price/turnover cache. Make only authorized coordinated attempts within this family unit; if still blocked, emit one consolidated family blocker package and do not retry from another sensor path.
- A family-local blocker must not prematurely stop other independent authorized families. Continue all independent families and aggregate blockers at terminal review.
- For each family create durable machine-readable exhaustion evidence covering provider/endpoints, retained/acquired artifacts and hashes, date coverage, all consumers considered, materialized/backfilled sensors, sidecars, unsupported consumers/reasons, PIT certification, closure_state and reopen_condition.
- Closed source families must not be re-researched/re-downloaded/re-parsed in later sensor work unless a new official endpoint/file/version, newly supplied evidence, or explicit user authorization satisfies the recorded reopen condition.
- Preserve JOB38 semantic boundaries exactly: P2.3/P6.7 are the only approved proxy inheritances; semantic-break and sidecar-only series may not occupy original tuned slots; fail-closed original slots remain NA unless original semantics are reproducibly recovered.
- Update the canonical TW_G3 integrity/source certification outputs with final valid intervals and structural-vs-acquisition classifications, then run terminal replay/verification required by current policy.

boundaries:
- Source/PIT recovery only. Do not redesign or retune TW-G3.
- Preserve all 69 original slots, sensor weights, pool budgets, PoolRisk, percentile/coverage/confidence, velocity/acceleration, Yellow/Orange/Red, Pressure, collapse routes, P1xP3 coupling and Recovery Wave 2.
- Do not intentionally modify CODE/tw_g/engine.py. If an edit appears necessary, stop and report before doing it.
- No 2026 outcomes or downstream PnL/performance may affect source choice, replacement, formula, valid interval or closure classification.
- No Job2, Monster50/Rapid20 alpha changes, allocation, sizing, NAV, optimization, performance or release work.
- Do not convert missing history into STRUCTURAL_NOT_ELIGIBLE without positive contract/source evidence. Do not shrink coverage denominators to hide acquisition gaps.
- Do not bypass anti-bot/Anti-DDoS controls or use unauthorized scraping methods.
- Codex network acquisition must follow current workspace/data routing and stay inside RUN_TWO_ROOT; do not use Windows Downloads as staging.
- Follow current PENDING/Continue/Stop governance and bounded source-family execution. Parallelism is optional only for genuinely independent provider families without shared writes.

acceptance:
- Required scoped Backup exists before mutation.
- Source-family-to-consumer map covers all 69 original slots plus approved sidecars/backfills.
- Every required provider family reaches a durable closure classification and has machine-readable exhaustion evidence.
- Repeated A/B/C sensor-by-sensor acquisition/research of the same provider family is absent; retained normalized/raw artifacts are reused across all consumers.
- TWSE/TPEx blocker, if it persists, is consolidated once at family level after all required endpoints/date holes are inventoried; other independent families are still processed.
- COMPLETE/PARTIAL rows with short history are explicitly validated as warm-up/structural vs acquisition/materialization gaps, not assumed complete from label alone.
- Updated TW_G3 manifest/source certification reports exact 2017-2025 valid intervals, approved proxies, sidecars, fail-closed slots, and structural vs acquisition/materialization gaps.
- Frozen semantic contract, weights and G engine show zero intentional drift; focused family tests and applicable terminal replay/tests pass.
- Workspace hygiene and applicable Rule Audit finish with no unresolved conflict introduced by this task.
- COMPLETE only if every authorized family has terminal closure and none remains BLOCKED_EXTERNAL_UNRESOLVED. If external blockers remain after all other independent families are processed, publish BLOCKED with one consolidated blocker package per family.
- Push terminal checkpoint to main and publish terminal dispatch ACK.

completion: JOB39_TWG3_SOURCE_FAMILY_EXHAUSTIVE_RECOVERY_COMPLETE | JOB39_TWG3_SOURCE_FAMILY_EXHAUSTIVE_RECOVERY_BLOCKED | JOB39_TWG3_SOURCE_FAMILY_EXHAUSTIVE_RECOVERY_FAILED
