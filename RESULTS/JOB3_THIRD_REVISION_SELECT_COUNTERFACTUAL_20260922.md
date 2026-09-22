# Job3 Third Revision — Select Frontier Counterfactual

Status: `COUNTERFACTUAL_EVALUATED / NOT_MODEL_PROMOTION`.

This is a Select-only adjacent-frontier test under the current Job3 lock. It
does not modify the frozen Job2 lifecycle composition, G, Allocation, Sizing,
execution semantics, or 2026 seal.

## Reconstructed decision-time frontier

The archived M50 generator was re-executed rather than trusting an old output
join. `B_SOFT_W0.5_S3.50` exactly reconstructs the frozen M50 CORE terminal
set: 116,432 replayed rows, 116,432 frozen rows, zero missing and zero extra
keys. The adjacent relaxed decision-time selector
`B_RELAX_W0.5_S3.50` has 117,530 terminal rows: it preserves every frozen key
and adds 1,098 candidate identities before liquidity.

The relaxed replay replaces **only** `MONSTER50 / CORE` in the frozen carrier;
all other lanes remain unchanged. The deterministic downstream reconstruction
then reapplies the frozen `LIGHT_SWITCH_015`, `EQUAL_SCORE_BASELINE`,
`UNCAPPED_EQUAL_M_BASELINE`, and `OBSERVABLE_10D` rule. OBS10 retains 498,018
identities, 1,049 more than the frozen OBS10 carrier.

## Full stateful portfolio-NAV result

Accounting is true stateful daily mark-to-market, YEARLY_RESET at NT$1,000,000
per year, fractional/zero-cost research execution, and `PIT_PROXY_RESEARCH_ONLY`.

| Year | Baseline return | B_RELAX return | Delta pp |
| ---: | ---: | ---: | ---: |
| 2018 | 0.2316% | 0.3403% | +0.1087 |
| 2019 | 14.8013% | 14.7561% | -0.0452 |
| 2020 | 62.6615% | 62.4231% | -0.2384 |
| 2021 | 27.2643% | 27.2894% | +0.0251 |
| 2022 | -1.6668% | -1.6497% | +0.0171 |
| 2023 | 25.2516% | 25.2409% | -0.0107 |
| 2024 | 21.7823% | 21.7851% | +0.0028 |
| 2025 | 6.0193% | 6.0603% | +0.0410 |

Across 2017–2025, summed YEARLY_RESET year-end wealth is **NT$996.21 lower**
than the frozen baseline. The candidate neither repairs the 2019 participation
deficit nor produces a material, cross-year, mechanism-consistent improvement.

## Decision

Reject `B_RELAX_W0.5_S3.50` as a Select repair path. The result is useful
causal evidence: bounded relaxation of this M50 frontier is not the observed
source of the 2019/2024/2025 residual. It must not be promoted or combined
with downstream changes before an independently supported I-only or other
single-factor mechanism is established.

## Evidence

- `DATA/derived/job3_third_revision/t1_m50_generator_probe.json`
- `DATA/derived/job3_third_revision/t1_m50_relax_probe.json`
- `DATA/derived/job3_third_revision/t1_m50_relax_pre_liquidity_20260922.csv.manifest.json`
- `DATA/derived/job3_third_revision/t1_m50_relax_liquidity_20260922/liquidity_candidate_summary.json`
- `DATA/derived/job3_third_revision/t1_nav_m50_relax_obs10_20260922/yearly_reset_portfolio_profit_sum.csv`
- `DATA/derived/job3_third_revision/t1_nav_m50_relax_obs10_20260922/portfolio_nav_result.json`
