status: COMPLETE
task_id: JOB69R-PROJECT-WIDE-PROSPECTIVE-PIT-CAPTURE-BOOTSTRAP-20260914
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: ad32a2d8dbfef4e705ef97bc2971ec174eca697d
dispatch_parent_commit: 74700844da37326ac76c4e120e419c03415d43d0
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB69R

use_skills: SKILLS/data/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md

authority:
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md
- DATA/PROJECT_DATA_TRUST_POLICY.md
- DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv
- DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv
- DATA/derived/project_data_audit/prospective_capture_plan.csv
- DATA/DATA_CATALOG.md
- DATA/SOURCE_MANIFEST.md
- MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv
- MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md
- MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json
- MODEL/Monster50/MONSTER50_CA_PATH_CONVENTION.md
- MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md
- CODE/research/pit_evidence.py
- CODE/research/project_data_audit.py

objective:
Execute the next gate established by JOB68R: bootstrap a repeatable project-wide prospective PIT capture path and obtain the first live evidence batch for every current free-source route that can be reached now. This task is source/data work only. It does not relax historical standards, tune models, or inspect 2026 strategy outcomes.

core_rule:
- Prove the future source chain can actually be captured before historical relaxation.
- One reachable URL or one successful fetch is NOT enough for FORWARD_PIT_CERTIFIABLE.
- A first live capture is evidence toward certification, not certification by itself.
- Only DATA/PROJECT_DATA_TRUST_POLICY.md governs project-wide source-tier promotion; model-specific contracts may remain stricter.
- Free-only policy remains binding.

stage_0_reuse_and_scope:
- Incrementally reuse JOB68R artifacts and CODE/research/pit_evidence.py / project_data_audit.py. Do not rebuild the 86-row inventory from scratch unless a targeted inconsistency requires it.
- Cover all source routes referenced by the 86 current dependency rows, including all 69 G sensors. Deduplicate shared provider/endpoint captures where one immutable raw observation legitimately supports multiple dependencies, while preserving explicit per-dependency lineage.
- Do not broaden into deprecated, legacy-only, archived, or ROADMAP-only inputs.

stage_1_exact_live_route_resolution:
For every current source_id in DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv:
- replace generic source-family wording with the most exact defensible free provider/product/endpoint/table identity that can be established now;
- record required fields/units/coverage/frequency and publication semantics where available;
- determine whether raw bytes/content can be retained immutably;
- determine whether acquisition timestamp, published timestamp, schema/version, revision/overwrite behavior, and missing/outage behavior can be observed or defensibly documented;
- if a route is blocked by login, anti-bot, missing required fields, unstable endpoint, inaccessible publication metadata, or paid-only access, record the exact blocker. Do not substitute a paid or unapproved vendor.
- do not invent precision where source documentation is ambiguous; leave exact fields PENDING_EVIDENCE with an explicit blocker.

stage_2_capture_runner:
- Build the smallest reusable capture runner/adapters needed to execute the registry prospectively. Prefer extending CODE/research/pit_evidence.py or adding one focused CODE/research/forward_pit_capture.py rather than model-specific collectors.
- Runner must write each observation under a source-specific immutable evidence path, preferably DATA/raw/forward_pit/<source_id>/<retrieval_timestamp>/, using repository data rules for tracked/untracked raw artifacts.
- For each observation preserve at minimum: source_id, source URL/identity, offset-aware retrieved_at, published_at if exposed, conservative available_at rule, HTTP/source status where applicable, schema/content metadata, SHA256 of retained raw payload, and capture result.
- Never overwrite a prior observation. Re-fetches must create new observation records.
- Add focused tests for deterministic metadata/hash generation, append-only observation paths, missing/publication metadata handling, and 2026-outcome isolation.

stage_3_initial_live_capture:
- Attempt one current live prospective observation for every distinct free source route that is actually reachable in this environment.
- For shared source routes, capture once when valid and map the evidence to every dependent row.
- A same-session re-fetch may be used to test overwrite/revision behavior but MUST NOT be counted as a second publication cycle for certification.
- Do not inspect any 2026 strategy return, trade outcome, hit label, MFE/MAE, PnL/NAV, or model-performance artifact. Source values/timestamps/schema/provenance are allowed.
- Do not open the 2026 model holdout for tuning or validation.

