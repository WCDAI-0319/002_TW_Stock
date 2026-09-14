status: COMPLETE
task_id: JOB60R-F1-FREEZE-JOB1-MAINLINE-READINESS-20260914
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: cb9eeb6333ca09441b7fb494adc6263b623e526d
dispatch_parent_commit: 9b3fd15c90c81d008e0c67b4619da96e09c05e5e
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB60R

use_skills: SKILLS/backup/SKILL.md, SKILLS/cleanup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/ROADMAP.md
- MODEL/MODULE_CONTRACTS.md
- RESULTS/JOB59R_G_C1_C5_FUSION_VALIDATION_20260914.md
- RESULTS/JOB59R_G_FUSION_CONTRACT_20260914.json
- RESULTS/JOB59R_G_FUSION_COMPARISON_20260914.csv
- RESULTS/JOB59R_G_FUSION_EVENT_TIMING_20260914.csv
- RESULTS/JOB59R_G_FUSION_SHOCK_CONTROL_20260914.csv
- RESULTS/JOB59R_G_FUSION_LOEO_20260914.csv
- MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json
- RESULTS/JOB1_RAPID20_PIT_SOURCE_CERTIFICATION_BLOCKED_20260911.md
- RESULTS/JOB45_TWG3_FREE_ONLY_SEMANTIC_EQUIVALENT_RECOVERY_20260913.md
- RESULTS/JOB45_TWG3_69_SLOT_INTERVAL_MATRIX_20260913.json
- DATA/derived/tw_g_job1/historical_daily_foundation_twg3_20260913/
- CODE/tw_g/g4_job58r.py and JOB59R fusion implementation/evidence
- CENTRAL/WORKSPACE_POLICY.md

target:
Close the G research detour and return to Run Two Job1 mainline. Record the explicit user selection of F1_C1_ENTRY_C5_EXIT as the current frozen/provisional G research champion for Job1 conditioning, without reopening G tuning. Then perform a bounded coordinator readiness review that distinguishes full TW-G longitudinal completeness from the exact data/runtime sufficiency actually required by F1 and by the Monster50 Job1 pipeline.

f1_freeze_decision:
- User selected F1_C1_ENTRY_C5_EXIT from JOB59R.
- Freeze F1's validated behavior exactly as tested in JOB59R: C1 causal escalation/RED-entry behavior through first RED, then C5 recovery/de-escalation/RED-exit behavior.
- Do not retune F1, do not alter Yellow/Orange transition asymmetry in this job, and do not introduce new signals/features/sources.
- Yellow/Orange transition asymmetry and portfolio-facing transition behavior are explicitly DEFERRED to Job2/Job3 unless a later user-approved gate reopens them.
- F1 is a provisional/frozen research champion for Run Two continuation, not a claim that 20-year longitudinal PIT completeness has been achieved.
- 2026 remains sealed.

validation_debt:
Register as NON_BLOCKING_DEFERRED_VALIDATION the user's approved later plan to supplement longitudinal coverage with targeted event-regime/fail-mode packs rather than reconstructing an entire longer daily timeline first.
- Later event packs may include major crashes, funding/carry-trade/rates stress, false alarms, temporary shocks, and V-shaped recoveries.
- Events are for failure discovery and stress validation only; never create event-specific rules or look-up exceptions.
- Any later repair must generalize to a causal feature/state hypothesis and be handled under the proper later Job2/Job3/Run3 gate.
- Do not perform that event-pack research in JOB60R.

f1_dependency_review:
Trace F1's actual causal runtime dependency chain from code/evidence to source/materialized fields. Determine whether incomplete legacy TW-G/TW-G3 sensor coverage (including historical MI_INDEX/T86 gaps) is truly required for F1's tested computation or only part of broader TW-G longitudinal completeness.
For every dependency actually consumed by F1, report:
1. exact input field and producing transform/module;
2. upstream sensor/pool/source dependencies;
3. 2017-2025 materialized coverage / NA behavior / PIT status available in current authority;
4. whether missingness can lawfully remain fail-closed under the existing contract without changing the tested F1 computation;
5. classification: PASS, BLOCKED_EXACT_DEPENDENCY, or NOT_REQUIRED_FOR_F1.
Do not use the blanket statement 'TW-G is incomplete' as a blocker. A blocker must identify an exact field/dependency whose absence materially prevents deterministic F1 Job1 conditioning under the frozen contract.
Do not relax PIT rules, impute missing as healthy/zero, or silently substitute a proxy.

