status: READY
watcher_execution: MANUAL
task_id: JOB1-TWG-PIT-MATERIALIZATION-CLOSURE-20260911-30
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 9856690d567b896741242de674423de562382f1b
ingress: DATA/Download/GPT_HANDOFF_20260911_TWG_PIT_MATERIALIZATION_CLOSURE/HANDOFF.md
use_skills: SKILLS/data/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority: CENTRAL/CURRENT_STATUS.md; RESULTS/JOB_1_TWG_FINAL_G_CLOSURE_20260911.md; existing 69-row TW-G sensor certification matrix and frozen MODEL/CODE contracts.
target: close TW-G historical PIT data gap in one Job 1 execution.
delta: materialize all 46 pending sensors, rebuild and verify the full 69-sensor 2017-2025 G foundation, perform Temporary Sweep, reconcile status only from evidence.
boundaries: no formula/weight/threshold/cap/engine changes; no new replacements beyond named REPLACEMENT_V1; no downstream-performance inference; no 2026; no Monster50/Rapid20/Job2/allocation/sizing/NAV/optimization/release; no follow-up micro-jobs.
completion: TWG_PIT_MATERIALIZATION_CLOSURE_COMPLETE | TWG_PIT_MATERIALIZATION_CLOSURE_BLOCKED

Read the ingress as the complete execution contract. COMPLETE requires 69/69 actual historical PIT panels, zero pending/contract-only sensors, provenance/hash/available_at evidence, deterministic full-ledger replay, tests/checks PASS, and Temporary Sweep unresolved=0. If any sensor/source remains unresolved, return one consolidated BLOCKED package and STOP.