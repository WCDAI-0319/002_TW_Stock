status: COMPLETE
task_id: JOB2A-TWG-FORMAL-PIT-G-GATE-CLOSURE-20260919
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: c7d12f2fc47f53396049568e2026b7ae974058a6
dispatch_parent_commit: dff1b5723148a03ee09a50ff6f91f70301e08639
mainline_job: JOB2
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB2A

required_skills: SKILLS/data/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
use_skills: SKILLS/data/SKILL.md, SKILLS/backup/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

objective:
Close Job2 Block A for TW-G / G Market Safety by determining whether the already-frozen G engine can be supported by a formally acceptable 2017-2025 PIT-safe historical input chain under current project data-trust rules. This is source/PIT/data-engineering and deterministic replay work only. Do not redesign G, tune thresholds, use alpha/PnL outcomes, or start downstream Job2 blocks.

current_authority:
- MODEL/LATEST_MODEL.md is the sole current functional Module Version composition owner at CUTOVER.
- G / Market Safety current Version: MODEL/modules/G_Market_Safety/V1/MODULE_VERSION.json.
- MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md owns detailed frozen TW-G engine/source-materialization semantics, not current Version selection.
- MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv owns current 69-sensor semantic/source-integrity mapping.
- DATA/PROJECT_DATA_TRUST_POLICY.md is the sole project-wide forward/historical trust-state authority.
- DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv owns current dependency identities.
- MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md may impose stricter TW-G source acceptance.
- DATA/derived/job2_entry/job83r_twg_gate_20260916/twg_gate_reconciliation.json is the current gate evidence: 34 COMPLETE, 1 PARTIAL, 34 PENDING research-integrity; 0/69 formally historical-verified; no usable 2017 G state; P5/P7 zero operational coverage.

hard_freeze:
Do not change:
- P1-P7 budgets 25/15/20/12/12/8/8.
- PoolRisk 0.70 WeightedMean + 0.30 Top2Tail.
- Healthy/Weak/NG thresholds.
- CoverageFactor / confidence thresholds.
- StressBreadth formula.
- G taxonomy GREEN/YELLOW/ORANGE/RED.
- Green/Yellow/Orange/Red caps 1.00/0.80/0.50/0.00.
- Recovery Wave 2 cap 0.65.
- PIT percentile windows/minimums.
- Yellow/Orange/Pressure/Red routing logic.
- P1 x P3 coupling semantics.
- missing=NA, never zero/favorable imputation.
- current sensor semantics, weights, original/proxy/sidecar dispositions unless existing source-acceptance policy explicitly authorizes certification of the same already-defined semantic slot.
No alpha outcome, accepted-trade result, realized PnL, MFE/MAE, future label, calendar-year performance, 0050 relative result, or 2026 strategy outcome may influence source selection, reconstruction, threshold, formula, or gate decision.

phase_0_ingress_and_baseline:
- Run normal Download ingress preflight before substantive work.
- Confirm exact base main SHA and current CUTOVER composition.
- Reconcile the 69 G dependencies across:
  1. G/V1 reference_dependencies,
  2. PROJECT_DATA_DEPENDENCY_MANIFEST,
  3. TW_G3_SENSOR_INTEGRITY_MANIFEST,
  4. Job83 reconciliation.
- Any identity/count mismatch is BLOCKED before data work; do not silently repair model semantics.
- Confirm current research ledger/replay artifacts and existing raw/derived source evidence before reacquiring anything.

phase_1_formal_gate_derivation:
Before source acquisition/reconstruction, derive the exact formal Job2 G-gate acceptance criteria from existing canonical authority only.
The gate derivation must answer:
1. What historical trust state is required for a sensor to contribute to formal 2017-2025 G calculations?
2. May formally unverified sensors remain NA? If yes, under what already-approved coverage semantics?
3. What exact date-level/per-pool/global conditions make a G row formally usable?
4. What conditions are required for 2017 to be usable?
5. Whether P5 and P7 need non-zero/formal operational coverage and at what already-existing threshold, if any.
6. Whether formal Job2 use requires every one of 69 sensors, only contributing sensors, or another exact condition already present in authority.
7. Whether current authority defines a complete PASS/FAIL gate without inventing a new threshold.

