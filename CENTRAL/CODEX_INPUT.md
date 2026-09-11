status: BLOCKED
watcher_execution: MANUAL
task_id: JOB1-TWG-46-SENSOR-MATERIALIZATION-CLOSURE-20260911-34
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: f5299998c05fab07d351011cc44867e6bb7ff474
ingress: DATA/Download/GPT_HANDOFF_20260911_TWG_46_SENSOR_CLOSURE/HANDOFF.md
use_skills: SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
feasibility_status: FEASIBLE
feasibility_ref: TEMPORARY/TWG_46_SENSOR_FEASIBILITY_20260911.md

authority: Job24 frozen G closure contract; current Job1 status/source evidence.
target: close the remaining 46 TW-G historical PIT panels and rebuild the full frozen 69-sensor 2017-2025 ledger.
delta: reuse/acquire official source-family evidence, implement missing acquisition adapters, materialize/certify 33 ORIGINAL + 13 named REPLACEMENT_V1, replay and audit to closure.
boundaries: preserve frozen G definitions/engine; no alpha tuning; no Monster50/Rapid20 tuning; no 2026; no Job2/allocation/sizing/NAV/optimization/release; no follow-up micro-jobs.
completion: TWG_46_SENSOR_MATERIALIZATION_CLOSURE_COMPLETE | TWG_46_SENSOR_MATERIALIZATION_CLOSURE_BLOCKED
