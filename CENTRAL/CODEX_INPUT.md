status: COMPLETE
task_id: JOB54-G-INFORMATION-EXPANSION-20260913
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 233727657f82b81ac352c19722c54d6391f8b37b
dispatch_parent_commit: 6b73f688476259357a06618acf866c622d3305f1
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB54

use_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- DATA/Download/JOB54_G_INFORMATION_EXPANSION_DESIGN_20260913.md on gpt-dispatch
- DATA/Download/JOB54_G_INFORMATION_EXPANSION_PLAN_20260913.md on gpt-dispatch
- RESULTS/JOB52_STAGE6_G4_TERMINAL_20260913.md; follow only its direct Stage 0-5 pointers needed for frozen labels/baseline
- MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md

target:
Determine whether genuinely new, PIT-auditable information can add incremental market-safety / crash-risk value beyond the existing TW-G3 / JOB52 research baseline. This is an information-expansion job, not another broad model search. Close source/PIT semantics first, test incremental information with one frozen diagnostic protocol, and return whether a later G5 tournament is justified.

delta:
- Execute the approved JOB54 design and plan exactly.
- Apply the authoritative Reuse-First Agent Policy: reuse same-lineage/domain agents when supported; continuation prompts are delta-only; do not spawn a new agent merely for stage/fold/candidate/substep changes; when multiple genuinely independent new workers are required, dispatch them in one parallel wave; replacements use compact task-local batons instead of replaying full history.
- Stage 0 freezes the baseline, labels, chronological folds, release-lag rules, one common diagnostic probe protocol, quantitative incremental-information gate, and search budget before inspecting new-family predictive outcomes.
- Research four economic information families: Credit/Liquidity; Positioning/Market Internals; Global Transmission; Macro Leading.
- Stage 1 performs semantic/source inventory and freezes at most 16 acquisition candidates total, at most 4 per family. Classify every plausible row as NEW_INFORMATION_CANDIDATE, REDUNDANT_WITH_EXISTING_G, PIT_OR_SOURCE_BLOCKED, or RESEARCH_ONLY before outcome testing.
- A different vendor/ticker/transform is not new information if the economic concept is already represented by existing G inputs. De-duplicate semantically before outcome scoring.
- Stage 2 retrieves only free/public/auditable historical data under OFFICIAL_PREFERRED + VERIFIED_NON_OFFICIAL_FALLBACK, preserves raw evidence/source hashes, reconstructs decision-time availability with release/vintage lags, fails closed on uncertain PIT semantics, and materializes at most 12 PIT-eligible new series. Do not replace failed candidates with new ones after the Stage-1 freeze.
- Stage 3 uses exactly the frozen probe protocol for all survivors. Compare frozen baseline, baseline + one new series, and baseline + one economic-family representation. No per-family architecture search, bespoke hyperparameter tuning, or threshold moving after outcomes are observed.
- Evaluate dense 20/60/120-session downside ranking/calibration, deterioration/transition discrimination, 1-20 and 21-40 pre-peak contribution, calm false-warning burden, fold stability, leave-one-major-event sensitivity, and incremental contribution/redundancy relative to existing G inputs.
- A single spectacular crash episode is insufficient. A surviving family must pass the pre-frozen incremental-information gate, PIT/source gate, and robustness review.
- Stage 4 independently reviews PIT/source claims, candidate-budget integrity, no replacement-after-failure, no outcome-informed gate changes, and 2026 exclusion; then publishes a compact family-level terminal synthesis.
- Stage artifacts are durable but compact and are not approval gates. Prefer machine-readable matrices/configs plus short summaries. After each stage, continue automatically under the same RUNNING lock unless a genuine blocker exists.
- No G5 model tournament runs inside JOB54. JOB54 can only decide whether enough new information exists to justify a later user-authorized G5 research job.
- Terminal recommendation must be exactly one: G5_INFORMATION_EXPANSION_READY, G5_INFORMATION_EXPANSION_NEEDS_SOURCE_CLOSURE, or G5_INFORMATION_EXPANSION_NO_INCREMENTAL_SIGNAL.

boundaries:
- 2026 remains completely sealed; reject any row or outcome dated 2026-01-01 or later.
- No canonical TW-G3/RED/G4/G5 promotion and no production engine behavior change.
- No Job2, allocation, sizing, NAV, strategy PnL, Profit_Sum, release, or downstream portfolio optimization.
- Do not use Monster50/Rapid20 outcomes to select information families.
- No purchase, quote acceptance, anti-bot bypass, unverifiable narrative labels, or revised future knowledge treated as contemporaneous history.
- Do not reopen broad G4 architecture search or expand candidate count after Stage-1 freeze.
- Do not perform unrelated cleanup or governance refactors.

acceptance:
- Stage 0 freezes and hashes the probe protocol, labels/folds, release-lag rules, quantitative incremental gate, and acquisition budget before new-family outcome inspection.
- Stage 1 produces a compact semantic/source matrix across all four families and freezes <=16 acquisition candidates, <=4 per family, with explicit redundancy/PIT classifications.
- Stage 2 records raw/source hashes, publication/vintage/release evidence, causal availability, deterministic replay, and materializes <=12 PIT-eligible new series; failed candidates are not backfilled.
- Focused tests cover 2026 rejection, release lags/vintages, no ex-post leakage, training-fold-only transforms, candidate freeze integrity, same-protocol enforcement, and deterministic replay.
- Stage 3 publishes comparable baseline vs series/family incremental metrics for dense downside targets, event warning contribution, false-warning burden, fold stability, leave-one-event sensitivity, and redundancy.
- Stage 4 publishes a family-level certified/non-certified, redundant/non-redundant, incremental/non-incremental, stable/fragile verdict and exactly one allowed terminal recommendation.
- No G5 tournament/model promotion, Job2 work, or 2026 use occurs.
- Reuse-first agent behavior is followed where runtime support exists; no cascade of new agents for stage/fold/candidate changes.
- Relevant tests, rule audit, workspace hygiene and required Temporary Sweep pass or precise blockers are reported.
- CENTRAL/CURRENT_STATUS.md and Next Gate synchronize to JOB54 before terminal ACK.
- Push only the terminal main checkpoint, then publish matching gpt-dispatch terminal ACK.

completion: JOB54_G_INFORMATION_EXPANSION_COMPLETE | JOB54_G_INFORMATION_EXPANSION_BLOCKED | JOB54_G_INFORMATION_EXPANSION_FAILED
