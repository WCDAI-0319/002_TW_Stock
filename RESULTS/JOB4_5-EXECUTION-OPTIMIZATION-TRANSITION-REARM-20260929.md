# Job4.5 execution feasibility and bounded policy screen

task_id: JOB4_5-EXECUTION-OPTIMIZATION-TRANSITION-REARM-20260929
status: BLOCKED
mainline_job: JOB4_5
terminal_status_sync_token: JOB45EXEC
jev_checkpoint_manifest: DATA/derived/job45_execution_20260929/jev_lifecycle_checkpoints.json
terminal_manifest: DATA/derived/job45_execution_20260929/terminal_manifest.json

Job4 research baseline V4, `TIER_I_X_TIER__REPEAT_DIMINISHING_050_025_SIGNAL_PIT`, remains the fixed, research-only pre-execution target. This task entered the user-authorized Job4.5 Roadmap substage; it neither adopted an execution finalist nor froze/promoted a model. All reported portfolio cells use the same 2017–2025 yearly-reset carrier, inherited G and conditional YELLOW/ORANGE 1% target ceiling, exact shared-cash accounting, and no 2026 outcomes. Ten basis points per transaction side is an **uncalibrated sensitivity**, not a certified fee/slippage assumption.

## Blocked prerequisite

No tested execution policy has simultaneously established executable-liquidity feasibility, the hard opening G cap, accounting and source/PIT fitness. The legacy 2017–2025 daily OHLCV source is catalogued `PIT_PROXY_RESEARCH_ONLY` (`DATA/DATA_CATALOG.md`, `M50-LEGACY-OHLCV-2017-2025`); original availability, vendor revisions and corporate-action treatment are unknown. A one-day official comparison reconciles 951 common OHLCV rows, including volume (`RESULTS/JOB_1_LEGACY_OHLCV_PROXY_AUDIT.md`), but cannot certify the full period or open-session executable capacity.

In the final-source exact-target 10bps control, nine orders exceed even the observed **full-session** proxy volume, with maximum 5.0983×. The same-day volume is diagnostic-only and never enters a live decision. A causal 5%-of-prior-session-volume order cap avoids using future volume but produces 76 opening G-cap-shortfall sessions, including RED/zero-G sessions; thus that cell fails a hard guard. A 5% prior-session inventory cap with a 100% prior-session order cap also fails G in 72 sessions. The separate 100%-order-cap screen failed G in 60 sessions, but its source pin predates the final runner revision and is exploratory only. All five rows below were rerun with the final exact engine/runner SHA. `deterministic_guard_matrix.csv` is the machine-readable adjudication.

## Attempted in-envelope paths

| Matched cell | 2018–25 geometric annual equivalent | Mean annual actions | Worst annual MDD | Opening G shortfall sessions | Adjudication |
|---|---:|---:|---:|---:|---|
| Exact target, assumed 10bps | 25.4785% | 53,139.5 | -22.6697% | 0 | Research-only: 9 orders > full-day proxy volume |
| 5bps NAV no-trade band, assumed 10bps | 24.7116% | 12,552.4 | -22.5470% | 0 | Research-only: volume screen fails |
| 5bps band + 100/side action budget, largest-error priority | 24.9014% | 11,768.9 | -22.4494% | 0 | Research-only: volume screen fails |
| Matched Track B conviction priority | 24.8653% | 11,792.0 | -22.4459% | 0 | Below efficiency-only geometry; volume screen fails |
| 5bps band + 5% prior-session order-volume cap | 23.4394% | 12,517.6 | -22.5206% | 76 | Hard-G fail; max shortfall NT$21,495.87 |

The exact 10bps replay reconciles code gross P&L to portfolio P&L to less than NT$0.000001 and preserves the opening G cap. The default engine's zero-liquidity-limit behavior was separately reconciled to the pre-change exact-cost replay with no yearly KPI differences; the final-source exact replay was then repeated. No-trade and action-budget variants reduce action burden but do not establish executable fills. The bounded Track B event, conviction and deterioration priority screens did not reverse the source blocker; only the conviction cell was repeated under the final source revision for terminal comparison. Prior-session 5% order and 5% inventory caps were repeated with final source pins and failed G; the 100% order cap was an earlier exploratory screen. None is a lawful replacement.

Exact inputs, per-year NAV and event ledgers, source hashes and both G/accounting and volume screens are under `DATA/derived/job45_execution_20260929/`. Candidate fingerprints distinguish final-source reruns from earlier exploratory source versions. The independent research-knowledge registry is unchanged: no provisional execution finding was promoted to a durable accepted conclusion without independent semantic review. The inherited Job3/Job4 closed paths were not reopened.

## Unattempted paths and disposition

- Minimum-notional/target-delta variants, batching, scheduled rebalance and turnover penalties can change action timing and tracking error, but cannot certify opening fills or 2017–2025 costs from the existing proxy. Once a RED/zero-G change arrives, simply deferring a volume-limited sale does not satisfy the hard G cap; further parameter sweeps on the same source are not a productive route to a lawful Final Integrated Model.
- More Track B ranking variants cannot repair source availability or the G-versus-liquidity conflict. They remain in-envelope only after the execution feasibility prerequisite is established.
- A trivially all-cash execution policy avoids fills but abandons the fixed V4 target and the long-horizon geometric-return objective; it is not a meaningful Pareto finalist.
- New official or otherwise reconcilable execution-time liquidity/cost data, changes to the fixed target or a hard G rule, and production/Freeze are outside this task's authority. No 2026 outcome was opened.

## Exact evidence needed to unblock

An explicit user authorization for a new historical source (and a credential only if that source requires one), or an existing-source pointer not present in the catalog, with 2017–2025 exchange/security coverage, timestamped decision availability, open/intraday executable volume and price, corporate-action/unit reconciliation, plus a defensible fee/slippage schedule. Rebuild the same fixed-V4 cells, reconcile event-to-NAV and accounting, and demonstrate exact opening G/RED guard compliance and feasible participation. If the sourced replay proves the two requirements structurally incompatible, a separate user decision on architecture/hard-guard change is required. Independent semantic review and a terminal Jev recheck precede any accepted Final Integrated Model or Freeze request.

## No other productive in-envelope path

The tested lawful-efficiency controls retain a proxy-volume infeasibility signal; causal liquidity constraints breach G. The missing source is not a tunable research parameter, and the remaining policy families cannot replace its PIT/execution evidence. Therefore Job4.5 is terminal `BLOCKED` at this exact prerequisite, not `COMPLETE`, not a Freeze-ready final model and not a transition to Job5. V4 remains the canonical research baseline. Typed terminal Jev ranking was proactively attempted after deterministic filtering, but the environment had no configured Jev credential; `CANDIDATE_TRIAGE`, `DATA_READINESS` and `TERMINAL_UNRESOLVED_RISK` record `jev_unavailable/CREDENTIALS_UNAVAILABLE`. This is non-blocking and supplies no promotion authority.
