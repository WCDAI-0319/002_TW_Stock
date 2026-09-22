# Job3 second revision — cross-year root-cause matrix

Status: `S4_COMPLETE__DIAGNOSIS_CLOSES_WITHOUT_A_REPAIR_TARGET`.

All results use formal 0050 Total Return and true stateful YEARLY_RESET
portfolio NAV. Rows are deliberately non-additive: the same identities are
affected by selection, liquidity, cash overlap, G cap, allocation, sizing and
execution.

| Year | Excess vs 0050 | Strongest supported observation | Disconfirmed / bounded explanation |
|---|---:|---|---|
| 2019 | -21.3288pp | Broad participation/capacity residual; positive retained M50 selection quality. | Liquidity only moves at most NT$6.5k; delayed G raise loses. |
| 2020 | +32.5168pp | Positive control under high utilization and cap reductions. | Generic exit giveback or reduced-cap turnover cannot explain loss years. |
| 2021 | +7.3532pp | Positive control despite large MFE giveback and reduced-cap sessions. | Exit capture is not a losing-year-specific cause. |
| 2022 | +20.1584pp | Downside protection at 30.93% utilization and 69.07% idle cash. | More exposure / liquidity relaxation is not generically beneficial. |
| 2023 | -1.5135pp | Near-control bull participation deficit. | Does not support a large stable liquidity repair. |
| 2024 | -27.4953pp | Weak upstream independent yield and endogenous reduced-cap timing. | Liquidity, Allocation/M, Sizing and execution deltas are immaterial. |
| 2025 | -32.0330pp | Weak upstream yield; OBS10-to-no-filter policy sensitivity is +2.5194pp. | The policy gain is insufficient, unstable and cannot be called alpha causality. |

## Interaction result

The only cross-year mechanism supported beyond descriptive association is a
capacity-mediated upstream-alpha × participation interaction: capital is
allocated after the frozen opportunity set is filtered and capped. It is not
identified as Select, Entry, Profit, Exit, Allocation, Sizing, or Execution
ownership. A systematic G-conditioned alpha response would be Job4-only.

The existing policy experiments falsify two tempting but invalid repairs:

1. Delaying G cap increases lowers full-period mean wealth and harms the 2019,
   2020 and 2024 controls.
2. Relaxing OBS10 helps 2025 modestly, harms 2019, is negligible in 2024, and
   remains far below the benchmark.

No non-G module meets the contract's threshold of a confirmed or strongly
supported year-agnostic causal mechanism. The inability to allocate the
residual is evidence, not permission to tune every module.

## Ranked mechanism disposition

| Rank | Mechanism | Maximum directly measured opportunity | Confidence | Disposition |
|---:|---|---:|---|---|
| 1 | Formal benchmark-relative deficit | 2019/2024/2025: 21.3288pp / 27.4953pp / 32.0330pp | CONFIRMED | Outcome, not a module target. |
| 2 | Upstream alpha × participation residual | Material in all three losing years but non-additively entangled with caps/cash. | SUPPORTED_HYPOTHESIS | Likely next Job4 research question; no Job3 module attribution. |
| 3 | Liquidity eligibility | 2025 no-filter sensitivity +2.5194pp; 2019 and 2024 are negligible or adverse. | CONFIRMED_POLICY_COMPARISON | Rejected as unstable and insufficient. |
| 4 | Delayed G cap raise | Full-period mean wealth is lower for 1D/2D/3D. | CONFIRMED_FALSIFICATION | Rejected. |
| 5 | Execution locks / gaps | Zero-cost model; counts and exposure are retained but no cost ledger exists. | MECHANICAL_ONLY | Not a repair target. |

Machine-readable evidence: `DATA/derived/job3_second_revision/root_cause_20260922/`.
`interaction_identifiability_matrix.csv` records the required pairwise and
triadic interaction boundary for Alpha×G, Alpha×liquidity, Entry×Exit,
G×Allocation/Sizing, liquidity×utilization, Exit×regime and Alpha×G×liquidity.
