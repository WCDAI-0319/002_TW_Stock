status: COMPLETE
task_id: JOB48-TWG-TAIEX-CLOSE-RECOVERY-AND-RED-RESUME-20260913
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 4c5d901e420c15119cd2de988acf030b938cb9bb
dispatch_parent_commit: 81e4245d381bcae572613b30b4afe0897093e3d3
mainline_job: JOB1
uses_2026_outcomes: false

use_skills: SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- RESULTS/JOB47_TWG_RED_LINE_PREDICTIVE_TUNING_20260913.md
- DATA/Download/JOB48_TAIEX_CLOSE_RECOVERY_AND_JOB47_RESUME_CONTRACT_20260913.md on gpt-dispatch
- DATA/Download/JOB47_TWG_PREDICTIVE_EARLY_RISK_DESIGN_20260913.md on gpt-dispatch
- DATA/Download/JOB47_TWG_RED_LINE_IMPLEMENTATION_PLAN_20260913.md on gpt-dispatch
- MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md
- MODEL/TW_G/TW_G3_SEMANTIC_EQUIVALENCE_POLICY.md
- MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md
- MODEL/MODULE_CONTRACTS.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md

target:
Clear JOB47's explicit blockers, recover/certify a canonical free 2017-2025 TAIEX close panel, then immediately resume and complete the approved RED-first predictive study. Challenger A and B are formal winner-eligible; Challenger C is sensitivity-only and must not block A/B or canonical recommendation.

delta:
- Ingest `DATA/Download/JOB48_TAIEX_CLOSE_RECOVERY_AND_JOB47_RESUME_CONTRACT_20260913.md` as the task-specific user-approved delta.
- Recover a canonical TAIEX daily close panel for 2017-2025 with observation_date, positive close, available_at, provider/source identity, reference/path/URL, source tier, acquisition/as-of time, schema/units, revision/vintage treatment, and raw/extract hashes.
- Follow `OFFICIAL_PREFERRED + VERIFIED_NON_OFFICIAL_FALLBACK`. Attempt free public/authorized Tier A routes first; if unavailable/incomplete, exhaust targeted Tier B/C routes allowed by policy. Tier C requires two independent evidence chains. Tier D remains diagnostic only.
- Target only the TAIEX close/label dependency; do not restart broad 69-sensor discovery.
- Validate unique monotonic dates, coverage through 2025-12-31, no 2026 rows, anchor agreement across early/mid/late and stress periods, deterministic normalization/hash, and conservative available-at semantics.
- If close certification succeeds, continue without another stop: freeze the objective event registry and 5/20/60-day labels, run chronological 2020-2025 walk-forward, evaluate TW-G3 champion, tune Challenger A, train/evaluate Challenger B, run ablation/event-exclusion/false-RED/opportunity-cost analysis, and produce the terminal RED recommendation.
- A and B may use canonical TW-G3 decision-time ledger/state fields under existing PIT/available-at rules. They may not reach into uncertified raw sensor values merely to improve fit.
- Resolve Challenger C policy as follows: C is sensitivity-only. Run C5_STRICT from the five fully PIT_CERTIFIED slots and, where practical, C34_PROVISIONAL from all 34 observed/materialized slots with the 29 PIT_AMBER_EXPLICIT_GAP slots explicitly flagged. Neither C variant is winner-eligible; C34 must always be labeled PROVISIONAL_SENSITIVITY_ONLY.
- Preserve Green/Yellow/Orange/Recovery incumbent semantics; tune only RED. Preserve TW-G3 and `CODE/tw_g/engine.py` as immutable champion.
- Use the existing JOB47 `CLEAR_ROBUST_WIN` / `TRADEOFF_NOT_CLEAR_WINNER` / `NO_CLEAR_WINNER` terminal decision logic, but winner eligibility is A/B only.
- Continue all free authorized work in this one task. A failed source family or C sensitivity limitation must not stop A/B while another actionable path remains.
- If terminal status updates `CENTRAL/CURRENT_STATUS.md`, use Backup Skill before that governance-file mutation; ordinary research/model/data/code work does not broaden the backup trigger.
- Temporary Sweep/workspace hygiene before terminal checkpoint.

boundaries:
- Total spend NT$0; no purchase, subscription, quote-dependent paid route, paid trial, checkout, or paid-only data.
- Public/authorized access only; no anti-bot/anti-DDoS bypass or unauthorized credentials.
- 2026 remains sealed; reject any row >= 2026-01-01 for labels/features/model selection.
- No Monster50/Rapid20 PnL, alpha, hit rate, MFE/MAE, allocation, sizing, NAV, compounding, Job2, or portfolio outcomes in G tuning.
- No canonical RED/G promotion or release in this task; terminal winner is recommendation-only.
- Do not tune Yellow, Orange, Recovery, allocation, sizing, Crash Permission, or portfolio behavior.
- Do not relabel PIT_AMBER sensor slots as PIT_CERTIFIED.
- Do not let Challenger C block A/B completion.

acceptance:
- Canonical TAIEX close panel is either CERTIFIED with full provenance/hash/schema/available_at evidence or exhaustively BLOCKED with precise free-route reopen conditions.
- If close panel is CERTIFIED, the objective 2017-2025 event registry and 5/20/60-day labels are materialized and deterministic.
- A and B receive full chronological walk-forward and final diagnostic replay, with per-event RED timing/protection, 15%+/20%+ recall, false RED/opportunity cost, 10-15% correction discrimination, risk separation, ablation, event-exclusion and sensitivity evidence.
- C5/C34 are reported as sensitivity only and cannot alter the A/B winner decision.
- TW-G3 champion code shows zero intentional drift; 2026 and strategy-PnL leakage checks pass.
- Terminal result is one of CLEAR_ROBUST_WIN, TRADEOFF_NOT_CLEAR_WINNER, NO_CLEAR_WINNER if A/B complete; otherwise evidence-backed BLOCKED/FAILED with exact reason.
- Push terminal checkpoint to main and publish matching terminal dispatch ACK.

completion: JOB48_TWG_TAIEX_CLOSE_RECOVERY_AND_RED_RESUME_COMPLETE | JOB48_TWG_TAIEX_CLOSE_RECOVERY_AND_RED_RESUME_BLOCKED | JOB48_TWG_TAIEX_CLOSE_RECOVERY_AND_RED_RESUME_FAILED
