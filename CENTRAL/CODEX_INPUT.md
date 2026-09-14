status: BLOCKED
task_id: JOB73R-MONSTER50-OUTCOME-INDEPENDENT-CHALLENGER-ROUND-20260914
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 16e203f7e60e96c91e8efeac2cc5f66cfcf5c525
dispatch_parent_commit: 5e7d15138593570786d4df286e30b15e1b14c0dd
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB73R

use_skills: SKILLS/research/SKILL.md, SKILLS/data/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/research/SKILL.md, SKILLS/data/SKILL.md

authority:
- README.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md
- DATA/DATA_CATALOG.md
- MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json
- MODEL/Monster50/MONSTER50_FREE_ONLY_RESEARCH_BOUNDARY.md
- MODEL/Monster50/MONSTER50_D31_D36_RESEARCH_PROTOCOL.md
- DATA/derived/monster50_job1/d31_d36_research_protocol_20260914/protocol_manifest.json
- DATA/derived/monster50_job1/d31_d36_research_protocol_20260914/diagnostics.json

target:
Run one bounded Monster50 Job1 research-only challenger round against the existing M50 research baseline. Freeze three distinct outcome-independent Select/Entry hypothesis families (M50-A, M50-B, M50-C) before any future-label join, materialize each candidate stream independently under the existing free-only / PIT-proxy / CA-censored boundary, then perform exactly one post-freeze descriptive comparison of M50 vs M50-A/B/C. This task must not resolve or modify the formal Monster50 PIT/source gate and must not retune any challenger after outcomes are observed.

naming:
- Call the existing frozen research protocol simply `M50` in human-readable outputs. Do not rename it V1.
- New challengers are `M50-A`, `M50-B`, and `M50-C` only.

shared_input_contract:
- Reuse exactly the decision-time feature set already admitted by MODEL/Monster50/MONSTER50_D31_D36_RESEARCH_PROTOCOL.md: date, code, industry_rs20, stock_vs_ind20, vol20, ret60, vol5_20, ret20, decision_time_only.
- Reject any future-return, future-high, hit label, MFE, MAE, PnL, NAV, accepted legacy trade, D20 outcome-selected evidence, CA censor field, 2026 outcome, or any other unlisted input before candidate generation.
- Use the preserved dated industry reconstruction; no static taxonomy backfill.
- Underlying market source remains `PIT_PROXY_RESEARCH_ONLY`; every challenger result must visibly remain `RESEARCH_ONLY ??PIT_PROXY_RESEARCH_ONLY ??CA_CENSORED ??OUTCOME_INDEPENDENT_CANDIDATE_STREAM`.
- Apply the existing 252 prior-row / 252 prior-session warm-up before any expanding-history percentile or median is available.
- All expanding-history percentile/median transforms for a signal date must use rows strictly before that date. Same-date values never enter their own historical reference distribution.
- Candidate generation must be completed and protocol/configuration SHA durably written before any label or CA-censor diagnostic join.
- Maximum retained candidates per date for every challenger: 5.

frozen_challenger_contracts:

M50-A_COMPOSITE_RANK:
- Purpose: continuous multi-factor strength ranking rather than threshold conjunction.
- For each eligible row compute expanding prior-only percentile ranks on [0,1]: p_industry_rs20, p_stock_vs_ind20, p_ret60, p_ret20, p_vol20.
- Exact score = p_industry_rs20 + p_stock_vs_ind20 + p_ret60 + p_ret20 - p_vol20.
- No eligibility threshold beyond complete finite admitted inputs and warm-up.
- Per date sort descending by exact score, then descending p_stock_vs_ind20, then ascending code; retain top 5.
- No vol5_20 input is used by M50-A.

M50-B_CONFIRMATION:
- Purpose: require broad agreement among independent decision-time confirmations without searched numeric cutoffs.
- Compute prior-only medians for industry_rs20, stock_vs_ind20, ret60, ret20, vol5_20.
- Base strength gate: industry_rs20 >= prior median AND stock_vs_ind20 >= prior median.
- Confirmation count = number true among [ret60 >= prior median, ret20 >= prior median, vol5_20 >= prior median].
- Eligible only when base strength gate is true AND confirmation_count >= 2.
- Rank per date by confirmation_count descending, then stock_vs_ind20 prior-percentile descending, then industry_rs20 prior-percentile descending, then ascending code; retain top 5.
- vol20 is not used by M50-B.

M50-C_LOW_VOL_TREND:
- Purpose: high relative strength and positive trend with explicit low-volatility preference.
- Compute prior-only percentiles/medians for admitted fields.
- Eligible only when: industry_rs20 >= prior 75th percentile AND stock_vs_ind20 >= prior 75th percentile AND ret60 >= prior median AND ret20 >= prior median AND vol20 <= prior 25th percentile.
- Rank per date by (p_industry_rs20 + p_stock_vs_ind20 + p_ret60 + p_ret20 - p_vol20) descending, then ascending code; retain top 5.
- vol5_20 is not used by M50-C.

freeze_and_leakage_barrier:
- Before inspecting any research label outcome for a challenger, persist that challenger's exact canonical configuration JSON, SHA256, formula text, admitted fields, sort/tie-break rules, warm-up, and candidate-cap contract.
- All three challenger protocol SHAs must be frozen before the coordinator receives any challenger outcome diagnostic.
- No formula, threshold, weight, feature direction, eligibility rule, rank rule, or candidate cap may change in JOB73R after any challenger label metric is observed.
- M50 is a fixed baseline only; do not modify its existing protocol or regenerate it with altered semantics.
- If implementation ambiguity exists, fail closed and report it; do not choose among variants by historical result.

