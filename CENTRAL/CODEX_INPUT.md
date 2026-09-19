status: COMPLETE
task_id: JOB2A3-TWG-TRUST-POLICY-RELAXATION-RECONCILIATION-20260919
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 3c8d559321a151f9fa4dd98e47d2f4f8f00d9864
dispatch_parent_commit: 172ee995e34ddbccf2fe9463bbcbe34f17647452
mainline_job: JOB2
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB2A3

required_skills: SKILLS/research/SKILL.md, SKILLS/data/SKILL.md, SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
use_skills: SKILLS/research/SKILL.md, SKILLS/data/SKILL.md, SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

objective:
Reconcile the current project-wide forward-PIT/historical-reconstruction trust policy with the user's approved intent, then recompute TW-G formal historical usability. Do not freeze/select A/B/C until this reconciliation is complete.

current_user_authority:
The intended relaxation is: if a source chain can be shown capable of deterministic prospective daily reconstruction from 2026 onward with correct semantics and decision-time handling, 2017-2025 historical reconstruction does not need the same highest-grade prospective capture standard. Audit and repair any later governance/spec tightening that exceeded this intent.

key_question:
Did JOB68R-72R introduce an unauthorized blanket requirement for repeated multi-cycle immutable prospective captures before forward certification/historical relaxation, collapsing previously acceptable G evidence to 0/69?

required_work:
1. Incremental provenance trace only: pre-JOB68 G source/PIT closure and user decisions; JOB68R-72R; current trust policy/source registry/dependency manifest; JOB83R/JOB2A/JOB2A2.
2. Separate deterministic prospective rebuild capability from optional repeated-capture strengthening evidence, and from source-specific cases where repeated captures are technically required.
3. Decide whether blanket repeated-capture prerequisite is governance drift.
4. If drift is confirmed, narrowly repair canonical trust policy: sufficient deterministic prospective reconstruction capability may establish forward certification; repeated multi-cycle capture is not a blanket prerequisite; retain source-specific stricter requirements where technically necessary.
5. Re-evaluate all 69 TW-G sensors using existing evidence only; no new acquisition.
6. Recompute forward certifiable/pending/blocked, historical verified reconstruction/fail, formal contributing eligibility by pool, and 2017-2025 pool/year formal coverage.
7. Reassess JOB2A2 A/B/C implications using corrected trust truth, but do not canonize a gate.
8. Update only canonical policy/manifests/status needed for reconciled truth; preserve historical results as provenance.

guardrails:
- 2026 strategy outcomes sealed.
- No alpha/PnL/future labels/performance-driven trust decisions.
- No G formula/weights/thresholds/caps/state taxonomy changes.
- No source acquisition.
- No Job2 Blocks B-G.
- No agents/subagents/workers.
- main = canonical truth; gpt-dispatch = control plane only.

outputs:
RESULTS/JOB2A3_TWG_TRUST_POLICY_RELAXATION_RECONCILIATION_20260919.md
DATA/derived/job2_g_gate/job2a3_trust_reconciliation_20260919/sensor_reconciled_status.csv
DATA/derived/job2_g_gate/job2a3_trust_reconciliation_20260919/pool_year_formal_coverage.csv

verification:
Exact provenance trace; deterministic 69-sensor reconciliation; no 2026 outcomes; no alpha/PnL/future inputs; ownership audit; rule audit; model-version/cutover audit; git diff --check; workspace hygiene; exact final main SHA governance.yml SUCCESS before terminal ACK.

completion:
JOB2A3_TRUST_POLICY_RECONCILED_AWAITING_USER_G_GATE_DECISION
JOB2A3_TRUST_POLICY_RECONCILIATION_BLOCKED
JOB2A3_TRUST_POLICY_RECONCILIATION_FAILED

interruption_rule:
Continue through reconciliation, recomputation, verification, commit/push, exact-SHA CI and terminal ACK. Do not stop for checkpoint/context conservation; only genuine external dependency, unavoidable session ending, recoverable blocker, or final exact-SHA CI may interrupt.
