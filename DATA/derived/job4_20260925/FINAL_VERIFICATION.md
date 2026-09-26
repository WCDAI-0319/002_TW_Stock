# Job4 final verification

Task: `JOB4-G-CONDITIONED-RECURSIVE-OPTIMIZATION-20260925`.

- Scope: 2017--2025 YEARLY_RESET only; no 2026 outcome was read.
- Baseline/no-op: `JOB4_NOOP` is the frozen comparator; its prior foundation
  replay is exact.
- Timing: the delayed-entry assertion accepts only signal-index + 1 + delay
  on the code-specific observable schedule; focused regression tests cover a
  valid one-session delay and an invalid offset.
- Shared cash / cap: every row in `validation_execution.csv` has
  `all_open_cap_invariants_pass=True` and `cap_shortfall_sessions=0`.
  Initial frozen sizing remains `UNCAPPED_EQUAL_M`; this does not assert a
  universal 10% initial per-code cap.
- Reproducibility: `python CODE/research/validate_job4_entry.py` regenerates
  the validation CSVs from the stored stateful replays.
- Benchmark: no formal 0050 total-return parity claim is made.  The frozen
  strategy price/corporate-action/dividend basis remains a qualified,
  diagnostic comparison boundary.
- Verification run: `python -m unittest tests.test_job2_block_g_portfolio_nav
  tests.test_job4_g_conditioned_allocation -v` passed 15/15 on 2026-09-26.
- Workspace hygiene: the large gzip replay streams, logs and pid files remain
  untracked local runtime evidence; compact decision CSV/Markdown evidence is
  tracked.  No Job1/Job2/Job3 frozen artifact was changed.
