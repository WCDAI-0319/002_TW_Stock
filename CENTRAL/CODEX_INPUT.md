status: COMPLETE
task_id: JOB75R-M50-LEGACY-LEDGER-RECOVERY-AND-ARCHIVED-REPLAY-20260915
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 03bf535569de6d3175efa4b28ce9be643644959f
dispatch_parent_commit: ccb01e2d37783da0b2dc8579c18e8e33df4bc30b
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB75R

use_skills: SKILLS/research/SKILL.md, SKILLS/data/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/research/SKILL.md, SKILLS/data/SKILL.md, SKILLS/performance/SKILL.md

authority:
- README.md
- AGENTS.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md
- MODEL/RUN1_FINAL_SELF_CONTAINED_SPEC.yaml
- MODEL/Monster50/MONSTER50_CURRENT_DEFINITION.md
- MODEL/Monster50/MONSTER50_CURRENT_INCUMBENT_SPEC.md
- MODEL/Monster50/MONSTER50_RESEARCH_LABEL_CONTRACT.md
- RESULTS/JOB_1_MONSTER50_INCUMBENT_RECOVERY.md
- RESULTS/JOB74R_M50_SAME_LINEAGE_SYNTHESIS_AND_SELECTOR_BENCHMARK_20260915.md

objective:
Recover, with exact provenance, the two historical artifacts now blocking interpretation of Monster50 lineage:
1. the archived D24 candidate ledger (or byte/semantic-equivalent artifact actually used by the 2026-09-09 incumbent recovery), and
2. the original D20/Type1 industry-multiplier ledger / exact numerical mapping and associated candidate score inputs.
Then replay only what is exactly recoverable. Do not invent missing values or create a new model.

known_anchor:
- Commit `36ee324f3b6a3090a32760ceff4b0f7e7e2bee32` (`Recover Monster50 incumbent and record blocker`) explicitly states that the Run Two reconstruction was executed against an archived D24 candidate table and reproduced 59 post-D36 entries across 26 active months.
- Its parent is `7c91a44beec0b980ef31e1891137a92799b40672`.
- Exact recovered D31/D36 clauses already live in `MODEL/Monster50/MONSTER50_CURRENT_INCUMBENT_SPEC.md`; do not rediscover them.
- JOB74R established that neither the D24 ledger nor the numerical D20 multiplier ledger is present in current active authority paths.

search_scope_and_order:
Use incremental targeted recovery only. Do NOT broad-rescan Run One.
1. Inspect the exact recovery commit `36ee324...`, its parent, changed scripts/tests, command references, paths, package names, and any path strings identifying the D24 input used at that time.
2. Follow only exact pointers from that evidence into Git history (`git show`, `git log --all -- <exact path>`, exact-tree/blob inspection) and scoped `HISTORY/Backup` locations.
3. Search exact historical identifiers only: `D24`, `M50D23-0001`, `M50D23-0006`, `D20`, `Type1`, `industry_multiplier`, `multiplier`, `candidate_fundamental_raw_score`, `legacy_fundamental_signal`.
4. If a referenced artifact existed outside tracked Git but is still locally present in an immutable Run One package/backup, identify its exact path/package, compute hash, record provenance, and copy only into the JOB75R derived evidence area. Never mutate the source.
5. Stop expanding search scope when these exact evidence chains are exhausted. No generic whole-repo or whole-history content scan.

recovery_rules:
For every recovered artifact, record: original commit/package/path, current recovery path, byte SHA-256, row count/schema where applicable, and whether status is EXACT_BYTES, EXACT_SEMANTIC_EQUIVALENT, REFERENCE_ONLY, or NOT_RECOVERED.
- Never infer missing D20 multiplier numbers from downstream performance.
- Never infer D24 pool membership from the final 59 entries.
- Do not treat conceptual descriptions as an exact ledger.
- Preserve recovered artifacts under `DATA/derived/monster50_job1/job75r_legacy_recovery_20260915/` with a machine-readable provenance manifest.

