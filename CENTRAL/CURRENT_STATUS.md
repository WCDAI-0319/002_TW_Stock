# Current Status

mainline_status: `JOB4_INTEGRATED_FINAL_CANDIDATE__AWAITING_USER_FREEZE__2026_SEALED`
governance_status: `JOB4_IM_ADDREDUCE_LIFECYCLE_TERMINAL__NO_AUTOMATIC_FREEZE`
job_status: `JOB4_RESEARCH_CANDIDATE_ONLY__JOB5_NOT_STARTED`

## Operative truth

- Completed task: `JOB4-IM-ADDREDUCE-LIFECYCLE-OPTIMIZATION-20260926` with terminal `JOB4_INTEGRATED_FINAL_CANDIDATE__AWAITING_USER_FREEZE`.
- The durable research candidate is `RET20_M_X_ALLOCATION034_M_X_REVENUE_I__DYNAMIC_PRIOR_CLOSE_TREND20__EXACT_TARGET`: ret20 and Allocation-034 remain M allocation semantics, revenue confirmation remains I semantics, G remains the frozen outer exposure cap, and lifecycle extension uses only prior-close observable ret10/ret20 state for at most 20 sessions.
- Exact historical I-v0.2 and D79 were not recovered with sufficient source/PIT authority and were not reconstructed from memory or admitted to live scoring.
- Corrected-engine I×M increased mean YEARLY_RESET return by 4.0985 percentage points over neutral I=1/M=1. Dynamic lifecycle added 1.2112 points on the fixed I×M winner.
- Every bounded no-trade/action-budget Add/Reduce challenger reduced broad return versus exact target convergence. The best constrained challenger, largest-target-error priority with 250 actions per side plus mandatory G-cap enforcement, had a -0.8460 point marginal effect; the final candidate therefore retains exact-target execution.
- Final 2017-2025 mean return is 19.4770%, strongest-year-excluded mean is 16.3491%, profit sum is NTD 1,752,933, worst MDD is -23.8636%, and all executable G/shared-cash/no-leverage cap invariants pass.
- Formal 0050 diagnostics remain negative in the three target years: 2019 17.6306% vs 36.1301%, 2024 15.3109% vs 49.2776%, and 2025 5.7232% vs 38.0523%. These trade-offs are preserved and are not hidden by the final-candidate decision.
- At 10/20 bps research cost stress, mean return is 16.2723% / 13.1652%. The band-5 turnover control does not beat exact-target execution at 20 bps.
- This is a research candidate only. No model Freeze/adoption occurred. Job2 remains the canonical frozen incumbent until an explicit user decision.
- Job5/Job6 are not authorized. No 2026 strategy outcome was read; 2026 remains sealed.

## Evidence

- `RESULTS/JOB4_IM_ADDREDUCE_LIFECYCLE_OPTIMIZATION_20260926.md`
- `DATA/derived/job4_im_addreduce_lifecycle_20260926/`
- `CODE/research/run_job4_im_addreduce_lifecycle.py`
- `CODE/research/run_job4_target_weight_portfolio.py`
- `CODE/research/build_job4_im_addreduce_lifecycle_package.py`
- `tests/test_job4_im_addreduce_lifecycle.py`
- `tests/test_build_job4_im_addreduce_lifecycle_package.py`

## Next Gate

`JOB4IMARLIFE`: user decision whether to Freeze/adopt `RET20_M_X_ALLOCATION034_M_X_REVENUE_I__DYNAMIC_PRIOR_CLOSE_TREND20__EXACT_TARGET`.

Until that explicit decision, Job2 remains Frozen; do not start Job5/Job6, do not read 2026 outcomes, and do not automatically Freeze this Job4 research candidate.
