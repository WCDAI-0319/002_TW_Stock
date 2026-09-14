status: COMPLETE
task_id: JOB67R-MONSTER50-D31-D36-OUTCOME-INDEPENDENT-PROTOCOL-20260914
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 78d749acb55f40aee7f3a6493e272807ad1cfdd0
dispatch_parent_commit: a8afc45823bd2102a0db7fd8d17d1667c3c23bc4
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB67R

use_skills: SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md, SKILLS/research/SKILL.md

authority:
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/ROADMAP.md
- CENTRAL/WORKSPACE_POLICY.md
- MODEL/MODULE_CONTRACTS.md
- MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json
- MODEL/Monster50/MONSTER50_CURRENT_DEFINITION.md
- MODEL/Monster50/MONSTER50_CURRENT_INCUMBENT_SPEC.md
- MODEL/Monster50/MONSTER50_FREE_ONLY_RESEARCH_BOUNDARY.md
- MODEL/Monster50/MONSTER50_RESEARCH_LABEL_CONTRACT.md
- MODEL/Monster50/MONSTER50_CA_PATH_CONVENTION.md
- CODE/monster50/outcome_safe_incumbent.py
- CODE/monster50/run_research_proxy.py

target:
Create and freeze a transparent, outcome-independent D31/D36 research protocol inside the already-authorized free-only Monster50 lane. This is research-only. It may materialize a deterministic candidate stream and one-shot post-freeze research diagnostics, but it must not resolve or weaken any formal source/PIT dependency.

problem_brief:
- Formal raw-market/0050 and corporate-action foundations remain blocked and PIT_CERTIFIED-only.
- The user has chosen free-only research with censoring.
- Historical D23 pool choice, D30 numeric thresholds, and accepted D36 exclusions were selected with future outcomes and are diagnostic-only.
- Existing CODE/monster50/outcome_safe_incumbent.py is a reuse candidate, not presumed-valid authority. Audit it first against this task before reuse or repair.
- Goal: establish a fresh research-only candidate generator whose formula/protocol choices are demonstrably fixed without future labels, future returns, MFE/MAE, PnL/NAV, accepted legacy trades, or 2026 information.

stage_0_reuse_and_leakage_audit:
- Incrementally inspect only the authority and exact generator/replay dependencies needed for this task; no broad repo rescan.
- Audit existing M50-R2-D31STYLE-V1/default protocol and replay path for: feature provenance, threshold derivation, candidate cap/ranking, warmup, tie-breaks, dedup, CA handling, and any hidden outcome-selected inheritance.
- Historical D31/D36 clauses, D23 pool identities, D30 thresholds, and D36 exclusions may be semantic/archival reference only. Do not reuse an active choice merely because it appeared in the recovered incumbent. Any active choice must have an outcome-independent derivation recorded in this task.
- If the existing implementation already meets the exact protocol below, reuse it with evidence rather than rewriting. If not, create the smallest research-only repair/new generator; never modify the archival incumbent reconstruction to pretend it is deployable.

stage_1_protocol_freeze_before_outcomes:
Before reading or joining any research label/performance outcome for candidate selection, write and hash the complete research protocol. The frozen protocol must specify at minimum:
- allowed decision-time feature set and exact transformations;
- feature direction/combination rule and why each choice is outcome-independent;
- threshold/quantile procedure using only strictly-prior or same-decision-time non-outcome distributions as permitted by the boundary;
- minimum history/warmup;
- candidate tier semantics, candidate cap, rank/tie-break, Strong/Weak precedence if retained, date/code dedup order;
- treatment of missing values and ineligible rows;
- exact 2017-2025 range and explicit 2026 rejection;
- exact CA-censoring separation described below;
- protocol version/id and SHA256.

The protocol may use deterministic distributional constraints such as coverage, candidate-density, or strictly-prior feature quantiles, but may NOT choose or tune a formula/threshold because of future hit rate, forward return, MFE, MAE, PnL, NAV, 0050-relative performance, accepted legacy trades, or any research label. Do not search many formulas and then choose the one with best outcomes.

stage_2_candidate_stream:
- Generate the candidate stream from only decision-time inputs allowed by MONSTER50_FREE_ONLY_RESEARCH_BOUNDARY.md.
- Reject label_*, future-high/return fields, MFE, MAE, PnL, NAV, first-hit fields, accepted-trade flags, D20 outcome-selected fields, and 2026+ rows at the generator boundary.
- The formal dependency manifest stays unchanged; market proxy rows retain PIT_PROXY_RESEARCH_ONLY/PIT_AMBER state as applicable.
- Candidate stream must carry a visible research label such as: RESEARCH_ONLY — PIT_PROXY_RESEARCH_ONLY OR PIT_AMBER AS APPLICABLE — CA_CENSORED — OUTCOME_INDEPENDENT_CANDIDATE_STREAM.