CRITICAL:
- Do not invent a new minimum sensor count, minimum pool count, global coverage threshold, or special 2017 exception.
- Existing engine CoverageFactor/confidence semantics are not automatically a Job2 formal-release gate unless canonical authority says they are.
- If existing canonical authority is insufficient to determine the exact formal acceptance gate, terminal result must be BLOCKED with the smallest precise user-decision gap. Do not proceed to a guessed gate.

phase_1_output:
Create:
DATA/JOB2A_TWG_FORMAL_G_GATE_CRITERIA_20260919.md
It must quote no large historical text; instead map each acceptance condition to exact canonical owner/path and state whether it is explicit or absent.

phase_2_source_pit_closure:
Run only if phase_1 establishes a complete deterministic gate.

For all 69 dependencies, classify current formal project state using DATA/PROJECT_DATA_TRUST_POLICY:
- forward PIT state;
- historical state;
- whether it may contribute to formal G rows;
- valid interval;
- source identity/provenance;
- available_at rule;
- revision/vintage treatment;
- retained raw/hash evidence;
- remaining blocker.

Use existing evidence first. Do not reacquire a source already sufficiently retained/certified.

For unresolved dependencies:
- pursue free/public/official sources first;
- Tier B/C only under TW_G3_SOURCE_ACCEPTANCE_POLICY with its independent auditability requirements;
- source acquisition must preserve raw artifacts/provenance/hash where project policy requires;
- historical reconstruction must never be called PIT_CERTIFIED retroactively;
- a forward-certifiable but historically failed dependency is FORWARD_ONLY_SHADOW and cannot contribute to 2017-2025 formal G;
- sidecar/proxy semantics cannot be silently substituted into an original sensor slot.

Do not require all 69 to be historically usable if the explicit phase_1 gate does not require it. Conversely, do not waive a required dependency merely because the research engine can technically output a state.

phase_2_efficiency:
Work source-family-first and dependency-first; avoid 69 independent repeated searches when dependencies share an upstream series/provider.
Prioritize blockers that determine:
- 2017 usability;
- P5/P7 formal operational coverage;
- core pools P1/P2/P3;
- the explicit formal gate derived in phase_1.
Stop acquiring non-gating optional sensors once the formal gate can be conclusively PASS or conclusively BLOCKED, but still classify all 69 final statuses.

phase_3_formal_replay:
If sufficient dependencies satisfy the derived formal gate:
- build a new formal 2017-2025 daily TW-G ledger from only formally admissible historical inputs;
- unresolved/failed sensors remain NA;
- apply frozen engine exactly;
- include per-sensor and per-pool valid-weight coverage, CoverageFactor/confidence, G state/cap, Pressure, all route flags, coupling, recovery flags, and a formal row-readiness flag whose definition comes from phase_1 authority.
- preserve deterministic replay and hashes.
- do not use the old research ledger's G outputs as input; compare only as diagnostic after independent reconstruction.
- include 2017 explicitly; no 2018-start shortcut unless canonical gate explicitly permits it.

Expected canonical derived path:
DATA/derived/job2_g_gate/job2a_formal_twg_20260919/
with at minimum:
- formal_daily_g_ledger_2017_2025.csv
- sensor_formal_status.csv
- coverage_by_pool_year.csv
- failure_na_ledger.csv
- source_manifest.json
- replay_hashes.json
- gate_evaluation.json

If the formal gate cannot be satisfied, create only evidence needed to prove the blockers; do not fabricate a formal ledger marked usable.

gate_result:
Exactly one:
A. JOB2_G_GATE_READY_FOR_USER_FREEZE_DECISION
B. JOB2_G_GATE_BLOCKED

PASS/READY means:
- phase_1 gate is explicit from existing authority;
- every input contributing to a formal row has allowable historical trust status under PROJECT_DATA_TRUST_POLICY;
- the deterministic 2017-2025 ledger satisfies every explicit gate condition;
- 2017 and P5/P7 requirements satisfy the exact canonical criteria if those criteria require them;
- no prohibited imputation/substitution occurred;
- replay/hash/source/available_at checks pass;
- remaining unavailable sensors are explicitly NA and are permitted by the formal gate;
- no model parameter/formula changed.

