# Job4 Baseline V2 Adoption + Yellow75 Integration Test

status: USER_AUTHORIZED_REOPEN
task_id: JOB4-BASELINE-V2-YELLOW75-INTERACTION-20260928
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
mainline_job: JOB4
reopen_job: JOB4
authority_mode: GOVERNANCE_REOPEN
execution_scope: TASK
uses_2026_outcomes: false

## User decision

The user accepts the observed FALSE_BRAKE_YELLOW75 tradeoff:
- higher mean return is acceptable despite the measured 2022 return/MDD deterioration in its current standalone comparison.

The user also directs that the already-evaluated improved Job4 strategy candidate:
ROBUST_SELECT110_SEL070
= FMB + GLOBAL ret20 percentile Select >= 0.70 + 1% NAV per-code tradable target ceiling in YELLOW/ORANGE under Current G
should be promoted from "additional research tradeoff" to the new canonical Job4 research baseline.

This is NOT production Freeze and does not authorize Job4.5.

## Exact inherited facts

From the completed corrective package:
- FMB mean return: 25.2189%.
- ROBUST_SELECT110_SEL070 mean return: 27.6657% (+2.4468 pp).
- 7/8 invested years improve.
- 2022 return improves from -3.9776% to -3.1673%.
- 2022 MDD worsens from -9.9785% to -10.7358%.
- worst annual MDD improves from -23.8636% to -22.0742%.
- leader capital-day share rises materially and effective holdings decline.

FALSE_BRAKE_YELLOW75 versus Current G on FMB:
- mean return 26.1248% vs 25.2189% (+0.9059 pp).
- 2022 return -4.3294% vs -3.9776% (-0.3518 pp).
- 2022 MDD -10.3083% vs -9.9785% (-0.3298 pp).
- worst annual MDD unchanged at -23.8636%.

## Objective

1. Update canonical Job4 research baseline selection so ROBUST_SELECT110_SEL070 becomes:
   JOB4_RESEARCH_BASELINE_V2
   / PRE_EXECUTION_RESEARCH_BASELINE
   / PIT_PROXY_RESEARCH_ONLY
   / NOT_FROZEN.

2. Preserve FRONT_MIDDLE_BACK as prior incumbent/champion evidence, not current baseline.

3. Reclassify FALSE_BRAKE_YELLOW75 from a rejected G challenger to:
   USER_ACCEPTED_G_TRADEOFF__INTEGRATION_TEST_REQUIRED.

4. Run exactly one bounded matched 2x2 interaction on the corrected carrier:
   A. FMB + Current G
   B. FMB + Yellow75 G
   C. Baseline V2 + Current G
   D. Baseline V2 + Yellow75 G

5. Quantify:
   - annual return and 0050 excess;
   - arithmetic mean return;
   - geometric mean / chained-equivalent annual return for the fixed 2018-2025 invested-year vector;
   - 2022 return/MDD;
   - worst annual MDD;
   - utilization/idle cash;
   - leader capital-day share/effective holdings;
   - turnover;
   - main effects of strategy and G;
   - pair interaction;
   - whether Yellow75 adds value on top of Baseline V2 or was only useful on FMB.

6. Do not search additional thresholds or module families in this task.

## Decision objective and rule

Primary investment objective:
MAXIMIZE_LONG_HORIZON_GEOMETRIC_RETURN.

Interpretation:
- local annual underperformance, a modestly worse single-year MDD, or a locally worse module metric is acceptable when the same year-agnostic strategy produces a better long-horizon geometric-return profile and the downside change is not structurally catastrophic;
- do NOT require every calendar year to improve;
- do NOT use a strict Pareto rule that rejects any candidate merely because one year or one risk statistic worsens;
- still preserve hard structural guards: no leverage/cap invariant breach, no RED-risk bypass, no chronology/PIT leakage, no dependence on one exceptional year, no catastrophic drawdown regime change hidden by the average, and no 2026 fitting.

Because the research portfolio is YEARLY_RESET, report both:
- arithmetic mean annual return; and
- geometric mean / chained-equivalent annual return computed from the fixed annual-return vector, with exact definition recorded.
If an exact continuous full-window NAV with compatible semantics already exists, report it as an additional diagnostic rather than silently replacing YEARLY_RESET.

The already-proven C cell (Baseline V2 + Current G) is the new canonical Job4 research baseline regardless of the new D interaction result.

For G:
- if Yellow75 on top of Baseline V2 raises the long-horizon geometric-return objective and its downside behavior remains within the same qualitative risk regime, record Yellow75 as the preferred G research variant even if some individual years/MDD cells worsen;
- if Yellow75 lowers the long-horizon geometric objective or causes a material structural downside-regime deterioration, retain Current G in Baseline V2 and preserve Yellow75 as a tested alternative.

Do not silently combine Yellow75 into the canonical baseline without reporting the interaction evidence.

## Knowledge non-regression

Update CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json:
- record Baseline V2 adoption;
- retain prior FMB conclusions;
- retain Yellow75 standalone annual results;
- retain the distinction that broad per-G full-strategy specialization lacks robust support, while localized G-conditioned sizing/risk control can add value.

No durable prior conclusion may regress to unknown.

## Jev — active Codex invocation

Jev is NOT passive in this task. Codex must proactively invoke Jev when a material trade-off or state-ranking question exists.

The repository adapter is expected to call the current official TypeSafe System One API:
- POST https://api.typesafe.ai/v1/systemone
- GET https://api.typesafe.ai/v1/models for model discovery/verification when needed.

Credential authorization for this task:
- Codex MAY read the local gitignored .env file solely to obtain TYPESAFE_API_KEY and/or JEV_API_KEY if present;
- the value may only be loaded into process memory/environment for authentication;
- never print, echo, log, serialize, hash for disclosure, commit, or copy the secret into evidence;
- never add .env to Git or terminal artifacts;
- evidence may record only credential presence=true/false, service status, model id, typed response, probabilities/confidence, and safe timing metadata.

Required active Jev calls:
1. after the deterministic 2x2 metrics are complete, proactively ask Jev to assess the named choices:
   - BASELINE_V2_CURRENT_G
   - BASELINE_V2_YELLOW75
   using compact deterministic facts including geometric return, arithmetic mean, 2022 return/MDD, worst MDD, utilization, turnover, strongest-year exclusion, and interaction effect;
2. ask a typed trade-off question focused on LONG_HORIZON_RETURN_MAXIMIZATION with local trade-offs allowed;
3. optionally ask a second independent typed question on whether the downside change represents a qualitatively different risk regime;
4. preserve probabilities/confidence and uncertainty; Jev is advisory and cannot override deterministic guards or user authority.

Do not wait for Jev to 'intervene'. Codex initiates the calls directly at the decision point.

If the local .env contains no usable credential or authentication still fails, record the exact non-secret failure class and keep JEV_CAPABILITY_BLOCKED. Do not fabricate live Jev output.

## Terminal

Produce:
- RESULTS/JOB4_BASELINE_V2_YELLOW75_INTERACTION_20260928.md
- 2x2 annual/matched interaction evidence
- updated decision record
- updated knowledge registry
- exact lineage
- exact pushed-SHA CI
- terminal ACK

Stop at Job4 user gate.
No Job4.5 READY.
No Freeze.
No Job5/6.
No 2026 outcomes.