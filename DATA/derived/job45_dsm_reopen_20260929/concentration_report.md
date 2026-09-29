# W1 DSM concentration and strongest-year diagnostics (2017–2025)

Scope: exact prior terminal `DATA/derived/job45_dynamic_state_machine_20260929/replays/DSM_K1`, `DSM_K3`, `DSM_K5`; fixed reference yearly returns from `incumbent_year_comparison.csv` and terminal report `RESULTS/JOB4_5-RUN1-DYNAMIC-STATE-MACHINE-50CAGR-REOPEN-20260929.md`. No 2026 outcomes, replay reruns, or engine/control changes. Reproduce with `python DATA/derived/job45_dsm_reopen_20260929/concentration_diagnostics.py`.

## Same-chain wealth after excluding each candidate's strongest year

The strongest year is 2021 for all three. The exclusion divides the 2017–2025 compounded wealth by that year's observed factor; it does **not** splice a new path or re-optimize rules. The 8-year geometric rate includes flat 2017; the active-7-year rate excludes flat 2017 too.

| Candidate | Full 9-year wealth | Full geometric | 2021 return | Ex-2021 wealth | Ex-2021 8-year geometric | Active 7-year geometric |
|---|---:|---:|---:|---:|---:|---:|
| K1 | 70.839x | 60.54% | +543.62% | 11.006x | 34.96% | 40.87% |
| K3 | 21.939x | 40.94% | +216.22% | 6.938x | 27.39% | 31.88% |
| K5 | 7.628x | 25.33% | +97.81% | 3.856x | 18.38% | 21.26% |

K1 still ranks above K3/K5 after this exact deletion, but its 50%-geometric aspiration is not strongest-year robust. Its 2020 return is -30.43%, versus fixed V4 +59.22% and prior A10 +42.32%; the prior A10 is **not** comparable under this terminal's strict total-action gate. K1 2019 is +7.63% versus V4 +14.78% and A10 +14.15%. K1 2024/2025 is +208.87%/+239.55%, versus fixed V4 +19.92%/+13.16%. Fixed V4's 6.145x and A10's 5.372x terminal wealth are reference evidence, not strict-A10 lawful finalists here.

## Concentration and code attribution

Captured code price P&L is gross, with transaction costs reconciled only at portfolio level. These are not realized trade P&Ls or an ex-ante return forecast. Annual starting capital is 1m NTD in each replay, so gross P&L NTD / 1m can be read in annual-start units. For each target year, all K1 P&L codes are also present in K3 and K5; the K1 advantage is therefore **not** evidence of a newly discovered symbol absent from broader-K runs.

| Year | K1 top code | K1 code gross P&L | Share of K1 positive gross P&L | K1 effective holdings | K3/K5 same-code gross P&L | K1–K3 top-code uplift / total gross uplift |
|---|---|---:|---:|---:|---:|---:|
| 2021 | 2609 | +3.579m | 64.94% | 1.00 | +1.050m / +0.509m | +2.529m / +3.277m = 77.17% |
| 2024 | 8937 | +1.765m | 77.23% | 1.00 | +0.573m / +0.272m | +1.192m / +0.664m = 179.37% |
| 2025 | 2344 | +1.749m | 61.90% | 1.00 | +0.376m / +0.260m | +1.373m / +1.580m = 86.89% |

K1 top-two code share of positive gross P&L is 90.12%, 94.04%, 94.33% in 2021/2024/2025. K3's is 45.63%, 45.24%, 52.76%; K5's is 37.94%, 37.49%, 41.98%. K1 averages one effective holding in each of these years, versus K3 ~2.8–2.9 and K5 ~4.7–4.9. This is consistent with **concentration/capital routing to shared winners** dominating the observed K1 uplift, with selection of the narrow retained subset still interacting. It does not causally identify a pure concentration parameter independent of selection, timing, G, or execution effects. In 2024 the top-code uplift exceeds all-code gross uplift; the other-code difference offsets 0.527m. Exact decomposition and code overlap are in `concentration_cross_k_decomposition.csv`.

K1's 2021/2024/2025 leading codes are different across years. Only code 8096 recurs in K1 attribution across 2024 and 2025, contributing +0.066m then -0.181m. Thus there is no single persistent code driving all three strongest cohorts. No point-in-time industry taxonomy is present in these exact replay pointers; **no sector/industry cluster has been asserted**. Same-code is the transparent grouping used here.

## Event linkage and curve limitations

For the three K1 leaders, target increase/decrease event counts are 53/51 (2609, 2021-01-05 to 2021-09-07), 24/30 (8937, 2024-09-10 to 2024-12-31), and 13/21 (2344, 2025-10-16 to 2025-12-31). These are target-change events, including rebalances, **not** independent round trips; event notional must not be added to code price P&L. Event details are in `concentration_event_diagnostics.csv`.

The supplied K sweep has K1, K3, K5 but **not K2/K4**. Its monotone wealth decline across these three points is not a validated smooth capacity-response curve or proof that untested K2/K4 are inferior. `concentration_daily_curve.csv` and `concentration_annual_curve.csv` retain exact K1/K3/K5 chain paths; all 24 available 2018–2025 daily curve endpoints match annual chain endpoints. Gross code P&L minus cost reconciles to portfolio P&L to <1e-6 NTD for every supplied candidate/year. There is no sector-level or trade-realized-P&L claim.

This is W1 diagnostic evidence only, **not** W1.5 synthesis or candidate adoption. The prior terminal's PIT-proxy, strict-action, capacity/cost, MDD, and Freeze limitations remain in force.
