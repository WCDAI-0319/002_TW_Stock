# JOB54 G Information Expansion Design

## Goal

Determine whether genuinely new, auditable, point-in-time information can add incremental market-safety / crash-risk signal beyond the existing TW-G3 / JOB52 research baseline before any new broad model search is authorized.

## Core decision

JOB54 is **information-first, not model-first**. It does not reopen G4 architecture search. It finds, certifies, materializes, and tests new information families with one frozen diagnostic protocol. Only a successful information-family gate may justify a later G5 model tournament.

## Boundaries

- 2026 remains sealed. Reject any row or outcome dated 2026-01-01 or later.
- No production TW-G3 / RED / G4 promotion or behavior change.
- No Monster50 / Rapid20 outcomes, strategy PnL, allocation, sizing, NAV, Profit_Sum, release, or Job2 work.
- Free/public/auditable sources only under `OFFICIAL_PREFERRED + VERIFIED_NON_OFFICIAL_FALLBACK`.
- No purchase, quote acceptance, anti-bot bypass, unverifiable narrative labels, or future-revised data treated as contemporaneous history.
- Missing publication/vintage/release-lag evidence fails closed.

## Candidate information families

Research four economic families, with semantics kept distinct from existing G sensors:

1. **Credit / Liquidity** — funding stress, credit conditions, curve/rate stress, financial-conditions measures.
2. **Positioning / Market Internals** — foreign flows, margin/short positioning, breadth/participation deterioration, volatility structure when historical PIT evidence is auditable.
3. **Global Transmission** — US/global financial conditions, global/semiconductor equity stress, USD/TWD/DXY-type transmission, volatility/rate-volatility risk indicators where source rights and historical timing are clear.
4. **Macro Leading** — exports, PMI/industrial cycle, inflation/policy regime, leading indicators or surprise-like measures only when historical release/vintage timing is reproducible.

A series already represented by an existing G sensor is not `NEW_INFORMATION` merely because its vendor, ticker, transform, or label differs. Semantic duplication must be identified before outcome testing.

## Token-efficient search funnel

### Stage 0 — Contract freeze

Freeze before inspecting new-family predictive outcomes:

- baseline inputs and labels;
- 1-20 and 21-40 pre-peak event evaluation;
- 20/60/120-session downside targets;
- chronological outer folds and all release-lag rules;
- one fixed diagnostic probe protocol shared by every family;
- quantitative incremental-information gate;
- acquisition/search budget.

The gate must be frozen from prior baseline evidence and methodological requirements, not tuned after seeing new-family results.

### Stage 1 — Information inventory and semantic de-duplication

Build a compact source/semantic matrix. Search broadly enough to cover all four families, then freeze **at most 16 acquisition candidates total, at most 4 per family** before downloading/materializing them.

Each row must be classified as one of:

- `NEW_INFORMATION_CANDIDATE`
- `REDUNDANT_WITH_EXISTING_G`
- `PIT_OR_SOURCE_BLOCKED`
- `RESEARCH_ONLY`

The matrix records economic meaning, proposed signal direction, source, release/vintage availability, frequency, expected lag, coverage, and the existing G concept it may overlap.

### Stage 2 — Source/PIT closure and materialization

For the frozen acquisition candidates:

- retrieve only auditable free/public historical data;
- preserve raw evidence and source hashes;
- reconstruct decision-time availability with publication/release lag;
- verify revisions/vintages where applicable;
- fail closed where historical PIT semantics cannot be established;
- materialize no more than **12 PIT-eligible new series** for outcome testing.

Do not expand the candidate set because another candidate fails.

### Stage 3 — Incremental information test

Use exactly the Stage-0 frozen diagnostic protocol for every surviving series/family. Compare:

- frozen baseline;
- baseline + one new series;
- baseline + one economic family aggregate/representation.

No per-family architecture search or bespoke hyperparameter tuning is allowed. All transforms, standardization, sign estimation, fitting, and calibration occur inside training folds only.

Evaluate incremental value using dense and event metrics, including:

- 20/60/120-session downside ranking/calibration;
- deterioration / transition discrimination;
- 1-20 pre-peak warning contribution;
- 21-40 extended warning contribution;
- calm false-warning burden;
- fold stability and leave-one-major-event sensitivity;
- redundancy / incremental contribution relative to existing G inputs.

A family must pass the pre-frozen incremental-information gate and PIT/source gate to survive. One spectacular crash episode alone is insufficient.

### Stage 4 — Terminal synthesis

Produce a compact family-level verdict:

- which information families are source/PIT certified;
- which are genuinely non-redundant;
- which show repeatable incremental predictive value;
- which should be rejected or held for source closure;
- whether a later G5 model tournament is justified.

No G5 model tournament runs inside JOB54.

## Agent orchestration

Apply the authoritative Reuse-First Agent Policy in `CENTRAL/WORKSPACE_POLICY.md`.

- Resume useful same-lineage/domain agents when runtime support exists.
- Continuations are delta-only: goal, method, new constraints, exact artifact pointers.
- Do not create a new agent merely for a new stage, fold, candidate, or small substep in the same domain.
- If multiple genuinely independent new domains need workers, dispatch them in one parallel wave.
- If resume is unavailable/inappropriate, replace using the smallest task-local compact baton rather than replaying full history.
- Coordinator owns Stage-0 definitions, candidate budget, PIT/leakage rules, cross-family de-duplication, integration, and the terminal recommendation.

Suggested stable domains are source/PIT eligibility, signal/probe testing, and independent robustness review; use fewer workers when the runtime or dependency structure makes that more efficient.

## Stage artifacts

Keep durable results compact. Each stage must leave enough deterministic state to resume/review without replaying the full reasoning history. Prefer machine-readable matrices/configs plus a short human summary rather than long narrative duplication.

Stages are not approval gates. After each stage artifact is written, continue automatically under the same RUNNING task unless a genuine blocker exists.

## Terminal recommendation

Emit exactly one:

- `G5_INFORMATION_EXPANSION_READY`
- `G5_INFORMATION_EXPANSION_NEEDS_SOURCE_CLOSURE`
- `G5_INFORMATION_EXPANSION_NO_INCREMENTAL_SIGNAL`

`G5_INFORMATION_EXPANSION_READY` authorizes only a later user decision about a G5 research tournament; it does not promote a model or start Job2 automatically.
