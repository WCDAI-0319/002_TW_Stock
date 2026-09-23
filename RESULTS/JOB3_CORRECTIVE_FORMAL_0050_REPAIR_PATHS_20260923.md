# Job3 corrective — formal 0050 repair paths

Status: `C0_C2_COMPLETE__C3_C6_RUNNING__PIT_PROXY_RESEARCH_ONLY`.

## Corrected premise and comparator gate

The previous third-revision terminal assertion that formal 0050 Total Return was
unavailable is superseded, not rewritten.  The canonical comparator is
`DATA/derived/job3_revision/0050_total_return_20260921/0050_total_return_yearly_reset_2017_2025.csv`.
Its SHA-256 is
`6fc14ce71c8701a7e9de63e7e16f842a89aea7d916dbb4f9fc1f10afe4c19332`,
which matches `0050_total_return_manifest.json`.  It is source-backed from
official TWSE close, distribution, ex-right and split evidence, uses the same
NT$1,000,000 YEARLY_RESET convention, and remains
`PIT_PROXY_RESEARCH_ONLY` for strategy performance.

The nine formal yearly benchmark returns are 2017 `17.9695%`, 2018 `-5.4689%`,
2019 `36.1301%`, 2020 `30.1447%`, 2021 `19.9111%`, 2022 `-21.8251%`,
2023 `26.7651%`, 2024 `49.2776%`, and 2025 `38.0523%`.  No 2026 data was read.

## Required repair paths

| path | root cause / observable logic | changed module | PIT and falsification boundary |
| --- | --- | --- | --- |
| A | Decision-time MOPS revenue-quality cohort weighting: confirmed / available-unconfirmed / missing are `1.25 / 0.75 / 1.00`; `1.10 / 0.90` and `1.40 / 0.60` are bounded neighbours. | Allocation/M score only | Reject if formal full-stack results are unstable across the declared neighbourhood, harm downside disproportionately, or fail complexity-adjusted benefit. |
| B | Existing deterministic `Allocation-034` tier-priority allocation, holding Select, Entry/Exit, G, liquidity, sizing and execution fixed. `Allocation-033` is its adjacency control. | Allocation only | Reject if the formal full-stack gain does not survive adjacency, focal-year exclusion, concentration, or downside/execution checks. |
| C | Cross A's declared I neighbourhood with Allocation-034, applied identically across all years. | I score plus Allocation only | Reject exact-point interaction gains that do not survive both I-neighbourhood and Allocation-033/034 adjacency checks. |

`D62-F3` remains causal evidence only and is excluded from promotion because its
immediate F2 neighbour is negative with material turnover/MDD cost.
