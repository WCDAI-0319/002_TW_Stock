# Job3 second revision — 2025 root-cause decomposition

Status: `S3_COMPLETE__NO_TUNING_DIAGNOSTIC`.

The frozen baseline ends 2025 at NT$1,060,193.44 (`+6.0193%`) versus formal
0050 Total Return NT$1,380,523.42 (`+38.0523%`): `-32.0330pp` /
`-NT$320,329.99`. Strategy MDD is `-16.7809%`, versus 0050 `-27.4898%`.

| Component | Evidence | Classification |
|---|---|---|
| Select / upstream yield | 62,426 OBS10 identities have `+0.486%` mean independent return; M50 Radar has `+0.215%` mean return and negative unweighted Run One contribution. | Weak upstream yield supported; ownership across Select/Entry/Profit/Exit unidentified. |
| Entry / Profit / Exit | Source-backed signal-close to entry-open return is `+0.326%` mean / `+0.176%` median. MFE `+17.091%`, peak giveback `16.605pp`. | Ex-post diagnostic, not a live rule or repair proof. |
| Liquidity policy | No-filter `+8.5388%`, OBS5 `+6.4692%`, OBS10 `+6.0193%`, OBS20 `+5.3318%`. | No-filter gains 2.5194pp but still trails 0050 by 29.5135pp; unstable across controls. |
| G / Allocation / Sizing | Utilization 78.07% versus mean published cap 81.52%, only 3.46pp underfill inside cap. | Rejects chronic simple idle cash as principal cause. |
| Execution | Six gap-adjusted exits and 43 locked / 42 forced lots; no-filter has 74 / 73. Model execution is zero-cost. | Execution-risk, not a cost attribution. |
| Crash / Recovery | The frozen overlays retain direct-zero effects. | Not implicated. |

Run One's independent trade profit sums and Run Two's stateful daily portfolio
are not comparable wealth series. The 18,119 all-year identity difference after
OBS10 eligibility is not a residual attribution. Delayed G cap raises may help
isolated 2025 variants but fail 2019, 2020, 2024, and full-period wealth.

Conclusion: no module is reopened from 2025 alone.

Evidence: `DATA/derived/job3_second_revision/root_cause_20260922/` and
`DATA/derived/job3_attribution/integrated_baseline_20260921_v1/`.
