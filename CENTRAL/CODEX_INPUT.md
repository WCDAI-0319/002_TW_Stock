status: COMPLETE
task_id: JOB56-G5-INFORMATION-FOUNDATION-20260913
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: fe07d41a61247bce17134278a2d87ed0ca72637e
dispatch_parent_commit: b005334c4eb8201678dc5dbc948d515bc0c75b1d
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB56

use_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- DATA/Download/G5_CLEAN_REBUILD_DESIGN_20260913.md on gpt-dispatch; this dispatch records the user's completed written-spec approval and supersedes the file header's earlier pending-review status
- DATA/Download/JOB56_G5_INFORMATION_FOUNDATION_PLAN_20260913.md on gpt-dispatch
- RESULTS/JOB55_G5_SOURCE_PIT_CLOSURE_LEDGER_20260913.json
- MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md
- DATA/DATA_CATALOG.md
- DATA/SOURCE_MANIFEST.md
- DATA/derived/tw_g_job1/historical_daily_foundation_twg3_20260913/; read only exact manifest/ledger material required for a candidate/source claim
- DATA/derived/tw_g_job48/taiex_close_2017_2025.csv; evaluation-label authority only after Stage 0 inventory freeze
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md

target:
Build and freeze the free-only, PIT-auditable 2017-2025 G5 information/economic-family foundation defined by the approved G5 clean-rebuild design. JOB56 ends at information/family readiness. Do not fit, tournament, or promote a G5 Safety model.

delta:
- Treat JOB56 as one consolidated job with internal stages; stages are not user approval gates and should continue automatically under the same RUNNING lock unless a genuine user-dependent blocker makes terminal classification impossible.
- Consume the gpt-dispatch design/plan ingress first under WORKSPACE_POLICY; do not leave a main-side DATA/Download dependency.
- Freeze the candidate inventory before opening predictive future-downside labels. Seed from audited TW-G3 information plus JOB54/JOB55 concepts. Permit at most 24 genuinely new free-only discoveries and at most 4 new discoveries per provisional economic family, all discovered before outcome inspection.
- New candidate origins may be TWG3_REQUALIFY, JOB54_55, NEW_DISCOVERY, or USER_SUPPLIED_FREE. Failed candidates are not replaced after source or predictive outcomes are known.
- Canonical source routes are free-only: PUBLIC_FREE, FREE_APPLICATION, or legally obtained USER_SUPPLIED_FREE. Paid commercial data is excluded. A free application/contact or user-supplied route without auditable local bytes may terminate NEED_USER; do not fabricate coverage.
- Apply OFFICIAL_PREFERRED + VERIFIED_NON_OFFICIAL_FALLBACK and fail closed on unresolved source identity, upstream provenance, rights, semantics, release/vintage, available_at, coverage, or deterministic replay.
- Batch source research/acquisition by source family and reuse stable evidence IDs/hashes across all candidate consumers. Stop a route once all its consumers are terminal for the relevant gate.
- Materialize only causal decision-time 2017-2025 panels. Reuse existing PIT/as-of/hash helpers and existing source parsers where semantics match; do not clone large parser logic or use observation dates as availability dates.
- Perform semantic deduplication before predictive screening. Exact relabels/duplicate economic phenomena cannot receive multiple votes merely because they have different source fields.
- Low-cost screening begins only after inventory freeze and uses expanding chronological OOS folds, future max-drawdown labels at 20/60/120 days, tail-risk discrimination at 10/15/20%, sign stability, source-delay/missingness sensitivity, and single-year/event concentration. This is information screening only, not a SafetyScore model fit.
- Screening transform roster is bounded to level, delta_5, delta_20, training-only robust standardization, and training-only percentile/rank when semantically meaningful. No open-ended transform search after outcomes are observed.
- READY gate is fixed: at least 8 retained nonredundant SCREEN_PASS features across at least 4 economic families, no family >50% of retained features, every retained feature CERTIFIED + DETERMINISTIC with causal available_at, no paid data, no 2026. Otherwise return INSUFFICIENT; do not weaken the gate post hoc.
- Maintain one central machine-readable candidate ledger as mutable state. Stage reports reference ledger/evidence hashes instead of duplicating mutable narrative.
- Follow the JOB53 Reuse-First Agent Policy. Resume useful same-domain workers with delta-only context; use at most two independent source/research lanes plus one coordinator (or equivalent) and avoid broad duplicate repo reads.
- Use focused checks between stages; full rule audit/workspace hygiene/Temporary Sweep only at terminal.
- Terminal recommendation is exactly G5_INFORMATION_FOUNDATION_READY or G5_INFORMATION_FOUNDATION_INSUFFICIENT.

boundaries:
- 2026 remains completely sealed; reject any observation, decision, label, or outcome dated 2026-01-01 or later.
- No paid commercial data purchase/use, paid credentials, anti-bot bypass, or unauthorized source-rights action.
- Do not modify CODE/tw_g/engine.py or canonical TW-G3 formulas, weights, thresholds, state behavior, or source manifest semantics except cataloging accepted new G5 evidence as separate foundation data.
- No G5 SafetyScore model fitting, architecture tournament, calibration, promotion, canonical G replacement, or JOB57/JOB58 execution.
- No Job2, allocation, sizing, NAV, PnL, Profit_Sum, release, portfolio optimization, or strategy-parameter tuning.
- No unrelated cleanup or governance refactor.

acceptance:
- Approved design and JOB56 plan are consumed and their scope preserved.
- Candidate inventory and discovery budget are frozen/hash-recorded before predictive label inspection; no post-outcome replacement occurs.
- Every retained candidate has stable ID, economic thesis/family, source identity/tier/access class, semantic crosswalk, 2017-2025 coverage, release/vintage treatment, causal available_at, deterministic replay path/hash, and explicit no-2026 proof.
- Shared source-family evidence is collected once and reused across consumers.
- Semantic duplicates/relabels cannot receive independent multiple votes.
- Stage 0-5 artifacts and central ledger are deterministic/hash-linked and compact.
- Screening is chronological, bounded, and model-free; no SafetyScore/G5 model artifact is fitted or promoted.
- Final recommendation obeys the fixed 8-feature / 4-family / <=50%-family-share readiness gate without post-hoc relaxation.
- DATA/DATA_CATALOG.md and DATA/SOURCE_MANIFEST.md are updated only for accepted durable evidence; CENTRAL/CURRENT_STATUS.md current truth and first Next Gate synchronize to JOB56 before terminal ACK.
- Relevant focused tests pass; terminal rule audit, workspace hygiene, and Temporary Sweep pass or precise blockers are recorded.
- CODE/tw_g/engine.py remains byte-identical to JOB56 start.
- Push only the terminal main checkpoint, then publish matching gpt-dispatch terminal ACK.

completion: JOB56_G5_INFORMATION_FOUNDATION_COMPLETE | JOB56_G5_INFORMATION_FOUNDATION_BLOCKED | JOB56_G5_INFORMATION_FOUNDATION_FAILED
