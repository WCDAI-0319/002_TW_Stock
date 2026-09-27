# Job4 Baseline V2 Adoption + Yellow75 Integration Test

status: USER_AUTHORIZED_REOPEN
task_id: JOB4-BASELINE-V2-YELLOW75-INTERACTION-20260928
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
mainline_job: JOB4
reopen_job: JOB4
authority_mode: GOVERNANCE_REOPEN
execution_scope: ROADMAP_JOB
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

6. Do not search new thresholds or invent new module families in this task. Existing previously tested candidates may be salvaged under the objective-function correction below.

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


## Legacy Candidate Salvage Sweep — objective-function correction

The user's primary objective is long-horizon geometric return maximization. Prior research may have rejected candidates under a stricter local/Pareto rule (for example one bad year, a modest MDD deterioration, or failure to beat 0050 in every target year). Those are not automatically invalid under the current objective.

This task MUST perform a reuse-first salvage sweep over existing Job3/Job4 candidate registries, rejection ledgers, decision packages and already materialized replay outputs. Do not broad-rescan the repository and do not recreate old root-cause work.

### Rejection taxonomy

Every previously rejected candidate/path that is directly relevant to the current architecture must be classified into exactly one of:

- REJECTED_INVALID
  - hindsight/leakage/future-label dependence;
  - PIT/source/semantic invalidity that makes the rule non-executable;
  - cap/leverage/accounting/engine invariant failure;
  - broken chronology or unreconciled engine semantics;
  - effect disappears under the correct matched control / wrong causal interpretation;
  - 2026 hindsight;
  - unrecoverable provenance.

- REJECTED_LOCAL_TRADEOFF
  - one or more years worsened;
  - local MDD/downside metric worsened modestly;
  - failed strict Pareto dominance;
  - did not beat 0050 in every diagnostic year;
  - benefit concentrated but still positive after strongest-year exclusion;
  - risk/return tradeoff was previously outside a stricter objective but remains executable and causally interpretable.

- REJECTED_DOMINATED
  - valid/executable but clearly inferior to another already tested candidate on the long-horizon objective with no compensating risk/complexity benefit.

- ACTIVE_SALVAGE_CANDIDATE
  - previously rejected mainly for local tradeoff reasons and still semantically compatible with Baseline V2 / the locked G architecture.

### Canonical governance

Update CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json so durable rejected paths carry this taxonomy. A future objective-function change may reopen REJECTED_LOCAL_TRADEOFF, but must not resurrect REJECTED_INVALID without new evidence that fixes the invalidity.

The conclusion-regression guard must treat these classes as durable knowledge.

### Salvage evaluation

For each ACTIVE_SALVAGE_CANDIDATE:
1. reuse existing replay/evidence if exact semantics match;
2. if only compatibility projection to Baseline V2 is missing, run the minimum bounded matched projection;
3. compute:
   - long-horizon geometric mean / chained-equivalent annual return;
   - arithmetic mean annual return;
   - strongest-year exclusion;
   - 2019/2024/2025 diagnostic-year effects;
   - 2022 return/MDD;
   - worst annual MDD;
   - utilization;
   - turnover/cost sensitivity where existing evidence exists;
   - incremental effect on Baseline V2;
4. do not require every year to improve;
5. do not invent new thresholds or new module families;
6. combine only candidates that are individually executable, semantically compatible and non-redundant.

### Composite salvage

After individual salvage triage, test only the small set of non-dominated survivors in bounded combinations with Baseline V2 and the Current-vs-Yellow75 G choice.

Use staged/factorial ablation to separate:
- Baseline V2 main effect;
- salvaged candidate main effect;
- Yellow75 G effect;
- interactions.

Do not add historical gains from different engines as if they were additive.

### Active Jev use for salvage

Codex MUST proactively call Jev DURING salvage triage, not only at the end.

Two-stage rule:

STAGE A — deterministic hard-invalid filter
- leakage / future labels;
- PIT/source/semantic invalidity;
- cap/leverage/accounting/chronology failure;
- unreconciled engine incompatibility;
- 2026 hindsight;
- wrong causal claim proven by matched control.
These are REJECTED_INVALID and are not sent to Jev as candidates to revive.

STAGE B — Jev salvage triage
For every executable candidate previously rejected mainly for local trade-off reasons, Codex sends a compact typed summary to Jev containing:
- candidate id / family;
- prior rejection reason;
- geometric return and arithmetic mean where available;
- strongest-year exclusion;
- 2019/2024/2025 effects;
- 2022 return/MDD;
- worst MDD;
- utilization/turnover/cost sensitivity;
- matched-control result;
- compatibility with Baseline V2 and locked G;
- evidence hash/fingerprint only, not large raw repo payloads.

Typed Jev choices:
- SALVAGE_HIGH_PRIORITY
- SALVAGE_SECONDARY
- KEEP_REJECTED_LOCAL_TRADEOFF
- NEED_MORE_EVIDENCE
- REDUNDANT_WITH_ACTIVE_CANDIDATE

Codex then uses Jev ranking to decide the ORDER of bounded projections/interactions to run.

After deterministic projection results exist, Codex calls Jev again for final survivor ranking with choices including:
- KEEP_BASELINE_V2
- ADOPT_SALVAGED_CANDIDATE_<id>
- ADOPT_COMPOSITE_<id>
- NEED_MORE_EVIDENCE

Objective:
MAXIMIZE_LONG_HORIZON_GEOMETRIC_RETURN
with local trade-offs allowed and structural hard guards preserved.

Jev is advisory. It ranks lawful research paths; deterministic invalidity, exact replay evidence, governance and user authority always override it.

### Salvage outputs

Produce at minimum:
- legacy_candidate_salvage_registry.csv
- salvage_candidate_long_horizon_comparison.csv
- salvage_composite_ablation.csv
- objective_function_reclassification_summary.json

The terminal report must state how many previously rejected candidates were:
- kept invalid,
- reclassified as local-tradeoff,
- salvaged into active comparison,
- adopted into Baseline V2,
- still unresolved.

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