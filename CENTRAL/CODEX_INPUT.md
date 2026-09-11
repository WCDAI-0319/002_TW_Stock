status: READY
task_id: JOB1-TWG-40-SENSOR-RECOVERY-CLOSURE-20260911-37
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 09e2d86cd298ed92908b905f9dd29e7a1b48dc2e
dispatch_parent_commit: 7728ee2808fa5bf79a322ff4b49cdb9cc1948e9c
ingress: DATA/Download/GPT_HANDOFF_20260911_TWG_40_SENSOR_RECOVERY/HANDOFF.md
use_skills: SKILLS/data/SKILL.md
feasibility_status: FEASIBLE
feasibility_ref: TEMPORARY/TWG_40_SENSOR_RECOVERY_FEASIBILITY_20260911.md
mainline_job: JOB1
uses_2026_outcomes: false

authority: CURRENT_STATUS + Job34 blocked result/json + frozen Job24/Job34 TW-G contracts.
target: resume TW-G from 29 materialized / 40 pending and close every feasible historical PIT source family without reopening frozen research.
delta: validate retained cache, complete non-TWSE families first, retry TWSE/TPEx only through normal official public routes with cache/backoff, materialize/fan-out, then deterministic replay; if any family remains externally blocked, finish all others and return one consolidated blocker.
boundaries: preserve frozen formulas/weights/thresholds/caps/engine; no new replacement design, alpha inference, Monster50/Rapid20 tuning, 2026, Job2, allocation/sizing/NAV/optimization/release; no anti-DDoS or CAPTCHA bypass; no paid data purchase without explicit user approval; no microjobs.
completion: TWG_40_SENSOR_RECOVERY_COMPLETE | TWG_40_SENSOR_RECOVERY_BLOCKED
