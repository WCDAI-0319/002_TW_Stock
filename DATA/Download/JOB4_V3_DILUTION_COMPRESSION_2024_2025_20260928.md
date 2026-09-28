# Job4 V3 Dilution Compression — 2024/2025

SUPERSEDED: user recalled and repo confirmed that FRONT/MIDDLE/BACK dilution controls were already comprehensively researched. Do not execute this ingress.

status: SUPERSEDED_BEFORE_EXECUTION
task_id: JOB4-V3-DILUTION-COMPRESSION-2024-2025-20260928
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
mainline_job: JOB4
reopen_job: JOB4
authority_mode: GOVERNANCE_REOPEN
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

## User correction and durable baton

The user explicitly rejects any assumption that a single stock may only hold 1% of NAV. No such user rule exists.

The current 1% YELLOW/ORANGE per-code ceiling is therefore only an inherited candidate-specific research setting. It is not a user hard guard and may be removed or relaxed in matched research.

Do NOT reopen the already-settled root cause:
- signaled leaders were substantially/fully captured in the corrected carrier;
- 2019/2024/2025 signaled leader funded coverage was 532/532, 486/486, 430/430;
- wholesale leader absence is not the primary mechanism;
- weak-name dilution / capital routing / concentration remain material;
- FMB reduced effective holdings from about 503 to 331 and loser-coded capital-days by 3.79%;
- later Select070/V3 work reduced effective holdings further and raised leader capital share;
- the completed strong-market task found V3_SELECT075_REPLACEMENT improves geometry and both 2024/2025 while effective holdings fall 156.75 -> 136.84 and leader capital-day share rises 36.83% -> 39.03%.

This task starts from those conclusions. It must not spend a block rediscovering them.

## Diagnostic focus

Target years: 2024 and 2025.
2019: non-target holdout only; defer its dedicated repair.

Calendar year/date identity is forbidden in live rules.

## Primary objective

Directly attack weak-name dilution:

1. remove more low-quality names using only existing decision-time signals;
2. renormalize released capital toward stronger already-captured names;
3. do not impose an arbitrary per-code 1% ceiling;
4. preserve total G cap, no leverage, RED safety, PIT/chronology, and no 2026 fitting;
5. maximize long-horizon geometric return while materially improving BOTH 2024 and 2025.

## Canonical starting point

Canonical baseline remains JOB4_RESEARCH_BASELINE_V3 until separately adopted otherwise.

Also preserve as exact provisional evidence:
V3_SELECT075_REPLACEMENT
- geometric 2018-2025: 28.3304%;
- delta vs V3: +0.4509 pp;
- 2024 delta: +1.4198 pp;
- 2025 delta: +1.1186 pp;
- effective holdings: 136.84;
- leader capital-day share: 39.03%;
- 2019 holdout delta: -0.5043 pp.

Use it as the first dilution-compression seed, not as proof that .75 is final.

## Block 1 — exact cap and dilution semantics

Materialize the exact V3 and V3_SELECT075_REPLACEMENT weighting path.

Separate:
- G total exposure cap;
- selector/pruning rule;
- score normalization;
- per-code ceiling;
- locked/untradable exposure treatment;
- target redistribution after pruning.

Explicitly state where the inherited 1% Y/O per-code ceiling binds and how much capital it prevents from reaching surviving stronger names.

No benchmark constituent rediscovery. No leader-capture rediscovery.

## Block 2 — bounded dilution-compression factorial

Reuse existing exact definitions only; no broad grid.

Selector axis:
- S070 (V3 incumbent);
- S075 (existing provisional survivor);
- S080 (existing tested selector definition).

Per-code ceiling axis:
- CURRENT_YO_1PCT;
- EXISTING_1P25 semantics where applicable;
- NO_ARBITRARY_PER_CODE_CEILING, bounded only by G total cap, no leverage, tradability/locked exposure, and existing allocation semantics.

Run the smallest exact factorial needed to isolate:
- pruning main effect;
- ceiling-release main effect;
- interaction.

Do not invent 1.5%, 2%, 3%, etc. in this task. The purpose is to determine whether the arbitrary incumbent ceiling is the blocker, not optimize a new cap ladder.

If a candidate would create a single-name concentration extreme, report the realized p95/max position weight and risk effect rather than fail it merely for exceeding 1%.

## Block 3 — weak-tail capital routing attribution

For every exact cell report decision-time and audit-only diagnostics:

Decision-time/live-safe:
- number of eligible names;
- number retained after selector;
- score / ret20 / revenue-confirmed distribution;
- target weight distribution;
- p50/p90/p95/max target weight;
- utilization and idle cash.

Audit-only, never live features:
- bottom-half realized PnL drag;
- loser-coded capital-days;
- top-decile leader capital-day share;
- leader funded-notional share;
- effective holdings;
- capital transferred from dropped weak names into retained names.

The key question:
Does removing weak names and allowing released capital to concentrate into already-captured winners materially close 2024/2025 under-capture?

## Block 4 — active Jev

After deterministic factorial metrics are complete, proactively call live Jev.

Typed choices:
- KEEP_V3
- ADOPT_S075_CURRENT_CAP
- ADOPT_S075_NOCAP
- ADOPT_S080_CURRENT_CAP
- ADOPT_S080_NOCAP
- NEED_MORE_EVIDENCE

Send:
- geometric return;
- 2024/2025 matched deltas;
- 2019 holdout delta;
- 2022 return/MDD;
- worst MDD;
- strongest-year exclusion;
- effective holdings;
- leader capital-day share;
- bottom-half/loser dilution diagnostics;
- realized p95/max code weights;
- whether any improvement comes from a single exceptional year.

Objective:
MAXIMIZE_LONG_HORIZON_GEOMETRIC_RETURN_WHILE_REDUCING_2024_2025_WEAK_NAME_DILUTION.

Jev is advisory only.

## Block 5 — decision rule

A dilution-compression survivor must:
- improve BOTH 2024 and 2025 versus V3;
- improve or approximately preserve long-horizon geometric return;
- show a coherent reduction in weak-name dilution / increase in strong-name capital share;
- not depend on one exceptional year;
- not create a new catastrophic downside regime;
- pass G total-cap/no-leverage/RED/PIT/chronology guards.

2019 improvement is NOT required.

No candidate is rejected merely because one code exceeds 1% weight.

## Block 6 — knowledge non-regression

Update CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json:
- explicitly record that no user-imposed 1% single-stock rule exists;
- preserve current 1% Y/O ceiling only as historical candidate semantics;
- preserve the established leader-capture / weak-name-dilution conclusion;
- record exact dilution-compression results without relabeling known conclusions unknown.

## Terminal outputs

Produce:
- RESULTS/JOB4_V3_DILUTION_COMPRESSION_2024_2025_20260928.md
- dilution_cap_binding_attribution.csv
- dilution_compression_factorial.csv
- dilution_compression_annual.csv
- weak_tail_capital_transfer.csv
- jev_dilution_compression_ranking.json
- exact lineage/source manifest
- updated knowledge registry

Stop at Job4 user gate.
No 2019-specific follow-on in this task.
No Job4.5 READY.
No Freeze.
No Job5/6.
No 2026 outcomes.