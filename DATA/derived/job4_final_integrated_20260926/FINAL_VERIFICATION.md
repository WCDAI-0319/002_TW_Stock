# Job4 Final Integrated Model Search — Final Verification

- Task: `JOB4-FINAL-INTEGRATED-MODEL-SEARCH-20260926` under the existing
  `ROADMAP_JOB` lock.
- Fixed finalist: `RET20_X_ALLOCATION_034_X_REVENUE_STRONG__EXIT_PLUS_10`.
- Scope: 2017--2025 `YEARLY_RESET`; maximum signal date is 2025-12-02 and no
  2026 outcome was read.
- Result: 7/8 invested years improve over the frozen incumbent; mean effect is
  +7.8777 pp. Removing the strongest contributing year (2018) leaves +5.9899
  pp mean effect across the other seven years.
- Target-year exclusion: removing 2019/2024/2025 together leaves +9.4877 pp
  mean effect and 4/5 positive retained years. No target-year rule exists.
- Neighbourhood: revenue weak/center/strong each improves 6/8 years; lifecycle
  +5/+10/+20 each improves 7/8. The selected centers are not isolated points.
- Execution: all annual open-cap invariants pass; cap-shortfall sessions are
  zero; maximum numerical cap residual is 1.63e-08. Shared portfolio cash,
  no leverage, next-observable execution, G cap, and yearly-reset filtering are
  enforced by the unchanged stateful NAV engine.
- Cross-year boundary: the fixed extension makes 4,412 otherwise eligible
  positions extend beyond their entry year. The unchanged yearly-reset engine
  includes them in their original eligibility year, marks remaining exposure at
  that year's final session, then starts the next year from fresh capital; no
  position or PnL is carried between years. The inherited result-JSON field name
  `excluded_cross_year_frozen_identities` counts these changed exits and is not
  used as an exclusion predicate.
- Risk: worst annual MDD deterioration versus frozen is 1.9861 pp (2018), below
  the preregistered materiality concern; 2020 and 2024 MDD improve.
- Turnover: invested-year mean increases by NTD 209,069.81. Mechanical 10 bps
  and 20 bps turnover stresses remain positive versus frozen in 6/8 years,
  but are diagnostic because the frozen replay itself is zero-cost.
- Benchmark: formal 0050 total return is source-backed. Strategy market input
  remains `PIT_PROXY_RESEARCH_ONLY`; excess is therefore qualified diagnostic
  context, not an accounting-parity or production claim.
- Status: research candidate only, not Frozen. Job5 and Job6 were not started.

Verification commands:

```text
python -m unittest tests.test_job4_final_integrated_search -v
python -m CODE.research.build_job4_final_package
python -m unittest tests.test_job2_block_g_portfolio_nav tests.test_job4_g_conditioned_allocation tests.test_job4_final_integrated_search -v
```

Terminal outcome:
`JOB4_FINAL_MODEL_CANDIDATE__AWAITING_USER_FREEZE`.