BLOCKED means:
- exact unsatisfied source/PIT dependencies or a missing canonical gate definition are listed;
- downstream Job2 Blocks B-G remain unauthorized;
- do not weaken trust policy or G rules to force PASS.

model_version_and_freeze_boundary:
This task does NOT have authority to silently turn READY into a formal live Job2 G model.
If data closure produces JOB2_G_GATE_READY_FOR_USER_FREEZE_DECISION:
- create the complete evidence and a proposed G / Market Safety next-Version delta, but do not promote/freeze it without the user's explicit approval.
- Do not update MODEL/LATEST_MODEL.md to a new G Version merely because source/PIT gate passes.
- Preserve G/V1 until user approves the formal Freeze/promotion transaction.
- Validation Skill governs any later approved Candidate/Freeze transaction.

If current G/V1 or detailed contract contains stale post-CUTOVER ownership wording, this task may repair only navigation wording (e.g. legacy contract saying it is the current Version owner) after Backup + Rule Audit, without changing engine/source semantics. LATEST remains the current composition owner.

data_authority_updates:
Canonical DATA manifests/catalog/trust facts may be updated when evidence justifies it.
For every trust-state change, require:
- before -> after state;
- exact evidence;
- source/path/hash;
- available_at/revision rule;
- valid interval;
- why PROJECT_DATA_TRUST_POLICY criteria are satisfied.
No mass promotion based solely on prior research-integrity COMPLETE status.

tests_and_verification:
- TDD for any implementation changes.
- Existing frozen-engine unit tests must remain green.
- Add tests for formal trust filtering: HISTORICAL_FAIL cannot contribute; FORWARD_ONLY_SHADOW cannot contribute to 2017-2025 formal G.
- Add tests for NA preservation and timing leakage.
- Add deterministic replay/hash test for any formal ledger.
- Add test that 2026 outcomes/fields are absent from G inputs.
- Run focused TW-G/data tests plus full compatible repository suite.
- run model_version_audit governance + cutover to prove no unauthorized Version change.
- run model_reference_audit candidate.
- run module_dependency_audit for G current snapshot.
- run repository_ownership_audit.
- git diff --check.
- Rule Audit required if governance/model navigation or authority wording changes.
- Workspace Hygiene required before terminal checkpoint.

report:
Create:
RESULTS/JOB2A_TWG_FORMAL_PIT_G_GATE_CLOSURE_20260919.md

Report must include:
- phase_1 exact formal gate derivation;
- 69-sensor formal-state matrix summary;
- source families repaired/verified;
- before/after formal counts;
- per-pool/per-year formal coverage;
- 2017 usability;
- P5/P7 status;
- replay result and hashes if built;
- exact remaining blockers;
- gate result A or B;
- explicit confirmation no G formula/parameter/threshold, Job1 freeze, downstream Job2 block, or 2026 outcome changed.

current_status:
Synchronize CENTRAL/CURRENT_STATUS.md terminally:
- if READY_FOR_USER_FREEZE_DECISION: state data/PIT gate evidence is ready but G/V1 remains current and downstream Blocks B-G remain blocked until user approves formal G Version/Freeze transaction.
- if BLOCKED: retain JOB2_G_GATE_BLOCKED and list only concise canonical blockers.
Do not store transient exact-CI/terminal-ACK state in CURRENT_STATUS.

backups:
Backup Skill is required before any governance/model authority/navigation mutation.
Ordinary DATA evidence/source-manifest updates alone do not require backup.
If a backup is created, it is scoped and must not duplicate large raw/derived datasets.

no_agents:
Do not create new agents, subagents, workers, or parallel agent waves. Execute in the current executor only.

interruption_rule:
No voluntary interruption for phase completion, checkpoint, long duration, or context conservation.
Continue through source/PIT work and local verification.
A genuine unavailable external dependency/source, required user decision caused by an absent gate definition, unavoidable execution termination, or final exact-SHA remote CI are valid interruption/block conditions.

terminal_gate:
- Push only evidence-backed accepted changes.
- exact final main SHA governance.yml SUCCESS required before terminal ACK.
- no main mutation after exact-SHA green.

completion:
JOB2A_TWG_G_GATE_READY_FOR_USER_FREEZE_DECISION
JOB2A_TWG_G_GATE_BLOCKED
JOB2A_TWG_G_GATE_FAILED
