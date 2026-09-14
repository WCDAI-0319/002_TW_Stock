status: COMPLETE
task_id: JOB68R-PROJECT-WIDE-FORWARD-PIT-HISTORICAL-RECONSTRUCTION-AUDIT-20260914
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 977a19827d9be90757063f0c6eb6869c90da7986
dispatch_parent_commit: 329e745517c7f952f438e332d8e211d61b276f52
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB68R

use_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

approved_design:
- gpt-dispatch commit 329e745517c7f952f438e332d8e211d61b276f52:TEMPORARY/superpowers/specs/2026-09-14-project-wide-forward-pit-historical-reconstruction-design.md
approved_plan:
- gpt-dispatch commit 329e745517c7f952f438e332d8e211d61b276f52:TEMPORARY/superpowers/plans/2026-09-14-project-wide-forward-pit-historical-reconstruction.md
- Execute the approved plan task-by-task. Treat the plan and design as binding task authority unless they conflict with newer main canonical authority or this dispatch; if conflict exists, fail closed and record it.

authority:
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/ROADMAP.md
- CENTRAL/SPEC.md
- CENTRAL/WORKSPACE_POLICY.md
- MODEL/MODULE_CONTRACTS.md
- MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml
- MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json
- MODEL/Monster50/MONSTER50_CURRENT_DEFINITION.md
- MODEL/Monster50/MONSTER50_FREE_ONLY_RESEARCH_BOUNDARY.md
- MODEL/Monster50/MONSTER50_CA_PATH_CONVENTION.md
- MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md
- MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv
- MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md
- MODEL/TW_G/TW_G3_SEMANTIC_EQUIVALENCE_POLICY.md
- MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md
- DATA/DATA_CATALOG.md
- DATA/SOURCE_MANIFEST.md

objective:
Implement one project-wide Forward PIT & Historical Reconstruction gate. Audit every currently effective/frozen canonical indicator/dependency under one standard, with all 69 G sensors explicitly included. Prove forward viability first; only then allow historical reconstruction relaxation.

core_policy:
- Free-only remains binding. No purchase, subscription, paid quote/inquiry, paid account, paid terms acceptance, or paid-only formal route.
- A dependency must reach FORWARD_PIT_CERTIFIABLE before historical provenance may be relaxed.
- FORWARD_PIT_CAPABLE_PENDING_EVIDENCE cannot unlock historical relaxation or current formal model use.
- Forward certified + historical fail => FORWARD_ONLY_SHADOW only; collect prospectively for a future version, never use for current 2017-2025 selection/tuning/claims.
- Qualifying historical data is HISTORICAL_VERIFIED_RECONSTRUCTION, never retroactive PIT_CERTIFIED.
- For low-revision-risk daily close data, exact old publication timestamps may be waived only when an explicit conservative timing rule such as t close -> earliest t+1 use eliminates lookahead and historical-forward semantics match.
- High-semantic-risk data remain strict: do not infer missing corporate-action entitlement terms, historical universe/industry state, or source truth from outcomes.
- No future labels/outcomes, MFE/MAE, realized PnL/NAV, censor flags, or calendar-year identity may leak into decision-time feature construction/selection.

scope:
- Build an authority-driven active dependency graph; do not broad-scan unrelated/legacy repo content.
- Include Monster50 current Universe/Select/Entry/Profit/Exit dependencies and execution/evaluation dependencies.
- Include Rapid20 while it remains a current challenger.
- Include all 69 G sensors regardless of current F1 direct use.
- Include current/frozen Crash and Recovery inputs.
- Include execution/accounting foundations and official evaluation/benchmark inputs actually in use.
- Trace every derived indicator to raw source dependencies.
- Exclude explicitly deprecated, legacy-only, archived, or merely hypothetical future ROADMAP inputs.

forward_audit_requirements:
For every in-scope dependency record exact source/provider/endpoint/table, free/paid/inaccessible status, required fields/units, market coverage, frequency, publication/available_at semantics, revision/overwrite risk, immutable raw snapshot capability, acquisition timestamp, hash/version/schema evidence, missing-day/holiday/outage behavior, automation feasibility, historical equivalent, semantic continuity, and exact blocker.