stage_4_registry_and_capture-plan_update:
Update DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv and derived capture-plan evidence so every source has:
- exact current route or exact blocker;
- first-capture evidence path/hash/time when successful;
- actual automation feasibility;
- frequency class and the exact additional evidence required before certification;
- status using only the project policy states.

Do NOT promote a source to FORWARD_PIT_CERTIFIABLE merely because this job captured it once. Promotion is allowed only if independent pre-existing + current prospective evidence already satisfies the frequency-appropriate repeated-observation gate and the validator proves it. Otherwise remain FORWARD_PIT_CAPABLE_PENDING_EVIDENCE.

stage_5_frequency_appropriate_next_gate:
Produce a compact schedule/evidence matrix that says what each source still needs, for example:
- DAILY: multiple distinct trading/publication sessions plus at least one prior-observation re-fetch/revision check when meaningful;
- WEEKLY/MONTHLY/QUARTERLY: distinct actual publication cycles or source-native immutable version evidence sufficient under policy;
- EVENT: multiple actual events when available, or exact official publication/version contract plus retained live event observations; remain pending if evidence is not enough;
- MIXED: split by the actual underlying source cadence rather than treating MIXED as certification evidence.
Do not create a daemon/global watcher or scheduled workflow in this task. Deliver a deterministic repeatable command and exact next-observation requirements so later runs can accumulate evidence without re-researching source identity.

formal_boundaries:
- No historical reconstruction or historical-relaxation promotion in this task.
- No Monster50/ Rapid20/ G/ Crash/ Recovery formula, parameter, threshold, ranking, Profit/Exit, allocation, sizing, NAV, or performance research.
- No paid acquisition, quote request, paid account, subscription, or terms acceptance.
- No certification by assertion; statuses must follow evidence.
- Existing stricter Monster50/Rapid20/TW-G formal contracts remain intact unless this task only adds truthful source-evidence references without relaxing them.

outputs:
- reusable prospective capture code/tests, preferably CODE/research/forward_pit_capture.py plus focused tests if pit_evidence.py alone is insufficient;
- DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv updated with exact live-route/evidence state;
- DATA/derived/project_data_audit/prospective_capture_plan.csv updated or regenerated;
- DATA/derived/project_data_audit/forward_capture_bootstrap_20260914.csv (or equivalently compact machine-readable first-capture status);
- immutable raw/metadata evidence under DATA/raw/forward_pit/ according to data tracking policy;
- RESULTS/JOB69R_PROJECT_WIDE_PROSPECTIVE_PIT_CAPTURE_BOOTSTRAP_20260914.md;
- CENTRAL/CURRENT_STATUS.md concise replace-not-append sync.

acceptance:
- Every distinct current free source route is attempted or has an exact reason it cannot be attempted now.
- Every one of the 86 current dependencies, including all 69 G sensors, maps to an exact source evidence result or exact blocker through the registry/lineage.
- Successful observations retain immutable payload/hash/retrieved_at and publication/available-at semantics to the extent exposed; ambiguity remains explicit.
- No prior observation is overwritten.
- No first capture is misrepresented as frequency-appropriate repeated evidence.
- Every pending source has an exact remaining evidence requirement and repeatable capture command/path.
- Any source promoted to FORWARD_PIT_CERTIFIABLE has explicit repeated evidence and passes the project validator; otherwise it remains pending or is downgraded to an exact blocker state.
- 2026 strategy outcome seal remains intact.
- Focused tests pass or exact blockers are recorded; workspace hygiene is reported.
- Terminal recommendation is exactly one of:
  PROJECT_WIDE_PIT_CAPTURE_BOOTSTRAP_READY
  PROJECT_WIDE_PIT_CAPTURE_BOOTSTRAP_PARTIAL
  PROJECT_WIDE_PIT_CAPTURE_BOOTSTRAP_BLOCKED

completion: JOB69R_PROJECT_WIDE_PROSPECTIVE_PIT_CAPTURE_BOOTSTRAP_COMPLETE | JOB69R_PROJECT_WIDE_PROSPECTIVE_PIT_CAPTURE_BOOTSTRAP_BLOCKED | JOB69R_PROJECT_WIDE_PROSPECTIVE_PIT_CAPTURE_BOOTSTRAP_FAILED
