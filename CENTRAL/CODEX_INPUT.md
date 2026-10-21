status: PREPARED_PENDING_NATIVE_PREFLIGHT
task_id: GOV-DISPATCH-LEAN-20261021
task_class: governance_repair
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 483a9bd8a79128718e77ab433e78c8f95a5226d1
dispatch_parent_commit: a5064c5cbbfd8e436c7b00b71467664bc7a4270e
mainline_job: JOB4_5
reopen_job: JOB4_5
reopen_from_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOVLEAN1021
ingress: DATA/Download/GOV-DISPATCH-LEAN-20261021.md
intent_schema: EXECUTION_INTENT_V1
recommended_level: LEVEL_4
recommended_runtime_display: GPT-6.1 Sol / XHigh
recommended_profile: SOL_XHIGH
execution_profile: SOL_XHIGH
runtime_model: gpt-6.1-sol
runtime_reasoning_effort: xhigh
executor_thread_id: UNVERIFIED_PENDING_NATIVE_PREFLIGHT
execution_checkout: C:/Users/User/Desktop/OPEN_AI/TW_Stock
read_paths: README.md, CENTRAL/CURRENT_STATUS.md, CENTRAL/DISPATCH_CONTRACT.md, CENTRAL/WORKSPACE_POLICY.md, CENTRAL/ROADMAP.md, CENTRAL/MAINLINE_AUTHORIZATION.json, CENTRAL/ACTIVE_JOB_CONTRACT.json, SKILLS/execution-planner/SKILL.md, tools/execution_planner.py, tools/job_controller.py, tools/finalize_dispatch.ps1, tests/test_execution_planner.py
input_path: CENTRAL/CODEX_INPUT.md

# TW_Stock dispatch/governance simplification

```execution-intent
{"goal":"Simplify the 002 TW_Stock dispatch, planning and terminal governance by adopting proven 003 AI_Stock patterns selectively, eliminating self-blocking lifecycle and redundant authority layers while retaining actual security and research guards.","priorities":["P0: diagnose real 002 READY→lock→plan→execution→terminal failures and cross-check the 003 governance-simplification implementation; produce before/after interaction matrix of blocker × guard × owner, not a wholesale copy.","P0: allow evidence-backed safe terminal BLOCKED/CANCELLED for a RUNNING task whose plan compilation failed before canonical mutation; bind exact original task/input/base/lock/writer and preserve retry/evidence without requiring a fabricated plan.","P0: replace parent>=child model ceiling with each actual native work-unit agent meeting its own semantic floor; L3 coordinator may integrate hash-bound L4-reviewed results but cannot rewrite L4 semantics; sole canonical writer remains unchanged.","P0: remove duplicate approval/Grant/consumption/terminal checks and duplicated policy/plan/ledger documents only when a single verifiable owner remains; avoid fresh bootstrap or governance framework.","P1: retain one concise TASK ledger and fixed INPUT/true STATE, hash-bound source CI and conditional non-force publication; use affected checks plus negative tests, reuse unchanged evidence; report measurable steps/tokens/CI where observed, else UNKNOWN."],"hard_boundaries":["Do not modify 003_AI_Stock; reference its completed governance report and code read-only.","Do not modify science, model baseline, raw data, source/PIT/accounting, 2026 sealed outcomes, Job5–8 research, Freeze or production.","No second canonical writer, forged native model evidence, model-floor downgrade, foreign lock release, force push, historical rewrite or unique-evidence deletion.","Do not bypass actual GitHub exact-SHA required CI or label FAILED/CANCELLED/SKIPPED/UNKNOWN as PASS; preserve user-reserved decisions and original research evidence.","Do not create new supervisors, standing approval services, extra registries or duplicated authoritative rules; reduce rather than grow governance.","Main executor for THIS protected migration may use native L4; target normal future main is L3 with independently routed L4 children. Actual native host ability must be proven before claiming this works.","One continuous authorized task; genuine external/host inability must be recorded exactly, never solved with fabricated status or repeated grant loops."],"acceptance":["Demonstrate end-to-end lawful READY, single-writer RUNNING, execution, terminal and exact-main CI/ACK or explicitly report any host-dependent acceptance still blocked.","Negative tests reject stale input/base, foreign writer, forged child L4, unauthorized 2026 access, duplicate READY, double release, and false green CI; positive tests cover pre-plan abort and L3-parent/L4-child verified routing.","Reduce duplicate policy/plan/receipt owners with a concrete before/after file-and-step comparison; only preserve distinct safety predicates and minimal needed implementation.","One compact task report names changed files, required affected test results, original immutable evidence, measured/unknown cost, and the exact remaining user gate."],"reserved_decisions":["Job5–8 transitions or research, 2026 OOS opening, Freeze, production and baseline adoption","Any lower semantic model floor or removal of sole-writer, identity/CAS or exact-CI safeguards","Paid service/credentials, unique-evidence destruction, history rewrite, force push or external deployment"],"authority_envelope":{"paths":["CENTRAL/DISPATCH_CONTRACT.md","CENTRAL/WORKSPACE_POLICY.md","CENTRAL/AI_RUNTIME_LEVELS.json","CENTRAL/SKILL_ROUTING_POLICY.json","SKILLS/execution-planner/**","tools/*dispatch*","tools/execution_planner.py","tools/job_controller.py","tools/execution_readiness.py","tools/skill_router.py","tools/work_unit_router.py","tools/finalize_dispatch.ps1","tools/validate_terminal*.ps1","tests/test_*dispatch*.py","tests/test_execution_planner.py","tests/test_execution_recovery_guards.py","tests/test_terminal_workflow_reliability.py","README.md","AGENTS.md","CENTRAL/CURRENT_STATUS.md","CENTRAL/ACTIVE_JOB_CONTRACT.json","CENTRAL/MAINLINE_AUTHORIZATION.json","RESULTS/GOV-DISPATCH-LEAN-20261021.*",".github/workflows/governance.yml"],"actions":["GOVERNANCE_SEMANTICS","PLANNER_RUNTIME_ROUTING","TERMINAL_LIFECYCLE","DOCUMENTATION_DEDUP","BOUNDED_VALIDATION"]},"dynamic_branches":{}}
```

Coordinator note: PREPARED only. Actual native executor_thread_id and host pre-ready validation must be established before changing to READY. Do not treat this upload as a RUNNING lock or bypass any guard.
