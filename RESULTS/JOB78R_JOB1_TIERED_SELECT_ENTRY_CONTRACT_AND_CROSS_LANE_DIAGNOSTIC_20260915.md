# JOB78R Job1 Tiered Select/Entry Contract and Cross-Lane Diagnostic

Task: `JOB78R-JOB1-TIERED-SELECT-ENTRY-CONTRACT-AND-CROSS-LANE-DIAGNOSTIC-20260915`

Status: `COMPLETE`
Recommendation: `JOB78R_TIERED_SELECT_ENTRY_CONTRACT_RECOMMENDED`

## Decision

Job1 Select/Entry is organized as **broad radar -> core/selective tier -> high-precision tier where evidence exists -> later stacking/narrowing**.  Invalid, untradable, CA-censored, and data-broken paths remain hard-filtered; alpha candidates are not prematurely removed merely to maximize precision.  All tiers remain `RESEARCH_ONLY` and the two lane identities remain separate.

## Frozen two-lane contract

| Lane | Tier | Selector | Role | CA-admissible | Positives | Precision | Date-code recall | Episode recall |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Monster50 | Radar | `B_PARENT_REFERENCE` | RADAR | 484,023 | 14,354 | 2.9656% | 26.0348% | 36.2955% (gap 1) |
| Monster50 | Core | `B_SOFT_W0.5_S3.50` | CORE | 142,371 | 6,352 | 4.4616% | 11.5210% | 20.8700% (gap 1) |
| Monster50 | High-Precision | `NOT_ASSIGNED` | NOT_ASSIGNED | NA | NA | NA | NA | NA |
| Rapid20 | Radar | `D93_8_PARENT_UNCAPPED` | RADAR | 1,634 | 283 | 17.3195% | 0.4347% | 0.9593% (gap 0) |
| Rapid20 | Core | `REFINE_S_R0.450_V2.500_D36_ON` | CORE | 808 | 163 | 20.1733% | 0.2504% | 0.6616% (gap 0) |
| Rapid20 | High-Precision | `W_V2.100_R0.750_D36_ON` | HIGH_PRECISION | 133 | 39 | 29.3233% | 0.0599% | 0.1985% (gap 0) |

The machine contract records the exact native label, permitted field family, upstream owner, concentration caveat, parent nesting, code/year support, and research-only state.  Monster50 uses its frozen M50-B technical/industry-rank reference family; Rapid20 uses only `ret60`, `ret10`, `ret20`, `vol20`, `vol5_20`, `rs20`, and existing prior-year transforms.  No cross-lane field is admitted.

Monster50 High-Precision is intentionally `NOT_ASSIGNED`: the capped M50-B result is a capacity/ranking diagnostic, not an uncapped semantic selector.  It was not promoted into a tier.

## Incremental value within each lane

| Lane | Transition | Retained candidates | Discarded candidates | Retained positives | Discarded positives | Precision change | Episode-recall change |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Monster50 | Radar -> Core | 144,841 | 346,328 | 6,352 | 8,002 | +1.4960 pp | -15.4256 pp |
| Rapid20 | Radar -> Core | 820 | 830 | 163 | 120 | +2.8538 pp | -0.2977 pp |
| Rapid20 | Core -> High-Precision | 133 | 687 | 39 | 124 | +9.1500 pp | -0.4631 pp |

Core and High-Precision streams are nested in their parent stream, so no narrower tier reports impossible incremental positives.  The broad radar preserves the discarded positive population for later stacking/narrowing rather than deleting it at discovery time.

Rapid20 High-Precision has a distinct role despite low coverage: it retains 39 native positives across 30 positive codes and six years, with 29.3233% precision versus Core's 20.1733%.  Its lower episode recall is the reason it remains a separate conviction tier, not a replacement for Core or Radar.

## Cross-lane resonance: diagnostic only

The tables use already-materialized candidates and the Rapid20 market-session calendar.  A link means the same code occurred on the exact date or within the stated symmetric session window.  Each native outcome rate is measured on the participating events in its own native label; no combined score, rule, capital weight, or allocation action is created.

| Pairing | Window | Links | Codes | M50 native precision: co-signal / standalone | Rapid native precision: co-signal / standalone |
| --- | ---: | ---: | ---: | --- | --- |
| M50 Core x Rapid Radar | exact | 998 | 308 | 13.32% / 4.46% | 16.58% / 17.32% |
| M50 Core x Rapid Core | exact | 528 | 215 | 14.26% / 4.46% | 18.57% / 20.17% |
| M50 Core x Rapid High-Precision | exact | 82 | 52 | 18.29% / 4.46% | 25.61% / 29.32% |
| M50 Radar x Rapid High-Precision | exact | 98 | 63 | 18.37% / 2.97% | 28.57% / 29.32% |
| M50 Core x Rapid High-Precision | +/-3 sessions | 524 | 59 | 24.42% / 4.46% | 27.78% / 29.32% |
| M50 Radar x Rapid High-Precision | +/-3 sessions | 635 | 67 | 25.81% / 2.97% | 30.48% / 29.32% |

The M50 native-label lift is consistent and substantial across the reported resonance cohorts.  Rapid20's own rate is generally near, but not uniformly above, its standalone tier rate.  That asymmetric, descriptive pattern is enough to preserve a future stacking hook for a separately authorized later stage; it is not evidence for merging selectors now.  Year and code concentration remain in `cross_lane_resonance_yearly.csv` and `cross_lane_resonance_concentration.csv`.

## Direct answers

1. Yes. Current evidence supports broad-first discovery, explicit selective tiers, and later tightening; each narrowing increases precision while preserving the broader source tier.
2. Monster50 retains Radar and Core, with High-Precision `NOT_ASSIGNED`. Rapid20 retains Radar, Core, and its named High-Precision tier.
3. Yes. Rapid20 High-Precision supplies a high-conviction research role with +9.15 percentage points of precision over Rapid Core, while its low coverage remains explicit.
4. No. No uncapped reproducible Monster50 High-Precision semantic selector exists in JOB74/JOB76 evidence; the Top-K diagnostic is not a tier.
5. Yes, only as a future diagnostic hook. Co-signals show M50 native-label lift, but mixed/near-standalone Rapid native rates and the distinct labels preclude a combined model conclusion.
6. Yes. Select/Entry research is sufficiently structured to move to separately authorized Job1 Profit/Hold/Exit research, while preserving every listed tier and all source/PIT blockers.

## Boundaries

This is a 2017-2025 `PIT_PROXY_RESEARCH_ONLY` contract and diagnostic.  It performs no Select/Entry retuning, mandatory daily cap, allocation/sizing/execution/NAV work, Profit/Hold/Exit optimization, source/PIT relaxation, 2026 read, or Monster50/Rapid20 formula merge.

`JOB78R_JOB1_TIERED_SELECT_ENTRY_CONTRACT_AND_CROSS_LANE_DIAGNOSTIC_COMPLETE`
