status: READY
task_id: JOB2A3-TWG-TRUST-POLICY-RELAXATION-RECONCILIATION-20260919
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: c59cea840e61275a9c3a3ed5d0b79c8882065491
dispatch_parent_commit: 8e2437e8f60b6c8068911188adac3bec7b5d0567
mainline_job: JOB2
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB2A3

required_skills: SKILLS/research/SKILL.md, SKILLS/data/SKILL.md, SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
use_skills: SKILLS/research/SKILL.md, SKILLS/data/SKILL.md, SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

objective:
Reconcile the current project-wide forward-PIT/historical-reconstruction trust policy with the user's approved intent, then recompute TW-G formal historical usability. Do not start A/B/C gate freeze until this trust-layer reconciliation is complete.

current_user_authority:
The user states the intended relaxation was: if a source chain can be shown capable of deterministic prospective daily reconstruction from 2026 onward with correct semantics and decision-time handling, 2017-2025 historical reconstruction does not need the same highest-grade prospective capture standard. The user also recalls this condition had already been substantially closed before JOB68R. Treat this current explicit instruction as authority to audit and repair any later governance/spec tightening that exceeded that intent.

key_question:
Did JOB68R/JOB69R/JOB70R/JOB71R/JOB72R introduce an unauthorized stronger rule that requires repeated multi-cycle immutable prospective captures before ANY source can become forward-certifiable/historical-relaxation-eligible, thereby collapsing previously acceptable G evidence to 0/69?

required_work:
1. Incremental provenance trace only: inspect the exact pre-JOB68 G source/PIT closure, user-decision records, JOB68R-72R, current trust policy, source registry, dependency manifest, JOB83R/JOB2A/JOB2A2.
2. Distinguish:
   - proof that a free source route is semantically exact, automatable, reproducible, timestamp/available-at safe, and prospectively rebuildable;
   - optional strengthening evidence from repeated future captures;
   - source-specific cases where repeated captures are genuinely required because of revision/overwrite/high-semantic-risk behavior.
3. Determine whether the blanket repeated-capture prerequisite is authorized or governance drift.
4. If drift is confirmed, repair the canonical trust policy narrowly:
   - forward certification may be established by sufficient evidence of deterministic prospective reconstruction capability;
   - repeated multi-cycle capture is NOT a blanket prerequisite;
   - retain fail-closed source-specific repeated-capture requirements only where technically necessary;
   - historical reconstruction remains lower-grade than native prospective PIT and must preserve conservative available-at, provenance, semantic continuity, revision treatment, and explicit gaps.
5. Re-evaluate all 69 TW-G sensors using existing evidence only. No new source acquisition.
6. Produce corrected counts by:
   - research integrity COMPLETE/PARTIAL/PENDING;
   - forward certifiable / pending / blocked;
   - historical verified reconstruction / historical fail;
   - formal contributing eligibility by pool.
7. Recompute 2017-2025 formal-eligible pool/year coverage under the corrected trust policy.
8. Reassess JOB2A2 A/B/C implications using corrected trust truth. Do not select/canonize A/B/C.
9. Update only current canonical policy/manifests/status needed to reflect the reconciled truth; preserve historical result files as provenance rather than rewriting them.

guardrails:
- 2026 strategy outcomes remain sealed.
- No alpha/PnL/future labels/performance-driven trust decisions.
- No G formula/weights/thresholds/caps/state taxonomy changes.
- No source acquisition.
- No Job2 Blocks B-G.
- Do not promote a sensor merely because a URL exists; semantic identity, automation/replay feasibility, timing, provenance, and revision handling still matter.
- Do not require repeated prospective observations as a blanket rule unless exact authority or source-specific technical necessity supports it.
- No agents/subagents/workers.
- main remains canonical truth; gpt-dispatch remains control plane only.

outputs:
Create RESULTS/JOB2A3_TWG_TRUST_POLICY_RELAXATION_RECONCILIATION_20260919.md
Create DATA/derived/job2_g_gate/job2a3_trust_reconciliation_20260919/sensor_reconciled_status.csv
Create DATA/derived/job2_g_gate/job2a3_trust_reconciliation_20260919/pool_year_formal_coverage.csv
If JOB2A2 candidate implications materially change, create a concise superseding delta section/report; do not rewrite JOB2A2 historical evidence.

verification:
- exact provenance/authority trace for the relaxation rule;
- deterministic 69-sensor reconciliation;
- no 2026 outcomes;
- no alpha/PnL/future-derived inputs;
- repository ownership audit;
- rule audit;
- model version/cutover audit proving no model version change;
- git diff --check;
- workspace hygiene;
- exact final main SHA governance.yml SUCCESS before terminal ACK.

completion:
JOB2A3_TRUST_POLICY_RECONCILED_AWAITING_USER_G_GATE_DECISION
JOB2A3_TRUST_POLICY_RECONCILIATION_BLOCKED
JOB2A3_TRUST_POLICY_RECONCILIATION_FAILED

interruption_rule:
Continue through provenance audit, policy reconciliation if warranted, recomputation, verification, commit/push, and terminal ACK. Do not stop for checkpoint/context conservation. Only genuine external dependency, unavoidable session ending, recoverable blocker, or final exact-SHA CI may interrupt.
