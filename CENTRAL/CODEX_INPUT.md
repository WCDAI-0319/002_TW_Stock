status: COMPLETE
task_id: JOB55-G5-SOURCE-PIT-CLOSURE-20260913
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: efcd7bef6a391971d361f807ed2df371b178820a
dispatch_parent_commit: 57d7a04630e0af298ce0199581003b9a84fb94af
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB55

use_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- DATA/Download/JOB55_G5_SOURCE_PIT_CLOSURE_DESIGN_20260913.md on gpt-dispatch
- DATA/Download/JOB55_G5_SOURCE_PIT_CLOSURE_PLAN_20260913.md on gpt-dispatch
- RESULTS/JOB54_G_INFORMATION_EXPANSION_20260913.md; follow only its direct frozen-inventory/stage pointers needed for the exact 16 concepts
- MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md

target:
Close source/PIT eligibility for the exact frozen 16 JOB54 G5 information-expansion concepts. Produce a terminal closure ledger suitable for a later user decision on a G5 tournament. No candidate replacement, no G5 fitting, no model promotion.

delta:
- Work only on the exact 16 frozen JOB54 concepts; do not add or replace candidates after seeing source outcomes.
- Group work by source family. Read/acquire each source route once, then map that evidence to all relevant frozen candidates.
- Apply OFFICIAL_PREFERRED + VERIFIED_NON_OFFICIAL_FALLBACK and fail closed on unproven identity, semantics, archive coverage, PIT/vintage, or replay.
- Close for every row: source identity; semantic non-redundancy/canonical crosswalk; 2017-2025 archive coverage; dated release/vintage chain; decision-time available_at; deterministic replay.
- Every row must terminate as CERTIFIED, HARD_BLOCKED, or NEED_USER with reason and exact reopen condition.
- Use one compact machine-readable closure ledger as working state; stage artifacts reference its hash/evidence IDs instead of duplicating long narrative.
- Follow the authoritative JOB53 Reuse-First Agent Policy: resume useful same-domain agents with delta-only context. Use at most two source/research lanes plus one coordinator (or equivalent), and dispatch genuinely independent work in one parallel wave.
- Do not reread or summarize historical JOB39-JOB54 broadly. Follow exact pointers and open only the smallest artifact needed to support a specific source/semantic/PIT claim.
- Stage 0 freezes exact inventory and route/consumer map; Stage 1 closes source identity/archive; Stage 2 closes PIT/vintage/semantics/replay; Stage 3 produces terminal synthesis. Stage artifacts are durable but not user approval gates; continue automatically under the same RUNNING lock.
- Use focused checks between stages; reserve full rule audit/workspace hygiene/Temporary Sweep for terminal verification.
- Stop exploring a source family once all its frozen consumers have terminal classifications for the relevant gates.
- Do not fit, tune, score, or tournament any G5 model in JOB55.
- Terminal recommendation must be exactly one of G5_SOURCE_CLOSURE_READY_FOR_RESEARCH, G5_SOURCE_CLOSURE_NEEDS_USER_DECISION, G5_SOURCE_CLOSURE_NO_CERTIFIED_SERIES.

boundaries:
- 2026 remains completely sealed; reject any row dated 2026-01-01 or later.
- No canonical G/RED/G4 promotion or behavior change.
- No new concepts or replacement candidates.
- No purchase, vendor contact/inquiry, credentialed access, anti-bot bypass, or unauthorized paid route.
- No Job2, allocation, sizing, NAV, PnL, Profit_Sum, release, or portfolio optimization.
- No unrelated cleanup or governance refactor.

acceptance:
- Exact 16 JOB54 rows are preserved with stable IDs and no replacement.
- Each row has terminal CERTIFIED/HARD_BLOCKED/NEED_USER status.
- Closure ledger records candidate ID, concept/family, source identity/tier, semantic crosswalk/non-redundancy, 2017-2025 coverage, release/vintage/PIT evidence, available_at rule, replay path/hash if certified, terminal reason, and reopen condition.
- Any CERTIFIED row has deterministic 2017-2025 replay and no 2026 data.
- Shared source-family evidence is reused rather than duplicated.
- Stage 0-2 compact artifacts and Stage 3 terminal result are deterministic and hash-linked.
- No G5 model fitting or promotion occurs.
- Relevant focused tests/checks pass; terminal rule audit/workspace hygiene/Temporary Sweep pass or precise blockers are reported.
- CENTRAL/CURRENT_STATUS.md current truth and first Next Gate synchronize to JOB55 before terminal ACK.
- Push only the terminal main checkpoint, then publish matching gpt-dispatch terminal ACK.

completion: JOB55_G5_SOURCE_PIT_CLOSURE_COMPLETE | JOB55_G5_SOURCE_PIT_CLOSURE_BLOCKED | JOB55_G5_SOURCE_PIT_CLOSURE_FAILED
