status: COMPLETE
task_id: JOB58R-G-CRASH-REGIME-CANDIDATE-TOURNAMENT-20260913
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: dd04628ce2247e272a126daca628178f3d48b38e
dispatch_parent_commit: eb7a14081bf24a8c128e0910021d18b5a61577a2
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB58R

use_skills: SKILLS/backup/SKILL.md, SKILLS/cleanup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- CENTRAL/CURRENT_STATUS.md
- RESULTS/JOB48_TWG_RED_LINE_RECOVERY_AND_RESUME_20260913.md and official 2017-2025 TAIEX close/event registry
- RESULTS/JOB50_TWG_RED_PREPEAK_REEVALUATION_20260913.md
- RESULTS/JOB51_GOV_EXECUTOR_PREPEAK_RESEARCH_20260913.md
- RESULTS/JOB52_STAGE0_G4_CONTRACT_20260913.json through RESULTS/JOB52_STAGE6_G4_TERMINAL_20260913.md
- RESULTS/JOB57R_G_EXISTING_FOUNDATION_VALIDATION_TUNING_20260913.md and companion evidence
- DATA/derived/tw_g_job1/historical_daily_foundation_twg3_20260913/
- CODE/tw_g/g4_research.py
- CODE/tw_g/g4_safety.py
- TW-G3 canonical engine/state artifacts referenced by CURRENT_STATUS
- RESULTS/JOB56D_G5_CLOSURE_AND_FALLBACK_20260913.md; G5 source/data branch remains closed
- CENTRAL/WORKSPACE_POLICY.md

target:
Run a bounded five-candidate G crash-regime tournament on the existing 2017-2025 foundation. The objective is not to predict every crash before the peak and not to treat a 10% drawdown as an automatic crash. Instead, rank candidates by how well they distinguish sustained crash/regime deterioration from temporary shock/pullback conditions, while reacting progressively from Yellow/Orange to Red before damage becomes excessive. Return a Pareto-style comparison for user selection; do not auto-promote a winner.

core_contract:
- The event peak and peak-to-drawdown path are EX-POST EVALUATION REFERENCES ONLY. They must never be provided to a candidate as an input.
- For each canonical major/severe crash event, record first YELLOW, ORANGE, and RED relative to the event peak: date, sessions from peak, drawdown from peak at first state entry, and whether RED occurred pre-peak, 0..-5%, -5..-10%, or below -10%.
- The -10% level is a ranking/reference band, NOT a hard pass/fail condition. Earlier valid RED response is better, but a candidate is not automatically rejected solely because one event crosses -10% before RED.
- Pre-peak warning remains a bonus rather than a hard requirement.
- A one-day/short-lived market shock must not automatically force RED. Candidates should use existing causal technical/structural context to distinguish transient shock from persistent deterioration.
- Existing macro/fundamental context may be used only where it already exists in the frozen foundation with explicit causal timing/provenance. Non-stressed macro/fundamental context may delay/cap an initial shock response at Yellow/Orange, but sustained technical/structural deterioration must be able to override it. Missing context must not be imputed as “good fundamentals.”

candidate_roster:
Freeze exactly these five named policy profiles plus immutable TW-G3 benchmark BEFORE scoring tournament outcomes. No sixth candidate or post-result replacement is allowed.
- C1_FAST_DAMAGE: emphasizes causal price damage/velocity and early escalation; lowest confirmation burden; accepts more false alarms in exchange for earlier RED.
- C2_BALANCED_CONFIRMATION: balances price damage, trend persistence, breadth/market-internals, volatility/stress, and available macro/fundamental context.
- C3_STRUCTURAL_CONFIRMATION: requires broader multi-domain and persistence confirmation before RED; intended to minimize false crash declarations.
- C4_SHOCK_FILTER: explicitly treats isolated 1-3 session price shocks as Yellow/Orange unless repeated price deterioration plus structural confirmation persists; existing non-stressed macro/fundamental context is a soft shock filter, never a permanent RED veto.
- C5_RECOVERY_AWARE: uses balanced crash-entry logic but stronger recovery/hysteresis design so RED is not held excessively after structural recovery; must still preserve crash-entry responsiveness.
- TW-G3: immutable canonical benchmark, evaluated on the same state-level event framework where comparable.

candidate_input_boundary:
- Reuse only frozen 2017-2025 signals/features already available to TW-G3/JOB52/JOB57R at dispatch start.
- No new source, feature family, acquisition, transformation family, or 2026 data.
- Candidate input mapping must be causal and hash-frozen before tournament scoring. Preserve PIT/source-integrity flags; PIT_AMBER/research-only inputs remain explicitly research-only and cannot be silently upgraded.
- Use only existing causal price-damage/drawdown, velocity, trend, breadth/internals, volatility/stress, positioning/liquidity, and macro/fundamental context that is actually present. If a profile lacks an available domain on a date, fail closed to the remaining observed domains rather than fabricate data.
- Parameterization must remain bounded. Each named profile may use a tiny preregistered training-fold-only grid for thresholds/persistence/smoothing, but the five named profiles are the entire tournament. No hidden sub-candidate may be promoted as a sixth profile.