job1_readiness_review:
Build one authoritative readiness matrix for the Job1 mainline:
Universe -> Select -> Entry -> Profit -> Exit -> Independent Trade Ledger
Keep Monster50 and Rapid20 separate.
For each relevant gate classify exactly PASS, BLOCKED, DEFERRED, or NOT_REQUIRED, with evidence and next action if blocked.
At minimum reconcile:
- Monster50 raw market/0050 provenance and PIT availability;
- dated industry membership (known hard gap closed; verify current authority only);
- monthly revenue as-of dependency and whether it is required vs optional under current manifest;
- corporate-action price/holding-path convention and whether materialization/replay is sufficient for CA-safe trade PnL;
- fresh source-generated D31/D36 Select/Entry implementation status;
- Profit/Exit incumbents and unresolved D69/D72 decision-time memory overlays;
- ability to produce an Independent Trade Ledger without portfolio allocation/sizing/NAV;
- F1 exogenous G-conditioning readiness under the exact dependency review above;
- Rapid20 official PIT/source blocker as challenger-only unless evidence shows it blocks Monster50.

scope_rules:
- This is a coordinator/readiness/freeze job, not a new model-research job.
- No new G tuning, no new G candidate, no new feature family, no G5 reopening.
- No new broad source search/acquisition campaign. Use retained authority and exact targeted reads only. If an exact required dependency cannot be established from retained evidence, classify it as a precise blocker rather than launching open-ended research.
- No Job2 allocation, sizing, add/reduce, portfolio exposure, NAV, compounding, GIM, Profit_Sum, or portfolio-return optimization.
- No 2026 outcome access.
- Do not optimize Monster50 or Rapid20 in this job; only determine exact readiness and next executable mainline task.
- Do not let Rapid20's challenger-only source blocker automatically block Monster50.
- Do not require all 69 TW-G sensors merely by inheritance if F1's actual tested computation does not consume them; conversely, do not waive an exact consumed dependency because F1 performed well historically.

outputs:
- RESULTS/JOB60R_F1_FREEZE_JOB1_MAINLINE_READINESS_20260914.md
- A compact machine-readable readiness/dependency matrix if useful.
- Update CENTRAL/CURRENT_STATUS.md so the first Next Gate is the exact Job1 mainline action supported by this review.
- Record F1 selection/freeze in the appropriate durable decision/status location without mutating unrelated canonical engine behavior.

acceptance:
- F1 selection is explicitly recorded as frozen/provisional research champion and its exact JOB59R contract/evidence is referenced.
- Yellow/Orange transition asymmetry is explicitly deferred; no tuning occurs.
- Targeted event-regime/fail-mode validation debt is recorded as non-blocking and 2026 remains sealed.
- F1 dependency chain is traced to exact consumed fields and each relevant historical source/materialization gap is classified PASS/BLOCKED_EXACT_DEPENDENCY/NOT_REQUIRED_FOR_F1.
- MI_INDEX/T86 and other legacy TW-G gaps are not treated as blockers unless an exact causal dependency is demonstrated.
- Monster50 readiness matrix covers Universe/Select/Entry/Profit/Exit/Independent Trade Ledger and identifies the exact next executable task.
- Rapid20 remains independently classified and does not block Monster50 absent explicit dependency evidence.
- No allocation/sizing/NAV/Job2/2026 work occurs.
- Relevant rule audit, workspace hygiene, and Temporary Sweep pass or exact blockers are recorded.
- Terminal recommendation is exactly one of:
  JOB1_MAINLINE_READY_TO_RESUME_MONSTER50
  JOB1_MAINLINE_BLOCKED_BY_EXACT_GATE
- If READY, CURRENT_STATUS must name the single exact Monster50 next task, not a broad research program.
- If BLOCKED, result must name the smallest exact blocker and the bounded action required to close it.
- Push only the terminal main checkpoint, then publish matching gpt-dispatch terminal ACK.

completion: JOB60R_F1_FREEZE_JOB1_MAINLINE_READINESS_COMPLETE | JOB60R_F1_FREEZE_JOB1_MAINLINE_READINESS_BLOCKED | JOB60R_F1_FREEZE_JOB1_MAINLINE_READINESS_FAILED
