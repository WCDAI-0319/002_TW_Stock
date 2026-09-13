status: COMPLETE
task_id: JOB56C-G5-IMMEDIATE-FREE-SOURCE-CLOSURE-20260913
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 10a923aaa7ff2ded4fbcf5b17deb4e8d01f8e8a8
dispatch_parent_commit: 8493e6ce6e0c04f9ed8cfae7be2d2338c0950786
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB56C

use_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- approved G5 clean-rebuild design already consumed
- RESULTS/JOB56B_G5_BROAD_FREE_DISCOVERY_20260913.md
- RESULTS/JOB56B_STAGE0_BROAD_DISCOVERY_FREEZE_20260913.json through RESULTS/JOB56B_STAGE5_BROAD_FAMILY_FREEZE_20260913.json
- JOB56B frozen 24-slot six-family discovery map and source-evidence registry
- MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md
- DATA/DATA_CATALOG.md
- DATA/SOURCE_MANIFEST.md
- DATA/derived/tw_g_job1/historical_daily_foundation_twg3_20260913/
- DATA/derived/tw_g_job48/taiex_close_2017_2025.csv; labels may be opened only after source/PIT/replay/dedup gates
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md

target:
Close as many JOB56B frozen G5 information candidates as possible using only free sources that are immediately accessible without application, email, manual approval, account review, licensing request, or user-supplied files. Do not discover new candidates and do not start JOB57.

delta:
- Preserve the frozen JOB56B 24 new slots and reopenable seed concepts exactly; no candidate replacement, expansion, or new phenomenon discovery.
- Source scope is restricted to immediately accessible free routes such as public direct downloads, public archives, open endpoints, and free APIs that can be retrieved now without user action or review.
- Explicitly EXCLUDE any route requiring form submission, email/contact, manual application, institutional approval, delayed access review, special license approval, or user-provided download. These routes are terminally classified EXCLUDED_USER_APPLICATION_SCOPE for JOB56C and do not become NEED_USER blockers.
- Paid data, paid credentials, anti-bot bypass, or unauthorized access remain prohibited.
- Prioritize already identified immediately accessible source families, including FRED/ALFRED, Chicago Fed, NY Fed, CBC/NDC public routes, Cboe routes that are genuinely public and rights-clear, and any other JOB56B frozen route that is directly retrievable now.
- Acquire and retain reproducible 2017-2025 raw bytes where available. Hash every accepted raw object and record source URL/identity, access class, observation semantics, release/vintage semantics, retrieval evidence, and rights status.
- For revision-prone series, require dated vintage or release evidence sufficient for causal historical replay. Current-value-only histories do not pass PIT certification merely because they cover 2017-2025 observations.
- Build causal available_at rules and deterministic replay paths using existing PIT/hash/as-of helpers and existing parsers where semantics match. Do not clone parser stacks unnecessarily.
- Apply semantic deduplication against TW-G3, seed concepts, and frozen JOB56B slots before any predictive screening.
- Only candidates that are CERTIFIED + DETERMINISTIC + semantically nonredundant may proceed to bounded screening. Only after roster/source/PIT/replay/dedup closure may future-downside labels be opened.
- Screening remains model-free and bounded under the approved JOB56 contract: chronological OOS, 20D/60D/120D downside association, 10/15/20% tail discrimination, sign/time stability, source-delay/missingness sensitivity, and single-year/event concentration; no SafetyScore fitting.
- Preserve the fixed READY gate: >=8 retained nonredundant SCREEN_PASS features, >=4 economic families, no family >50%, all retained features free-only, causal, CERTIFIED, DETERMINISTIC, and no 2026.
- Record exact terminal counts by family and candidate: CERTIFIED, REDUNDANT, HARD_BLOCKED_SOURCE/PIT/REPLAY, and EXCLUDED_USER_APPLICATION_SCOPE.
- If the gate is met, terminal recommendation is G5_INFORMATION_FOUNDATION_READY and stop for user authorization before JOB57. Otherwise terminal recommendation is G5_INFORMATION_FOUNDATION_INSUFFICIENT with exact residual blockers.
- Follow JOB53 Reuse-First policy; use at most two source/research lanes plus one coordinator; avoid broad repo rereads.
- At terminal run required audits/hygiene/Temporary Sweep and verify CODE/tw_g/engine.py remains byte-identical to JOB56C start.

boundaries:
- 2026 remains sealed.
- No new candidate discovery.
- No application/email/contact/manual approval workflow; exclude such sources for this job.
- No paid data or credentials.
- No G5 SafetyScore model fitting, calibration, tournament, promotion, JOB57/JOB58 execution, or canonical G replacement.
- No Job2, allocation, sizing, NAV, PnL, Profit_Sum, optimization, release, or strategy tuning.
- Do not modify canonical TW-G3 formulas, weights, thresholds, state behavior, or CODE/tw_g/engine.py.
- No unrelated cleanup or governance refactor.

acceptance:
- Frozen JOB56B candidate roster is reused without replacement or expansion.
- Every candidate/route is explicitly classified as immediately accessible, excluded application/manual-review scope, or failed source/PIT/replay/semantic closure.
- Every accepted source has reproducible retained raw bytes, stable hashes, source identity, rights/access evidence, 2017-2025 coverage, release/vintage treatment, causal available_at, deterministic replay, and no-2026 proof.
- Application/manual-review routes are excluded rather than left NEED_USER.
- Labels remain unopened until source/PIT/replay/dedup closure is complete.
- If screening runs, it is chronological, bounded, and model-free.
- Final READY/INSUFFICIENT obeys the unchanged 8-feature / 4-family / <=50%-family-share gate.
- CENTRAL/CURRENT_STATUS.md synchronizes to JOB56C terminal truth before terminal ACK.
- Relevant focused checks and terminal audits pass or precise blockers are recorded; engine remains byte-identical.
- Push only the terminal main checkpoint, then publish matching gpt-dispatch terminal ACK.

completion: JOB56C_G5_IMMEDIATE_FREE_SOURCE_CLOSURE_COMPLETE | JOB56C_G5_IMMEDIATE_FREE_SOURCE_CLOSURE_BLOCKED | JOB56C_G5_IMMEDIATE_FREE_SOURCE_CLOSURE_FAILED
