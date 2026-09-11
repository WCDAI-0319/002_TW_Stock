status: SUPERSEDED
watcher_execution: MANUAL
task_id: JOB1-TWG-ACQUISITION-FIRST-CLOSURE-20260911-32
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: dd793d820d2dc5142c0ad0937f092cbb4c290543
ingress_archive: HISTORY/ingress/JOB1-TWG-ACQUISITION-FIRST-CLOSURE-20260911-32/HANDOFF.md
use_skills: SKILLS/data/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority: Job24 frozen G closure contract; TEMPORARY/TWG_FEASIBILITY_SCAN_20260911.md; current TW-G evidence.
target: close TW-G through feasibility-gated acquisition first, then materialization/replay.
delta: Phase0 must inventory local inputs + acquisition/parser capability + representative network/schema/available_at smoke tests for every source family covering all 46 pending contracts. Bulk work is forbidden until every required family is FEASIBLE. On PASS, acquire/cache official evidence, materialize 33 ORIGINAL + 13 named REPLACEMENT_V1, rebuild/verify full 69-sensor 2017-2025 ledger.
boundaries: preserve 23 materialized; no G re-research/new replacements/formula/weight/threshold/cap/engine changes; no performance inference; no 2026/Monster50/Rapid20/Job2/allocation/sizing/NAV/optimization/release; no follow-up micro-jobs.
completion: TWG_ACQUISITION_FIRST_CLOSURE_COMPLETE | TWG_ACQUISITION_FEASIBILITY_BLOCKED | TWG_ACQUISITION_FIRST_CLOSURE_BLOCKED

Phase0 is a hard cost-control gate: if any required source family cannot be reproduced in the executor environment, STOP before bulk acquisition or canonical implementation and return one consolidated blocker package.
