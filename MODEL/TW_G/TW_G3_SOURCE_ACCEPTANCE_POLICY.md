# TW-G3 source acceptance policy

Owner: `MODEL/TW_G/`
Effective task: `JOB42-TWG3-EVIDENCE-TIER-DUAL-TRACK-RECOVERY-20260913`
Scope: source/PIT certification. The policy normally does not change a sensor's
original semantics, formula, weight, pool budget, threshold, or engine
behavior. The sole current exception is the user-authorized Job2 P5/P7
pool-composition redesign recorded in `CENTRAL/ACTIVE_JOB_CONTRACT.json`:
P5/P7 sensor composition, formulas, source implementation, and intra-pool
weights may be rebuilt while their fixed pool objectives and budgets (12/8)
and all global G behavior remain unchanged.

## Canonical policy

`OFFICIAL_PREFERRED + VERIFIED_NON_OFFICIAL_FALLBACK`

| Tier | Eligible source | Canonical promotion gate |
| --- | --- | --- |
| A | Official primary publisher or exchange | Exact semantic identity, free reproducible access, 2017–2025 coverage or explicit valid interval, release/available-at mapping, revision treatment, provenance/hash, and deterministic replay. |
| B | High-quality institutional, vendor, or archive source | All Tier-A technical gates plus independently auditable upstream identity, historical timestamp/version behavior, revision policy, and acquisition lineage. Official overlap is helpful but is not mandatory when no official historical panel exists. |
| C | High-quality aggregator or third party | All applicable gates plus meaningful-overlap agreement from two genuinely independent evidence chains. Common-upstream mirrors are one chain, not two. |
| D | Anonymous dump, unverifiable mirror, forum/Kaggle/GitHub dataset, or provenance-deficient source | Research only; never canonical. |

Every candidate is exactly one of `CERTIFIED`, `PROVISIONAL_RESEARCH_ONLY`, or `REJECTED`. A candidate cannot be promoted merely because it is public, current, or semantically similar. Any ambiguity about source identity, upstream independence, historical universe, observation/publication/available-at timing, revisions, units, or original semantics fails closed to `NA`.

## Promotion controls

1. Preserve original source/semantic contracts. Sidecars and proxies never inherit an original slot or weight. For the narrow authorized P5/P7 redesign, retain the original contract as historical evidence and record an explicit old/new objective, formula, timing, unit, coverage, and lineage map; never overwrite it as though it were an exact recovery.
2. Record source URL/reference, upstream, tier, acquisition/as-of time, raw hash, schema/units, valid interval, release/vintage rule, and independence evidence.
3. Use a conservative post-publication eligible decision time unless a stricter documented rule is available.
4. Prove deterministic normalization and replay before changing the integrity manifest or date-level coverage.
5. No source, formula, or transform may be selected with 2026 outcomes, PnL, or downstream performance evidence.

The frozen detailed PIT requirements remain in `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md`.

`DATA/PROJECT_DATA_TRUST_POLICY.md` supplies the project-wide forward-PIT vocabulary and capture evidence gate. This acceptance policy remains controlling for TW-G source promotion when it is stricter.