shock_control_contract:
- Before candidate scoring, freeze a non-crash shock/pullback control registry from 2017-2025 using only ex-post price-path labels for EVALUATION, not candidate inputs.
- The control registry must represent temporary shocks/pullbacks that show meaningful short-horizon damage but do not develop into the canonical major/severe crash events. Freeze exact mechanical criteria and hashes before scoring candidates; do not cherry-pick anecdotes after seeing candidate behavior.
- Report, for every candidate, how often such controls trigger YELLOW, ORANGE, or RED; duration in RED; and time to normalize.
- The purpose is to distinguish “large move” from “persistent crash regime,” not to suppress all defensive response. Yellow/Orange on temporary shocks can be appropriate; premature/prolonged RED is penalized.

evaluation:
Rank candidates on a multi-dimensional/Pareto basis rather than a single hard threshold:
1. Crash response timing: event-peak to first Y/O/R, drawdown-at-first-RED, and pre-peak bonus.
2. Structural discrimination: sustained deterioration should escalate; temporary shock/pullback should usually remain Yellow/Orange or normalize quickly.
3. Calm false-warning burden: especially RED burden outside crash windows.
4. Future-downside association: use comparable state-severity/ordinal risk association with DD20/DD60/DD120 for all candidates; continuous Safety association may be auxiliary where available but must not make TW-G3 appear artificially incomparable.
5. Recovery/re-entry: RED exit lag, Wave1/Wave2 or equivalent recovery timing where available, and avoidance of prolonged defensive lock after recovery.
6. Cross-event/year concentration and leave-one-event-out robustness.
7. State churn/hysteresis quality: avoid one-day Red flicker and repeated whipsaw.
- Misses and false alarms remain symmetric at the overall decision level, but report the full trade-off rather than collapsing everything to one scalar.
- Do not use downstream PnL, allocation, sizing, NAV, Profit_Sum, portfolio returns, or 2026 outcomes to rank candidates.

output_contract:
- Produce one compact comparison table covering TW-G3 + C1..C5.
- Produce per-event crash timing rows and a separate shock/pullback control table.
- Produce a Pareto-front summary naming non-dominated candidates and explaining the trade-off in plain terms, e.g. earliest defense vs lowest false RED vs fastest recovery.
- Do NOT automatically choose/promote one canonical G. Terminal outcome should require user selection unless all five challengers are clearly dominated/invalid.
- Terminal recommendation is exactly one of:
  G_TOURNAMENT_READY_FOR_USER_SELECTION
  G_TOURNAMENT_NO_CREDIBLE_ALTERNATIVE
- `G_TOURNAMENT_READY_FOR_USER_SELECTION` means 2+ credible non-dominated choices (which may include TW-G3) are available for the user to choose among.
- `G_TOURNAMENT_NO_CREDIBLE_ALTERNATIVE` means the challengers fail to provide a credible trade-off versus TW-G3; TW-G3 remains canonical by default.
- Any challenger remains research-only in this job. No canonical mutation occurs until an explicit later user selection/promotion job.

boundaries:
- 2026 remains completely sealed.
- No G5 source/data reopening, no source search/acquisition, no paid/application/user-supplied new data.
- No new feature family or open-ended architecture search.
- No downstream strategy/PnL/Job2 metric in tuning or ranking.
- No canonical G promotion in this job.
- Do not modify TW-G3 formulas/weights/thresholds/state behavior or CODE/tw_g/engine.py.
- No unrelated cleanup or governance refactor.

acceptance:
- Exact C1..C5 roster and candidate input/parameter contracts are hash-frozen before tournament outcome scoring.
- Event peak is demonstrably evaluation-only; candidate computations remain causal.
- A frozen mechanical shock/pullback control registry exists before candidate scoring and is separate from canonical crash events.
- All six rows (TW-G3 + C1..C5) receive state-level comparable metrics wherever logically defined; no spurious zeros for unavailable continuous metrics.
- Per-crash output includes drawdown-at-first-RED with the descriptive bands pre-peak / 0..-5 / -5..-10 / below -10.
- Temporary-shock evaluation explicitly records Yellow/Orange/Red behavior and RED duration.
- Macro/fundamental context is used only if already present and causal; missing values are not treated as healthy context.
- Chronological OOS / training-only parameter choice is preserved; LOEO and concentration checks are reported.
- No portfolio-performance metric participates in selection.
- Result includes Pareto/non-dominated shortlist and explicit trade-offs for user choice.
- Terminal recommendation is exactly G_TOURNAMENT_READY_FOR_USER_SELECTION or G_TOURNAMENT_NO_CREDIBLE_ALTERNATIVE.
- No challenger is promoted canonical automatically; CURRENT_STATUS first Next Gate is user selection if READY, otherwise Job1 mainline review.
- Relevant tests/checks plus rule audit, workspace hygiene, and Temporary Sweep pass or exact blockers are recorded.
- CODE/tw_g/engine.py remains byte-identical to JOB58R start.
- Push only the terminal main checkpoint, then publish matching gpt-dispatch terminal ACK.

completion: JOB58R_G_CRASH_REGIME_TOURNAMENT_COMPLETE | JOB58R_G_CRASH_REGIME_TOURNAMENT_BLOCKED | JOB58R_G_CRASH_REGIME_TOURNAMENT_FAILED