stage_3_CA_censoring_without_entry_leakage:
- Formula generation and candidate ranking must NOT use knowledge that a future missing-term corporate action will occur; censor status is not a Select/Entry feature.
- After the outcome-independent candidate stream is frozen/materialized, apply the existing CA convention only to determine which research evaluation/trade paths are admissible.
- All paths crossing any of the 111 CA_SOURCE_MISSING_FAIL_CLOSED events remain excluded. Preserve the known residual framework of 70 strict trade paths / 250 research-label paths and recompute exact intersections for this candidate stream if needed.
- Never infer entitlement terms, adjusted returns, or labels for censored paths.

stage_4_one_shot_post_freeze_diagnostics:
- Only after the protocol artifact/hash and candidate stream are durably frozen may research labels be joined for one-shot diagnostics on uncensored admissible paths.
- Diagnostics may report candidate counts/density/stability, yearly coverage, label recall/hit-rate or other clearly research-only descriptive measures allowed by the frozen research-label contract.
- Do not alter the protocol after seeing those outcomes in this task. A poor result is still a valid result. Any new formula family or parameter change requires a later separately authorized research task whose protocol is frozen before inspecting the prior task's outcome for selection purposes.
- Do not optimize Profit/Exit, G/F1, allocation, sizing, NAV, Rapid20, or Job2 constructs.

formal_boundary:
- Do NOT mark fresh_select_entry_generator RESOLVED in CURRENT_REBUILT_DEPENDENCY_MANIFEST.json.
- Do NOT promote proxy/amber market data or censored CA evidence to PIT_CERTIFIED.
- Do NOT call the research generator deployed, formal, frozen-for-release, production, unbiased, full-universe, or CA-safe.
- Formal source lane remains BLOCKED regardless of research diagnostics.
- Paid acquisition remains closed by user policy.

implementation_and_outputs:
- Prefer a dedicated research protocol authority such as MODEL/Monster50/MONSTER50_D31_D36_RESEARCH_PROTOCOL.md rather than changing the formal dependency contract.
- Reuse or minimally repair CODE/monster50/outcome_safe_incumbent.py only if its lineage and behavior can satisfy the frozen protocol; otherwise add a clearly research-only generator without overwriting archival reconstruction.
- Add focused tests for outcome-column rejection, 2026 rejection, strictly-prior threshold behavior where used, deterministic protocol hash/replay, CA censor separation, and no formal promotion.
- Materialize compact candidate/diagnostic evidence under the existing Monster50 research derived/results paths. Avoid unnecessary large tracked artifacts.
- Update CENTRAL/CURRENT_STATUS.md replace-not-append with only the operative result and next gate.

acceptance:
- A complete protocol is durably written and hashed before any outcome-based diagnostic is consulted for candidate selection.
- Active feature/formula/threshold/cap/ranking choices have documented outcome-independent provenance; archived D23/D30/D36 outcome-selected choices are not silently inherited.
- Generator rejects forbidden future/outcome fields and 2026 rows and is deterministic.
- Candidate generation does not use future CA censor knowledge; censored-path exclusion occurs only in research evaluation/path admissibility.
- Every reported result carries RESEARCH_ONLY + actual PIT state + CA_CENSORED caveats.
- One-shot diagnostics, if produced, do not trigger same-task retuning.
- Formal source/PIT blockers and dependency manifest remain unchanged.
- No Profit/Exit optimization, G work, Rapid20 work, Job2+, allocation/NAV/PnL, paid acquisition, or 2026 access occurs.
- Relevant focused tests and workspace hygiene pass or exact blockers are recorded.
- Terminal recommendation is exactly one of:
  MONSTER50_D31_D36_RESEARCH_PROTOCOL_READY
  MONSTER50_D31_D36_RESEARCH_PROTOCOL_BLOCKED

outputs:
- MODEL/Monster50/MONSTER50_D31_D36_RESEARCH_PROTOCOL.md if protocol is established.
- RESULTS/JOB67R_MONSTER50_D31_D36_OUTCOME_INDEPENDENT_PROTOCOL_20260914.md
- Compact machine-readable protocol/diagnostic manifest if useful.
- Minimal research-only code/tests/derived evidence as required.
- CENTRAL/CURRENT_STATUS.md concise terminal sync.

completion: JOB67R_MONSTER50_D31_D36_OUTCOME_INDEPENDENT_PROTOCOL_COMPLETE | JOB67R_MONSTER50_D31_D36_OUTCOME_INDEPENDENT_PROTOCOL_BLOCKED | JOB67R_MONSTER50_D31_D36_OUTCOME_INDEPENDENT_PROTOCOL_FAILED
