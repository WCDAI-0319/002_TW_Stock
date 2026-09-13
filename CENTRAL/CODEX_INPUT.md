status: COMPLETE
task_id: JOB50-TWG-RED-PREPEAK-REEVALUATION-20260913
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: c06d30ea67ed133f8c29a26e5c6341c9c457538c
dispatch_parent_commit: 39e4f79d1e08a29f414bc89aba558a5ac48a1944
mainline_job: JOB1
uses_2026_outcomes: false

use_skills: SKILLS/research/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/research/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- DATA/Download/JOB50_TWG_RED_PREPEAK_REEVALUATION_CONTRACT_20260913.md on gpt-dispatch
- DATA/Download/JOB50_TWG_RED_PREPEAK_REEVALUATION_PLAN_20260913.md on gpt-dispatch
- RESULTS/JOB48_TWG_RED_LINE_RECOVERY_AND_RESUME_20260913.md
- RESULTS/JOB48_TWG_RED_LINE_COMPARISON_20260913.json
- RESULTS/JOB48_TWG_RED_TIMING_20260913.csv
- DATA/derived/tw_g_job48/red_event_registry_2017_2025.csv
- CENTRAL/CURRENT_STATUS.md

target:
Re-evaluate the frozen JOB48 Champion, Challenger A, and Challenger B RED outputs using the user-approved pre-peak event-level objective. RED success means warning before the ex-post market peak of a later >=15% / >=20% crash episode, not merely predicting a large drawdown inside a fixed 20-day future window. This job is evaluation-only.

delta:
- Execute the approved JOB50 contract and plan exactly.
- Keep all JOB48 Champion/A/B daily signal series frozen. Do not tune, retrain, refit, search thresholds, or change features.
- Use the ex-post event peak only as an evaluation anchor. It must never enter any model feature or decision-time input.
- Primary pre-peak success window is strictly 1-20 trading days before an eligible major/severe event peak. Also report 21-40-day extended warning and >40-day very-early precursor separately.
- Peak-day/post-peak RED is not a pre-peak hit; classify it separately as late/protective behavior.
- Primary OOS scoring uses eligible major/severe peaks in JOB48 chronological test years 2020-2025. The 2018 major event is descriptive/warm-up only. The 2021 10-15% correction is diagnostic only.
- Classify contiguous RED episodes into PREPEAK_PRIMARY, PREPEAK_EXTENDED, VERY_EARLY_PRECURSOR, POSTPEAK_PROTECTIVE, CORRECTION_ESCALATION, or UNATTACHED_FALSE. Do not mechanically count all non-primary RED days as false.
- For each model report per-event first/closest RED lead, pre-peak hit recall, extended recall, index distance from future peak, remaining avoidable peak-to-trough drawdown, post-peak-only misses, unattached false episodes/days, correction escalation, persistence and whipsaw.
- Re-evaluate Champion/A/B only; C remains sensitivity-only and does not need winner scoring here.
- Output exactly one evidence recommendation: PREPEAK_EVIDENCE_SUPPORTS_B_NEXT_HYPOTHESIS, PREPEAK_EVIDENCE_SUPPORTS_CHAMPION_RETENTION, or PREPEAK_EVIDENCE_INCONCLUSIVE.
- A may be marked RESEARCH_PATH_CLOSED only if frozen evidence shows no credible pre-peak advantage versus champion and materially greater warning burden.
- Continue through all executable JOB50 work to terminal state. Do not stop on a progress-only update. If runtime interruption forces a nonterminal stop, state it explicitly and preserve the existing RUNNING lock for Continue; do not imply background execution.

boundaries:
- No model tuning/retraining/refitting/search or canonical RED promotion.
- No changes to TW-G weights, formulas, thresholds, routes, state semantics, Yellow/Orange/Recovery, or `CODE/tw_g/engine.py` behavior.
- No new sensors or source recovery.
- No Monster50/Rapid20 outcomes, PnL, allocation, sizing, NAV, Job2, release, or performance conclusions beyond this RED evaluation.
- 2026 remains completely sealed; reject any input row dated 2026-01-01 or later.
- Do not mutate JOB48 result/data artifacts.
- Do not auto-authorize a follow-up tuning job. Terminal result must return to a user decision gate.

acceptance:
- Frozen JOB48 input paths/hashes are recorded before evaluation.
- Deterministic pre-peak evaluator has focused tests proving strict pre-peak and episode-classification semantics.
- OOS primary event set is clearly separated from 2018 warm-up and 2021 correction diagnostic.
- Champion/A/B event-level matrix and summary are published with the required timing and false-warning metrics.
- Outputs are deterministic on replay and contain no 2026 rows.
- Terminal human result explains whether existing evidence supports retaining Champion, testing a B-derived next hypothesis, or remaining inconclusive; it does not promote any model.
- Relevant tests, rule audit, and workspace hygiene pass or blockers are reported precisely.
- CURRENT_STATUS is updated only at terminal with the evidence conclusion and next user gate.
- Push terminal checkpoint to main and publish matching terminal dispatch ACK.

completion: JOB50_TWG_RED_PREPEAK_REEVALUATION_COMPLETE | JOB50_TWG_RED_PREPEAK_REEVALUATION_BLOCKED | JOB50_TWG_RED_PREPEAK_REEVALUATION_FAILED
