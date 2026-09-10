status: IDLE
watcher_execution: MANUAL
task_id: IDLE
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input

No active Codex task.

Previous dispatch `JOB1-M50-CA-FEATURE-SEQUENCE-AUDIT-20260910-12` is withdrawn before execution.

User direction remains authoritative: GPT must complete all feasible Job 1 analysis/design prework first. Do not publish or run a Codex task merely because an execution-heavy issue is found. A new READY task requires separate user authorization after GPT has defined the research contract, expected-impact criteria, branch boundaries, validation order, and exact decision gates.

GPT prework is now documented at:
`RESULTS/JOB_1_GPT_PREWORK_ARCHITECTURE_20260910.md`

Current conclusions:
- Monster50 and Rapid20 remain fully independent alpha branches and are tuned separately;
- 2017 remains warm-up unless pre-2017 history is added;
- initial alpha discovery uses stronger-year evidence first, followed by bridge/stress challenge;
- within each branch, one common architecture may expose regime-dependent parameter surfaces; calendar year itself is never a live switch;
- later Job 2/G may choose or interpolate branch parameter surfaces using decision-time observable regime state;
- Monster50 requires a fresh PIT-safe upstream quality/ignition layer replacing the contaminated Run One D23 role rather than further D31-only tuning;
- Monster50's current snapshot sequence has a confirmed static semantic defect: it removes corporate-action-quarantined rows before stock rolling features, compressing time and allowing post-quarantine pct_change windows to bridge to pre-event prices;
- the corrected Monster50 contract is full chronological stock-feature calculation first, unsafe-row exclusion second, clean same-date industry/market aggregation third;
- existing Monster50 metrics remain `PRE_CA_SAFE_DIAGNOSTIC` until a corrected local replay exists;
- Rapid20 D46 has no same-code active-position suppression, so its 9,599-trade result is not yet position-semantically comparable;
- Rapid20 additionally has a benchmark-CA risk because rs20 does not require the 0050 benchmark return to be CA-clean;
- 2026 remains sealed;
- Run One remains read only;
- no Job 2 sizing/allocation/add-reduce/G/TW-G/Crash/Recovery execution.

No Codex execution is currently authorized.
