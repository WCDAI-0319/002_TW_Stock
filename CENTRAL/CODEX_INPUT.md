status: BLOCKED
task_id: JOB61R-MONSTER50-SOURCE-GENERATOR-GATE-20260914
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: f1890942341db74b8c9a22683b6282fa56b7aa1c
dispatch_parent_commit: bd6b32fd58c3c4591dac5b82f9e3988d648ab67b
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB61R

use_skills: SKILLS/backup/SKILL.md, SKILLS/cleanup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/profit_sum/SKILL.md, SKILLS/release/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/ROADMAP.md
- MODEL/MODULE_CONTRACTS.md
- RESULTS/JOB60R_F1_FREEZE_JOB1_MAINLINE_READINESS_20260914.md
- MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json
- MODEL/Monster50/MONSTER50_CA_PATH_CONVENTION.md
- MODEL/Monster50/MONSTER50_CURRENT_INCUMBENT_SPEC.md if present
- retained Run One / Run Two D31/D36 source-ownership and formula-provenance evidence referenced by the current manifest
- DATA/DATA_CATALOG.md
- CENTRAL/WORKSPACE_POLICY.md

target:
Close the three exact Monster50 Job1 blockers identified by JOB60R, with no broad re-research: (1) PIT-certified raw market/0050 provenance, (2) PIT-certified corporate-action price/holding-path evidence sufficient for the current Monster50 convention, and (3) a fresh outcome-independent D31/D36 Select/Entry generator. If any blocker cannot be closed from lawful retained evidence plus bounded exact source retrieval, fail closed on that exact dependency rather than inventing a substitute.

scope_sequence:
1. Raw market / 0050 gate
- Identify the exact retained 2017-2025 raw stock OHLCV and 0050 source(s) actually intended by CURRENT_REBUILT_DEPENDENCY_MANIFEST.json.
- Verify provenance, date coverage, code/universe semantics, decision-time availability, adjustment/raw-price convention, hashes or reproducible source route, and any known gaps.
- Do not promote accepted-trade ledgers, downstream replay tables, or derived outcomes as upstream source truth.
- Classify exactly PIT_CERTIFIED or BLOCKED_EXACT_SOURCE_GAP.

2. Corporate-action gate
- Use MONSTER50_CA_PATH_CONVENTION.md as the accounting authority; do not redesign the convention.
- Materialize/reconcile official or otherwise already-authorized authoritative event terms only as needed for 2017-2025 Monster50 paths, preserving listed/OTC provenance separately.
- Supported simple events use the existing explicit shares+cash economic path. Complex/missing/conflicting events remain fail-closed exactly as the convention requires.
- Historical official terms may be used ex-post for path accounting only from the event date onward; never feed future corporate-action terms into pre-event Select/Entry.
- Report CA_NO_EVENT_PATH, CA_ECONOMIC_PATH_VALID, CA_COMPLEX_EVENT_FAIL_CLOSED, CA_SOURCE_MISSING_FAIL_CLOSED, CA_SOURCE_CONFLICT_FAIL_CLOSED counts and concentration.
- The gate passes only if the manifest's required CA price convention can be called PIT_CERTIFIED for the fresh Select/Entry/holding-path foundation under the existing contract. If full sample cannot be certified, state the exact residual and whether censored research remains lawful, but do not call full-sample PnL CA-safe.

3. Fresh D31/D36 generator
- Recover only the current transparent formula/source ownership needed to recreate D31/D36 from upstream decision-time inputs.
- Do not use D23/D30 outcome-selected pools, accepted trades, future winner/failure labels, realized PnL, MFE/MAE, calendar-year identity, or 2026 outcomes to choose formulas or thresholds.
- Implement a fresh source-generated candidate/entry stream from the certified upstream inputs and the current non-outcome-selected formula authority.
- If current formula ownership is genuinely unresolved, stop with a precise blocker; do not silently choose from legacy alternatives.
- The generator must expose transparent intermediate fields sufficient to audit Universe -> Select -> Entry and must be deterministic from the same inputs.

4. Integration check
- Re-run only the minimum foundation checks needed to prove Universe -> Select -> Entry is fresh-source generated and outcome-independent.
- Keep F1 frozen exactly as selected in JOB60R; do not retune or reinterpret G.
- Do not enter Profit/Exit optimization in this job. At most identify the exact next Profit/Exit task once the upstream gate passes.

reuse_first:
- Reuse retained certified raw/source artifacts, code, tests, and completed dated-industry reconstruction before retrieving anything new.
- New retrieval is allowed only when it is the smallest exact source action needed to close one of the three named blockers; no broad source campaign.
- Resume useful same-domain agents with delta-only context where the local workflow supports it; do not create overlapping duplicate research.

boundaries:
- 2026 remains sealed and must not be read for outcomes, tuning, ranking, or validation.
- No Rapid20 work; it remains challenger-only and independent.
- No G/TW-G research, no F1 tuning, no Yellow/Orange transition tuning.
- No Profit/Exit optimization, D69/D72 repair, Job2 allocation/sizing/add-reduce/NAV/compounding, Profit_Sum, or portfolio-return optimization.
- Do not change Monster50 formulas because source certification is inconvenient.
- Do not convert missing data to healthy/zero, and do not substitute a proxy without an existing explicit authority permitting it.
- Do not mutate Run One artifacts.

acceptance:
- raw_market_and_benchmark receives explicit PASS=PIT_CERTIFIED or an exact blocker with evidence.
- corporate_action_price_convention receives explicit PASS=PIT_CERTIFIED or an exact residual blocker; all crossing paths are accounted under the existing CA state taxonomy and no unsupported path enters formal outputs.
- fresh_select_entry_generator receives explicit RESOLVED only if a deterministic, transparent, outcome-independent D31/D36 generator is produced and verified from lawful inputs.
- dated-industry PASS from JOB60R remains preserved; monthly revenue remains optional unless exact current formula authority proves otherwise.
- Fresh output is generated from sources, not accepted trades or outcome-selected diagnostic artifacts.
- Relevant tests/checks, deterministic replay, rule audit, workspace hygiene, backup discipline, and Temporary Sweep pass or exact blockers are recorded.
- CURRENT_STATUS is updated with the exact resulting Job1 gate and one next action.
- Terminal recommendation is exactly one of:
  MONSTER50_SOURCE_GENERATOR_GATE_READY_FOR_PROFIT_EXIT
  MONSTER50_SOURCE_GENERATOR_GATE_BLOCKED
- READY requires all three named blockers to be closed; otherwise BLOCKED and identify the smallest remaining exact blocker.
- Push only the terminal main checkpoint, then publish matching gpt-dispatch terminal ACK.

completion: JOB61R_MONSTER50_SOURCE_GENERATOR_GATE_COMPLETE | JOB61R_MONSTER50_SOURCE_GENERATOR_GATE_BLOCKED | JOB61R_MONSTER50_SOURCE_GENERATOR_GATE_FAILED