archived_finetuned_replay:
If the D24 candidate ledger (or proven semantic-equivalent source) is recovered sufficiently to reproduce the archived D23/D30/D31/D36 selector:
- Apply the already-recovered exact D31/D36 logic without retuning it.
- Use the existing Monster50 label contract: signal date d, next tradable open entry, +50% future high within next 20 code sessions.
- Preserve existing CA fail-closed censor semantics.
- 2017-2025 outcomes are allowed for this historical research replay.
- Report exact candidate count, CA-admissible count, positives, hit rate/precision, date-code recall, episode recall sensitivity, distinct codes, year distribution, industry concentration, and lead time.
- Verify whether the archived replay again reproduces the historical 59 post-exclusion entries; any mismatch must be explained, not patched by tuning.
- Compare descriptively against JOB74R M50-B capped/uncapped and Rapid20 cross-label rows. Do not merge formulas.
If exact replay cannot be completed, preserve the strongest exact evidence and state the precise missing artifact/field.

legacy_multiplier_replay:
If exact D20/Type1 multiplier mapping and required decision-time inputs are recovered:
- Reconstruct the original multiplier calculation exactly as evidenced; no reinterpretation.
- Benchmark its historical candidate/score behavior under the same 2017-2025 Monster50 research label only where the recovered artifact supports a deterministic replay.
- Report the numerical mapping, formula, candidate density, hit rate, date-code/episode recall, and overlap with M50-B.
- Do NOT combine it with M50-B in JOB75R; this job is recovery + replay only. Combination is a later decision after exact recovery.
If only conceptual lineage is found, report it as REFERENCE_ONLY and do not fabricate a numerical replay.

agent_policy:
- SINGLE existing/reused executor only.
- Do not create, spawn, or dispatch any new agent/subagent/worker.
- Same Monster50 lineage must reuse/resume the existing research executor/context. If direct resume is unavailable, use compact baton/state handoff to an already-existing executor context; new-agent creation is not authorized.

boundaries:
- 2017-2025 research outcomes are allowed.
- 2026 remains sealed; no 2026 strategy outcome, price-based validation, tuning, or comparison.
- No new M50-B tuning, no new hybrid design, no Rapid20 modification.
- No Profit/Exit/Hold/G/TW-G/Crash/Recovery/portfolio/Job2 work.
- No formal PIT/source certification changes.
- No broad Run One rescan.
- No cleanup/archive/governance refactor beyond normal Temporary Sweep.

outputs:
- `DATA/derived/monster50_job1/job75r_legacy_recovery_20260915/recovery_manifest.csv` (or equivalent machine-readable manifest).
- Recovered raw/equivalent evidence only if actually found, stored under the same scoped directory.
- Archived fine-tuned replay metrics/table if reproducible.
- D20 multiplier replay metrics/table if reproducible.
- `RESULTS/JOB75R_M50_LEGACY_LEDGER_RECOVERY_AND_ARCHIVED_REPLAY_20260915.md` as primary terminal result.
- `CENTRAL/CURRENT_STATUS.md` concise replace-not-append terminal sync.

verification:
- Reuse the existing recovered Python runtime if needed; do not install another runtime unless the existing one is unusable and the task cannot proceed without it.
- Focused tests only for recovered-artifact parsing/replay semantics and no-2026 barrier.
- Verify hashes/provenance before any performance claim.
- Temporary Sweep before terminal completion.

terminal_recommendation_exactly_one_of:
- JOB75R_LEGACY_RECOVERY_COMPLETE
- JOB75R_LEGACY_RECOVERY_PARTIAL
- JOB75R_LEGACY_RECOVERY_BLOCKED

completion: JOB75R_M50_LEGACY_LEDGER_RECOVERY_AND_ARCHIVED_REPLAY_COMPLETE | JOB75R_M50_LEGACY_LEDGER_RECOVERY_AND_ARCHIVED_REPLAY_BLOCKED | JOB75R_M50_LEGACY_LEDGER_RECOVERY_AND_ARCHIVED_REPLAY_FAILED