execution_model:
- Use up to 3 non-overlapping research workers plus 1 coordinator.
- Worker A owns only M50-A protocol/materialization artifacts; Worker B only M50-B; Worker C only M50-C.
- Workers must not write a shared comparison file, CURRENT_STATUS, or each other's directories.
- Coordinator first verifies all three protocol SHAs/contracts are frozen and outcome-independent, then performs the single descriptive label/CA comparison and terminal integration.
- If agent/subagent execution is unavailable, execute the same scopes sequentially without changing contracts.

ca_and_label_diagnostic:
- Candidate generation cannot receive CA censor state.
- After each challenger candidate stream and protocol SHA are durably frozen, apply the existing evaluation-only CA entitlement window and existing research-label contract exactly as already owned by the M50 research boundary/protocol.
- Exclude every path crossing existing `CA_SOURCE_MISSING_FAIL_CLOSED` events; do not infer entitlement terms or adjusted economic returns.
- Perform exactly one post-freeze descriptive diagnostic per challenger. Do not run parameter sweeps or alternative formulas inside this task.

comparison_matrix:
Coordinator must compare M50, M50-A, M50-B, M50-C on the same research-only basis and report at minimum:
- total candidate count and candidates/day distribution;
- yearly candidate density for 2017-2025 where warm-up permits;
- CA-censored count and rate;
- admissible label-path count;
- descriptive admissible label hit rate and recall under the existing research label contract;
- stock/code concentration and top-concentration share;
- pairwise candidate overlap rates;
- each challenger's incremental candidates versus M50;
- year-by-year stability / dispersion of the above where meaningful.
The coordinator may state which challenger appears most promising for a future separately authorized research round, but may not promote it to formal M50, combine formulas, or alter any challenger based on these outcomes.

boundaries:
- Research-only Monster50 D31/D36 Select/Entry challenger work only.
- Formal Monster50 source/release lane remains BLOCKED wherever CURRENT_REBUILT_DEPENDENCY_MANIFEST.json requires PIT_CERTIFIED data. Do not edit that manifest to relax gates.
- Do not mark `fresh_select_entry_generator` RESOLVED.
- No new data acquisition campaign, source substitution, paid data, account creation, quote request, or terms acceptance.
- No Profit, Exit, Hold, D42/D43/D44, D69, D72, G/TW-G, F1, Rapid20, Crash, Recovery, allocation, sizing, execution, NAV, portfolio, or Job2+ work.
- Do not inspect or use 2026 strategy outcomes.
- Do not reuse D23 pools, D30 outcome-selected thresholds, D36 recovered exclusions, legacy accepted trades, or downstream performance to choose formulas.
- No multi-round optimization, grid search, Bayesian search, threshold sweep, weight search, feature-selection-by-outcome, or same-task repair based on hit rate.
- Attractive or poor diagnostic results remain research evidence only and cannot support production/freeze/release claims.
- No cleanup/archive/governance refactor in this task.

outputs:
- One canonical research protocol document or manifest set that records the exact frozen contracts and SHAs for M50-A/B/C without modifying M50 semantics.
- Separate derived artifact directories under DATA/derived/monster50_job1/ for M50-A, M50-B, and M50-C candidate streams, protocol manifests, and CA-censored diagnostic artifacts.
- One machine-readable M50_vs_A_B_C comparison matrix under DATA/derived/monster50_job1/.
- RESULTS/JOB73R_MONSTER50_OUTCOME_INDEPENDENT_CHALLENGER_ROUND_20260914.md as the single primary human-readable terminal result.
- CENTRAL/CURRENT_STATUS.md concise replace-not-append terminal sync.
- Focused tests for admitted-field rejection, 2026 rejection, prior-only transforms, deterministic tie-breaks/top-5 cap, protocol freeze-before-label barrier, and no post-outcome mutation.

acceptance:
- M50 baseline semantics and artifacts remain unchanged.
- M50-A/B/C each have a durable exact protocol/configuration SHA created before any outcome diagnostic for that challenger.
- The three challenger formulas exactly match this dispatch; no searched or outcome-selected parameter changes occur.
- Candidate generation uses only admitted decision-time fields and rejects future/downstream/censor inputs.
- Every historical reference statistic for a signal date uses strictly prior dates only.
- Each challenger is deterministic and retains at most 5 candidates per date with the exact frozen tie-break rules.
- CA censoring is evaluation-only and uses the existing fail-closed missing-entitlement rules.
- The comparison includes M50 + all three challengers and reports candidate density, yearly stability, censoring, admissible label metrics, concentration, overlap, and incremental candidates.
- No formal PIT/source gate is relaxed, no fresh_select_entry_generator resolution is claimed, and no 2026 outcome is used.
- Focused tests and relevant repository/data/ownership checks pass, or exact pre-existing/out-of-scope failures are reported without disguising them.
- Terminal result makes exactly one research recommendation: retain M50 as baseline, nominate at most one challenger for a future separately authorized round, or declare no challenger sufficiently promising. It must not deploy or merge that recommendation.
- Terminal recommendation is exactly one of:
  MONSTER50_CHALLENGER_ROUND_RESEARCH_COMPLETE
  MONSTER50_CHALLENGER_ROUND_RESEARCH_INCONCLUSIVE
  MONSTER50_CHALLENGER_ROUND_BLOCKED

completion: JOB73R_MONSTER50_OUTCOME_INDEPENDENT_CHALLENGER_ROUND_COMPLETE | JOB73R_MONSTER50_OUTCOME_INDEPENDENT_CHALLENGER_ROUND_BLOCKED | JOB73R_MONSTER50_OUTCOME_INDEPENDENT_CHALLENGER_ROUND_FAILED
