status: READY
task_id: JOB1-TWG-40-SENSOR-RECOVERY-CLOSURE-20260911-37
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 31e1e369f39fc42064518a42a960a32abc0ce2ca
dispatch_parent_commit: 05f8f4a6c26dc1153c17d121536387d05d44e3b7
rearm_reason: Job38 completed the preflight-first mutation barrier; prior Job37 was administrative-stale before substantive execution.
ingress: DATA/Download/GPT_HANDOFF_20260911_TWG_40_SENSOR_RECOVERY/HANDOFF.md
use_skills: SKILLS/data/SKILL.md
feasibility_status: FEASIBLE
feasibility_ref: TEMPORARY/TWG_40_SENSOR_RECOVERY_FEASIBILITY_20260911_REARM.md
mainline_job: JOB1
uses_2026_outcomes: false

authority: CURRENT_STATUS + Job34 blocked result/json + frozen Job24/Job34 TW-G contracts + Job38 preflight barrier.
target: resume TW-G from 29 materialized / 40 pending and close every feasible historical PIT source family without reopening frozen research.
delta: validate retained cache; complete non-TWSE families first; retry TWSE/TPEx only through normal official public routes with rate limiting/cache/resume; materialize/fan-out; deterministic replay; if any family remains externally blocked, finish all others then return one consolidated blocker.
boundaries: preserve frozen formulas/weights/thresholds/caps/engine; no new replacement design, alpha inference, Monster50/Rapid20 tuning, 2026, Job2, allocation/sizing/NAV/optimization/release; no anti-DDoS/CAPTCHA bypass; no paid data without explicit approval; no microjobs.
completion: TWG_40_SENSOR_RECOVERY_COMPLETE | TWG_40_SENSOR_RECOVERY_BLOCKED
