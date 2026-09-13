status: COMPLETE
task_id: JOB56R-G5-INFORMATION-DISCOVERY-REPAIR-20260913
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 39e68791a0f8b5d10cadb8204f2afd9f5d01c39b
dispatch_parent_commit: 6e291dfbccfb9fc4c56a91ac55fe9e1b577f43da
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB56R

use_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- approved G5 clean-rebuild design already consumed from gpt-dispatch DATA/Download/G5_CLEAN_REBUILD_DESIGN_20260913.md
- approved JOB56 implementation plan already consumed from gpt-dispatch DATA/Download/JOB56_G5_INFORMATION_FOUNDATION_PLAN_20260913.md
- RESULTS/JOB56_G5_INFORMATION_FOUNDATION_20260913.md
- RESULTS/JOB56_STAGE0_G5_INFORMATION_FREEZE_20260913.json
- CODE/tw_g/run_job56_g5_information_foundation.py
- CODE/tw_g/g5_foundation.py
- MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md
- DATA/DATA_CATALOG.md
- DATA/SOURCE_MANIFEST.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md

target:
Repair the JOB56 implementation defect that skipped the approved pre-label free-only information-discovery stage, then rerun the JOB56 information-foundation pipeline under the already approved G5 contract. Do not start JOB57.

root_cause:
- JOB56 terminal evidence reported zero new discoveries, but the runner's frozen_rows() hard-codes only the original 16 concepts and Stage 0 hard-codes candidate_count=16/new_discovery_count=0.
- No actual bounded discovery provider/search path exists before freeze.
- run(..., through_stage=N) does not stop at N and writes later-stage artifacts anyway.
- Therefore JOB56's INSUFFICIENT result establishes only that the hard-coded old roster was insufficient; it does not establish exhaustion of the approved free-only discovery budget.

delta:
- Treat this as a bounded repair of JOB56, not a new G architecture and not a new model-research phase.
- TDD is mandatory: first add failing tests reproducing (1) missing new-discovery execution, (2) ignored through_stage boundary, and (3) silent zero-discovery closure without per-family search evidence. Verify each test fails for the expected reason before production changes.
- Replace the hard-coded Stage-0-only roster path with a deterministic pre-label discovery interface. Seed the original audited concepts, then actually execute bounded free-only discovery before inventory freeze.
- New discovery budget remains exactly: maximum 24 genuinely new candidates total, maximum 4 per provisional economic family. Do not fill quotas mechanically; zero is valid only with auditable search/exhaustion evidence.
- Cover the approved economic phenomena at minimum: credit/liquidity, positioning/leverage, market internals, global transmission, macro leading, volatility/tail risk. Additional distinct families are permitted only within the same frozen budget.
- Discovery must finish before any future-downside label, event outcome, PnL, or downstream performance is opened. Freeze stable candidate IDs, family, thesis, expected risk direction, source family, access class, and discovery evidence; then hash the roster.
- If a family yields no qualifying candidate, record NO_QUALIFYING_DISCOVERY_FOUND plus compact evidence of searched free/public/application/user-supplied routes and rejection reasons. A bare empty result is not sufficient.
- Preserve free-only policy: PUBLIC_FREE, FREE_APPLICATION, or legally obtained USER_SUPPLIED_FREE. Paid commercial routes remain excluded. No purchase, paid credentials, anti-bot bypass, or unauthorized contact/action.
- After freeze, continue the already approved JOB56 funnel automatically: source/PIT/rights closure -> deterministic 2017-2025 replay -> semantic deduplication -> bounded chronological screening -> economic-family freeze -> READY/INSUFFICIENT.
- Reuse source-family evidence once across consumers and existing parsers/PIT helpers where semantics match. Do not create duplicate parser stacks.
- Make through_stage operational: --through-stage N must stop after N, must not write artifacts for N+1 or later, and must be covered by tests.
- Preserve the fixed readiness gate unchanged: >=8 retained nonredundant SCREEN_PASS features, >=4 economic families, no family >50%, every retained feature CERTIFIED + DETERMINISTIC with causal available_at, no paid data, no 2026.
- Failed candidates may not be replaced after source or predictive outcomes are observed.
- Follow JOB53 Reuse-First policy: at most two independent source/research lanes plus one coordinator; reuse same-domain context; no broad repo rereads.
- Use focused checks during stages. At terminal run required rule audit, workspace hygiene, Temporary Sweep, and verify CODE/tw_g/engine.py remains byte-identical to JOB56R start.
- Terminal recommendation remains exactly G5_INFORMATION_FOUNDATION_READY or G5_INFORMATION_FOUNDATION_INSUFFICIENT.

boundaries:
- 2026 remains completely sealed.
- No G5 SafetyScore fitting, calibration, architecture tournament, promotion, JOB57/JOB58 execution, or canonical G replacement.
- No Job2, allocation, sizing, NAV, PnL, Profit_Sum, portfolio optimization, or strategy-parameter tuning.
- Do not weaken source/PIT/semantic/replay gates or the 8-feature/4-family readiness gate to force success.
- No unrelated cleanup or governance refactor.

acceptance:
- Failing regression tests are demonstrated before the repair, then pass after the minimal fix.
- Stage 0 actually invokes bounded discovery rather than returning only a hard-coded 16-row roster.
- Stage 0 artifact records seed_count, new_discovery_count, per-family discovery counts, inventory hash, and explicit proof label_access_before_freeze=false.
- Every zero-discovery family has auditable NO_QUALIFYING_DISCOVERY_FOUND evidence; every discovered candidate has stable discovery/source evidence.
- --through-stage 0 produces no Stage 1+ outputs; analogous boundaries hold for other N.
- Inventory is frozen before any predictive label access; no post-outcome replacement occurs.
- The complete repaired pipeline reaches a fresh evidence-backed READY or INSUFFICIENT conclusion.
- If INSUFFICIENT, the result may now be described as bounded free-only discovery exhaustion under the frozen JOB56R search budget, with exact residual source/access blockers.
- CENTRAL/CURRENT_STATUS.md is synchronized to JOB56R terminal truth and first Next Gate before terminal ACK.
- Push only the terminal main checkpoint, then publish matching gpt-dispatch terminal ACK.

completion: JOB56R_G5_INFORMATION_DISCOVERY_REPAIR_COMPLETE | JOB56R_G5_INFORMATION_DISCOVERY_REPAIR_BLOCKED | JOB56R_G5_INFORMATION_DISCOVERY_REPAIR_FAILED
