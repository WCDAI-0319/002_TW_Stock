status: COMPLETE
task_id: JOB56B-G5-BROAD-FREE-DISCOVERY-20260913
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 1cb3e0c90ceb282c3ecc21ae97b2687480ce6a92
dispatch_parent_commit: 721fa606f5975682e671280c7d82bfea8a53bf77
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB56B

use_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- approved G5 clean-rebuild design already consumed
- RESULTS/JOB56R_G5_INFORMATION_DISCOVERY_REPAIR_20260913.md
- RESULTS/JOB56R_G5_INFORMATION_CANDIDATE_LEDGER_20260913.json
- CODE/tw_g/run_job56_g5_information_foundation.py
- CODE/tw_g/g5_foundation.py
- MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md
- DATA/DATA_CATALOG.md
- DATA/SOURCE_MANIFEST.md
- DATA/derived/tw_g_job1/historical_daily_foundation_twg3_20260913/
- DATA/derived/tw_g_job48/taiex_close_2017_2025.csv; labels may be opened only after roster/source/PIT/replay/dedup gates
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md

target:
Execute the user-authorized broader free-only G5 information discovery scope outside the retained local evidence set, then rerun the information-foundation funnel. Do not start JOB57.

delta:
- Preserve the approved G5 architecture, free-only policy, PIT discipline, 2026 seal, and fixed readiness gate.
- This task must perform real external public-source discovery across official portals, public archives, free APIs, and other auditable free institutional sources. If required external source discovery cannot be executed, terminate BLOCKED instead of claiming information insufficiency.
- Before external source lookup and before predictive label access, freeze exactly 24 NEW_DISCOVERY phenomenon slots: four economically distinct slots in each of six families: credit/liquidity, positioning/leverage, market internals, global transmission, macro leading, volatility/tail risk.
- Define each slot by economic observable, thesis, expected risk direction, family, and semantic crosswalk against existing TW-G3 information and the 16 seed concepts. Do not replace slots after source outcomes are observed.
- The existing 16 seed concepts remain eligible for broader free-source reopening and do not consume the 24 new slots.
- For each slot and reopenable seed, search a source ladder: official primary source first; then auditable free institutional/archive source; then VERIFIED_NON_OFFICIAL_FALLBACK when allowed by the source policy.
- Extend discovery beyond providers already named in JOB54-JOB56R. Taiwan and international public/institutional sources relevant to Taiwan market safety are both in scope.
- Do not use paid data or paid credentials. Free application/contact routes may be recorded NEED_USER when user action is required; do not perform external submissions automatically.
- For every slot with no qualifying source, record compact machine-readable evidence of routes checked, access/coverage/PIT/semantic findings, and terminal rejection reason. A bare zero-result record is insufficient.
- Batch by source family and reuse evidence IDs/hashes. Use at most two independent source/research lanes plus one coordinator under Reuse-First policy.
- Only after the 24-slot roster is frozen may source availability be inspected. Only after source/PIT/rights closure, deterministic 2017-2025 replay, and semantic deduplication are complete may future-downside labels be opened for bounded screening.
- Materialize only causal 2017-2025 decision-time panels with explicit observation/publication/vintage/available_at handling. Reuse existing PIT/hash/as-of helpers and parsers when semantics match.
- Deduplicate against TW-G3, the 16 seeds, and other new slots before screening. Semantic relabels do not count as independent features.
- Screening remains model-free and bounded: expanding chronological OOS; 20D/60D/120D future max-drawdown association; 10/15/20% tail discrimination; sign/time stability; source-delay and missingness sensitivity; single-year/event concentration. Permitted transforms remain level, delta_5, delta_20, training-only robust standardization, and training-only percentile/rank when semantically meaningful.
- Preserve the fixed READY gate unchanged: >=8 retained nonredundant SCREEN_PASS features, >=4 families, no family >50% of retained features, and every retained feature CERTIFIED + DETERMINISTIC with causal available_at, free-only access, and no 2026.
- Continue through the full foundation funnel under one RUNNING lock. If READY, stop at the user gate for JOB57. If INSUFFICIENT after successful external search, report exact counts and remaining NEED_USER/source blockers.
- Maintain one central candidate/slot ledger and one shared source-evidence registry; stage artifacts reference hashes/evidence IDs rather than repeating narrative.
- At terminal run required audits/hygiene/Temporary Sweep and verify CODE/tw_g/engine.py remains byte-identical to JOB56B start.

boundaries:
- 2026 remains sealed.
- No paid commercial data.
- No candidate replacement after source or predictive outcomes are observed.
- No G5 SafetyScore fitting, calibration, architecture tournament, promotion, canonical G replacement, JOB57/JOB58 execution, or Job2 work.
- No allocation, sizing, NAV, PnL, Profit_Sum, portfolio optimization, release, or strategy-parameter tuning.
- Do not modify canonical TW-G3 formulas, weights, thresholds, state behavior, or CODE/tw_g/engine.py.
- No unrelated cleanup or governance refactor.

acceptance:
- A 24-slot six-family NEW_DISCOVERY map is hash-frozen before external source lookup and label access; exactly four slots per required family and no post-result replacement.
- External public-source discovery is demonstrably executed beyond retained local evidence; if not executable, the task is BLOCKED rather than INSUFFICIENT.
- Every slot and reopenable seed has terminal source/search evidence with routes checked and reasons for certification, NEED_USER, redundancy, or rejection.
- Every retained candidate has stable ID/family/thesis, source identity/tier/access class, semantic crosswalk, 2017-2025 coverage, release/vintage treatment, causal available_at, deterministic replay path/hash, and explicit no-2026 proof.
- Shared source evidence is reused and semantic duplicates cannot receive multiple votes.
- Labels are not read until roster freeze + source/PIT/replay + dedup gates are complete.
- If screening runs, it is chronological, bounded, and model-free; no SafetyScore/model/tournament artifact is fit or promoted.
- Final completed recommendation is exactly G5_INFORMATION_FOUNDATION_READY or G5_INFORMATION_FOUNDATION_INSUFFICIENT; inability to perform the required external discovery uses lifecycle BLOCKED.
- READY/INSUFFICIENT obeys the unchanged 8-feature / 4-family / <=50%-family-share gate.
- CENTRAL/CURRENT_STATUS.md synchronizes to JOB56B terminal truth before terminal ACK.
- Relevant focused checks and terminal audits pass or precise blockers are recorded; engine remains byte-identical.
- Push only the terminal main checkpoint, then publish matching gpt-dispatch terminal ACK.

completion: JOB56B_G5_BROAD_FREE_DISCOVERY_COMPLETE | JOB56B_G5_BROAD_FREE_DISCOVERY_BLOCKED | JOB56B_G5_BROAD_FREE_DISCOVERY_FAILED
