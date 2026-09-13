status: COMPLETE
task_id: JOB51-GOV-EXECUTOR-PREPEAK-RESEARCH-20260913
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: f701bd9cee581d75a4e302ef833e2dabe04a4a7a
dispatch_parent_commit: 9a502692c708d1a183f42a982d546e57e464d091
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB51

use_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/research/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- DATA/Download/JOB51_GOV_EXECUTOR_PREPEAK_RESEARCH_DESIGN_20260913.md on gpt-dispatch
- DATA/Download/JOB51_GOV_EXECUTOR_PREPEAK_RESEARCH_PLAN_20260913.md on gpt-dispatch
- RESULTS/JOB50_TWG_RED_PREPEAK_REEVALUATION_20260913.md
- RESULTS/JOB50_TWG_RED_PREPEAK_SUMMARY_20260913.json
- RESULTS/JOB50_TWG_RED_PREPEAK_EVENT_MATRIX_20260913.csv
- RESULTS/JOB48_TWG_RED_TIMING_20260913.csv
- DATA/derived/tw_g_job48/red_event_registry_2017_2025.csv
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md
- tools/do_job_preflight.ps1
- tools/set_executor_status.ps1
- tools/finalize_dispatch.ps1

target:
In one bounded job, close the known terminal-governance and executor-activity defects, then continue TW-G RED research with a pre-peak hypothesis tournament. Preserve TW-G3 as immutable champion and return only a recommendation for a later user decision.

delta:
- Execute the approved JOB51 design and implementation plan exactly.
- Before governance/workflow mutation, create the scoped backup required by Backup Skill.
- Governance lane: eliminate the stale-Next-Gate class of bug by adding a reusable terminal current-status consistency validator and wiring it into finalize before terminal ACK. Use dispatch metadata `terminal_status_sync_token`; for this job it is JOB51.
- Executor lane: separate lifecycle from activity. Lifecycle remains READY/RUNNING/COMPLETE|BLOCKED|FAILED. Activity becomes ACTIVE/INTERRUPTED/PENDING. Preflight writes ACTIVE. Nonterminal executor stop must publish INTERRUPTED unless genuinely awaiting user input, which uses PENDING. Continue resumes either state to ACTIVE without a new preflight.
- Explicitly document the host-boundary limitation: repo tooling can record/validate activity transitions but cannot autonomously detect an out-of-band model-turn end without the executor invoking the helper. Do not imply background execution or a watcher exists.
- Repair `CENTRAL/CURRENT_STATUS.md` so JOB50 stale Next Gate is removed; at JOB51 terminal, current truth and first Next Gate paragraph must both synchronize to JOB51 before ACK.
- Research lane: A stays closed. Run immutable Champion versus H1 Temporal Pool Synchronization, H2 State-Transition Hazard, and H3 Interpretable Precursor Rule.
- Primary objective is RED in the strict 1-20 trading sessions before an ex-post >=15% / >=20% crash peak. Peak is evaluation-only and never a feature. Extended 21-40-day warning is secondary.
- Primary event-chronological OOS challenge sequence is the 2020, 2022, and 2024 peaks; 2018 is prior warm-up/training history; 2021 correction is a negative/correction-discrimination challenge.
- H1/H2 may use only existing PIT-safe pool/state/coverage/Pressure/route/missingness features and causal temporal transforms fit inside training folds. H3 must freeze a small bounded rule grid before OOS scoring. No sensor-level amber features or new source recovery.
- A challenger is a `CREDIBLE_NEXT_HYPOTHESIS` only if it hits at least 2/3 primary OOS events inside 1-20 sessions, remains non-fragile under leave-one-event sensitivity, and calm false-warning burden is no more than 25% above Champion and no more than 5% of calm OOS days.
- Emit exactly one research recommendation: PREPEAK_HYPOTHESIS_FOUND, PREPEAK_NO_CREDIBLE_HYPOTHESIS, or PREPEAK_EVIDENCE_MIXED.
- Use independent lanes/agents where supported: governance+executor; H1+H2; H3+false-warning robustness; coordinator owns definitions, leakage control, final comparison, status synchronization and terminal recommendation.
- Continue all currently executable work to terminal. A progress-only response is not terminal. If execution must stop nonterminal, publish executor_status INTERRUPTED before responding so Continue can resume the same lock.

boundaries:
- 2026 remains completely sealed; reject any row dated 2026-01-01 or later.
- No canonical RED/TW-G engine promotion or `CODE/tw_g/engine.py` behavior change.
- No Yellow/Orange/Recovery tuning, no new sensors, no source recovery, no amber/proxy expansion.
- No Monster50/Rapid20 outcomes, PnL, allocation, sizing, NAV, Job2, release or downstream portfolio work.
- No automatic follow-up after JOB51 even if a credible hypothesis is found.
- Governance and research changes must remain separable in evidence and tests; do not mix unrelated cleanup.

acceptance:
- Scoped backup exists before governance/workflow mutation.
- Preflight/activity tests prove ACTIVE/INTERRUPTED/PENDING semantics and second-preflight rejection remains intact.
- Terminal current-status validator has focused tests for matching token, stale Next Gate failure, missing token failure, and explicit governance sync token behavior.
- `finalize_dispatch.ps1` refuses terminal ACK when status sync fails.
- `CENTRAL/CURRENT_STATUS.md` no longer carries stale JOB50 Next Gate at terminal and its current truth/Next Gate match JOB51.
- H1/H2/H3 have deterministic, leakage-safe event-chronological OOS outputs and replay hashes; no 2026 rows.
- Champion vs H1/H2/H3 event matrix reports primary/extended recall, lead time, calm false-warning episodes/days, 2021 correction escalation, persistence/whipsaw, and leave-one-event sensitivity.
- Exactly one research recommendation is published and no model is promoted.
- `CODE/tw_g/engine.py` hash is unchanged from the JOB50 base.
- Relevant tests, rule audit, workspace hygiene and required Temporary Sweep pass or precise blockers are reported.
- Push terminal checkpoint to main, pass terminal status-sync gate with token JOB51, and publish matching gpt-dispatch ACK.

completion: JOB51_GOV_EXECUTOR_PREPEAK_RESEARCH_COMPLETE | JOB51_GOV_EXECUTOR_PREPEAK_RESEARCH_BLOCKED | JOB51_GOV_EXECUTOR_PREPEAK_RESEARCH_FAILED