Forward statuses are exactly:
- FORWARD_PIT_CERTIFIABLE
- FORWARD_PIT_CAPABLE_PENDING_EVIDENCE
- FORWARD_PIT_NOT_CAPABLE
- PAID_ONLY_OR_EXTERNAL_DEPENDENCY
- NOT_REQUIRED

A reachable URL or one successful fetch is insufficient for FORWARD_PIT_CERTIFIABLE. Use frequency-appropriate evidence. If evidence cannot yet be completed in this run, retain PENDING_EVIDENCE and produce an exact prospective capture plan; do not promote optimistically.

2026_boundary:
- 2026 strategy outcomes remain sealed.
- Source availability, source schema, raw source snapshots, retrieval/publication timestamps, and provenance evidence may be inspected.
- Distinguish LIVE_FORWARD_CAPABILITY from 2026_HOLDOUT_PIT_COVERAGE.
- A source becoming capturable now does not retroactively certify earlier 2026 data.
- Do not inspect or use 2026 strategy returns, trades, hit labels, MFE/MAE, PnL/NAV, or performance for audit classification or model tuning.

implementation_outputs:
Follow the approved plan. At minimum produce canonical project-wide artifacts on main for:
- DATA/PROJECT_DATA_TRUST_POLICY.md
- DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv
- DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv
- project-wide audit validator/evidence tooling under CODE/research with focused tests
- DATA/derived/project_data_audit/forward_pit_eligibility.csv
- DATA/derived/project_data_audit/g69_forward_pit_eligibility.csv with exactly 69 unique G sensors
- DATA/derived/project_data_audit/free_only_blockers.csv
- DATA/derived/project_data_audit/prospective_capture_plan.csv
- DATA/derived/project_data_audit/historical_reconstruction_eligibility.csv
- DATA/derived/project_data_audit/semantic_continuity.csv
- DATA/derived/project_data_audit/historical_censoring_and_gaps.csv
- aligned current model/data authority files per the approved plan
- RESULTS/PROJECT_WIDE_FORWARD_PIT_HISTORICAL_RECONSTRUCTION_AUDIT_20260914.md
- RESULTS/PROJECT_WIDE_FORWARD_PIT_HISTORICAL_RECONSTRUCTION_AUDIT_20260914.json
- concise CENTRAL/CURRENT_STATUS.md and CENTRAL/KNOWN_BLOCKERS.json sync

execution_rules:
- Use backup skill before first governance/authority mutation.
- Use data skill for source/PIT work.
- Use rule_audit after authority/policy changes.
- Use workspace-hygiene before terminal checkpoint.
- Follow TDD/focused regression discipline from the approved plan.
- Preserve JOB67R evidence; do not automatically promote or invalidate it.
- No model retuning, formula optimization, Profit/Exit optimization, G tuning, allocation/NAV work, Job2+ activation, or use of 2026 outcomes.
- Do not weaken corporate-action fail-closed semantics.

acceptance:
- Every currently effective canonical dependency is inventoried and role-classified.
- Exactly 69 G sensors appear explicitly and each has a forward verdict/evidence or exact blocker.
- Every current dependency has exactly one forward status.
- No historical relaxation exists unless forward status is FORWARD_PIT_CERTIFIABLE.
- Every forward-certified/historical-fail item is FORWARD_ONLY_SHADOW.
- Historical reconstructed rows have explicit semantic continuity and conservative timing evidence where applicable.
- Free-only policy is intact.
- 2026 outcome seal is intact.
- Model-specific source contracts defer to the project-wide policy without false promotion.
- Focused tests, affected regressions, rule audit, and workspace hygiene pass or exact blockers are recorded.
- Main checkpoint is committed/pushed before terminal COMPLETE.

terminal_recommendation_exactly_one_of:
- PROJECT_WIDE_DATA_TRUST_GATE_READY
- PROJECT_WIDE_DATA_TRUST_GATE_PENDING_EVIDENCE
- PROJECT_WIDE_DATA_TRUST_GATE_BLOCKED

completion: JOB68R_PROJECT_WIDE_FORWARD_PIT_HISTORICAL_RECONSTRUCTION_AUDIT_COMPLETE | JOB68R_PROJECT_WIDE_FORWARD_PIT_HISTORICAL_RECONSTRUCTION_AUDIT_BLOCKED | JOB68R_PROJECT_WIDE_FORWARD_PIT_HISTORICAL_RECONSTRUCTION_AUDIT_FAILED
