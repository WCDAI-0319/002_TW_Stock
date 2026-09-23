# Job3 corrective — full-stack formal 0050 validation

Status: `T7_T9_COMPLETE__NO_CANDIDATE_PROMOTED__PIT_PROXY_RESEARCH_ONLY`.

All candidates use the same 2017--2025 YEARLY_RESET stateful NAV convention:
NT$1,000,000 at each calendar-year start, `COMPOSITION_027`,
`LIGHT_SWITCH_015`, frozen Select/Entry/Exit, `OBSERVABLE_10D`, current
liquidity/execution, no leverage, and the source-backed 0050 Total Return
comparator. 2026 was not read.

## Formal result

| candidate | profit-sum (NT$) | delta vs frozen | years under 0050 | worst MDD | turnover (NT$) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Frozen control | 1,563,452 | 0 | 5 | -26.38% | 175,394,529 |
| I 1.25 / 0.75 | 1,643,483 | +80,031 | 5 | -26.75% | 176,233,050 |
| Allocation-034 | 1,637,401 | +73,949 | 5 | -26.80% | 176,262,239 |
| I 1.25 / 0.75 × Allocation-034 | 1,720,392 | +156,940 | 4 | -27.24% | 177,134,134 |
| I 1.40 / 0.60 × Allocation-034 | 1,774,841 | +211,389 | 4 | -27.67% | 177,703,307 |

The I neighbourhood is monotonic in raw profit-sum (`1.10/0.90` integrated:
NT$1,669,456; `1.25/0.75`: NT$1,720,392; `1.40/0.60`: NT$1,774,841), but it
also monotonically worsens MDD and turnover.  It is therefore a sensitivity
curve, not evidence for selecting the extreme point.

For the centre point, I marginal contribution is +NT$80,031, Allocation-034
marginal contribution is +NT$73,949, the combined gain is +NT$156,940, and
the interaction residual is only +NT$2,960.  The combined result is therefore
almost additive, not a new robust interaction mechanism.

The strongest raw point (`I 1.40/0.60 × Allocation-034`) still trails formal
0050 in 2017, 2019, 2024 and 2025; its 2019/2024/2025 gaps are -17.95pp,
-25.74pp and -28.81pp respectively.  It preserves 2022 downside protection
(`-2.46%` versus 0050 `-21.83%`), but that does not offset the benchmark floor,
incremental complexity, MDD deterioration, or turnover increase.

Machine-readable annual, aggregate, LOYO and interaction evidence is under
`DATA/derived/job3_corrective_20260923/`.  Code/lane/tier concentration is
available only as entry-flow diagnostic where its lot-event table is durable;
the prior frozen baseline event table is preserved in the recovery quarantine,
so no unsupported cross-candidate concentration conclusion is drawn.
