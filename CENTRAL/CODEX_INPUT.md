status: BLOCKED
watcher_execution: MANUAL
task_id: JOB1-CORE-TRADE-VALIDATION-PLUS-DOJOB-20260910-06
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input

Execution result: `JOB1-CORE-TRADE-VALIDATION-PLUS-DOJOB-20260910-06` is `JOB_1_CORE_TRADE_VALIDATION_BLOCKED`. Part A manual workflow preflight was implemented; Part B cannot legally produce a formal trade ledger from the current dependency contract.

## Combined task — optimize `do job` workflow first, then complete Job 1 core trade validation

### Execution order
1. Optimize and verify the `do job` workflow contract/tooling.
2. Only after that workflow is stable, execute the Job 1 Monster50 core trade validation.
3. Do not enter Job 2 or TW-G closure.
4. 2026 remains sealed.

---

# Part A — `do job` workflow optimization

## Goal
Make `do job` the default manual execution path and remove unnecessary watcher dependence.

Desired behavior when the user says `do job`:

`git pull --ff-only origin main`
→ inspect exactly what the pull changed
→ classify changed paths
→ decide whether execution can proceed automatically
→ run Download ingress gate if needed
→ execute current READY job only when safe

## Required classification logic
After pull, compare pre-pull HEAD vs post-pull HEAD and inspect changed paths.

### Class A — dispatch-only
Allowed paths only:
- `CENTRAL/CODEX_INPUT.md`
- `CENTRAL/CODEX_JOB_STATE.md`

Behavior:
- validate task_id/input hash/status consistency
- if READY and consistent, execute directly
- no additional user confirmation

### Class B — dispatch + ingress
Allowed paths:
- Class A paths
- `DATA/Download/**`

Behavior:
- validate dispatch consistency
- run the formal Download ingress gate first
- validate/canonicalize/repair references/delete consumed ingress
- require `DATA/Download/` empty
- then execute the READY job directly
- no extra user confirmation if no other paths changed

### Class C — anything else
Examples:
- `CENTRAL/WORKSPACE_POLICY.md`
- `CENTRAL/SPEC.md`
- `CENTRAL/ROADMAP.md`
- `CENTRAL/CURRENT_STATUS.md`
- `HANDOFF.md`
- `README.md`
- `AGENTS.md`
- `CODE/**`
- `MODEL/**`
- `tests/**`
- any canonical `DATA/**` outside `DATA/Download/**`
- any deletion/rename outside the explicitly allowed dispatch/Download paths

Behavior:
- STOP before executing the job
- report the exact changed paths and concise reason they are outside the auto-execute set
- require explicit user confirmation before continuing

## Hard failure conditions
Always stop and report; never auto-resolve:
- working tree dirty before pull, except explicitly ignored runtime files
- `git pull --ff-only` fails
- merge/rebase required
- branch/repo identity mismatch
- CODEX_INPUT / CODEX_JOB_STATE mismatch
- non-READY dispatch
- Download ingress validation fails
- active/stale RUNNING transaction conflict

## Download ingress contract
Preserve the current hard gate:
`receive job -> scan Download -> validate -> canonicalize -> repair references/provenance -> delete ingress copies -> verify Download empty -> main job`

No formal artifact may retain a dependency on `DATA/Download/...`.

## Watcher role
The watcher is OPTIONAL convenience tooling, not required for normal `do job` execution.

Reconcile current documentation/tooling so it is truthful:
- `do job` manual pull/check/execute is the default path
- watcher may remain available only as optional sync/preview convenience
- do not imply watcher launches Codex if it does not
- remove or correct stale wording in README/AGENTS/WORKSPACE_POLICY as needed

## Implementation constraints
Because this changes workflow/governance semantics:
- create the required pre-change backup under `HISTORY/backup/`
- update `BACKUP_HISTORY.md`
- make the smallest coherent change; do not redesign unrelated governance
- add or update tests for path classification / safe-stop behavior if such tooling exists or is created
- prefer one deterministic local helper/command path over duplicated logic

## Acceptance tests for `do job`
Demonstrate at minimum:
1. dispatch-only pull -> auto execute eligible
2. dispatch + Download pull -> ingress gate then auto execute eligible
3. pull containing README/governance/code/model change -> STOP and request user confirmation
4. dirty working tree -> STOP
5. ff-only failure -> STOP
6. dispatch/state mismatch -> STOP
7. Download validation failure -> STOP
8. watcher absent/not running -> `do job` still works

Do not execute the Job 1 main work until Part A passes these checks.

---

# Part B — Job 1 Monster50 core trade validation

## Context
Industry prerequisite is closed:
- protected 2017-2025 presence rows: 3,766,335
- missing_historical_tradable_security_date_industry = 0
- unmapped_codes = []
- 2,276 dated intervals

This does not by itself prove Job 1 model quality.

Required Job 1 pipeline:
`Universe -> Select -> Entry -> Profit -> Exit -> Independent Trade Ledger`

No portfolio compounding, Allocation, G/Market Safety, Crash, Recovery, Sizing, NAV optimization, Job 2 work, or 2026 outcomes.

## Objective
Produce a fresh 2017-2025 Monster50 independent trade ledger and a decision-grade KPI package answering:
1. net expectancy per independent trade
2. candidate/trade density by year
3. whether enough high-upside stocks are captured
4. whether results are stable across years
5. whether performance depends on a few codes/trades/industries
6. whether downside/execution is acceptable for a Job 1 freeze

Rapid20 remains a secondary challenger and cannot substitute for Monster50 primary results.

## Required trade ledger fields
At minimum:
- code
- signal/select date
- entry date / price
- exit date / price
- holding days
- gross return
- net return under current Job 1 cost convention
- exit reason
- select/entry trace identifiers or rank/score needed for audit
- industry at signal/entry date where applicable

## Required KPIs — overall and yearly 2017-2025
- trade count
- unique code count
- selectable candidate count, where measurable
- entry conversion rate
- mean net return/trade
- median net return/trade
- win rate
- Profit Factor
- average winner
- average loser
- payoff ratio
- dispersion measure
- P10/P25/P75/P90 net-return quantiles
- average/median holding days

## High-upside capture audit
Outcome thresholds are evaluation diagnostics only, never signal inputs.

Report entered trades and unique entered codes achieving:
- >= +10%
- >= +20%
- >= +30%
- >= +50%

If the existing frozen Monster50 label contract supports it, also report opportunity recall/capture:
- total eligible high-upside opportunities
- selected
- entered
- missed at Select
- missed at Entry

Do not invent a new optimized label. If formal recall cannot be computed, state why.

## Density / concentration / robustness audit
Report:
- trades per year
- monthly trade-count distribution
- zero-trade months by year
- top 5 / top 10 codes share of positive P&L
- top 5 / top 10 trades share of positive P&L
- industry concentration of trades and positive P&L
- best/worst year by per-trade expectancy
- leave-one-year-out expectancy/PF or equivalent year-exclusion sensitivity
- result after removing top 5 winning trades
- result after removing top 10 winning trades

## Incumbent comparison
If a reproducible Monster50 incumbent/champion exists under the same 2017-2025 data and cost convention, include it. Do not compare against stale accepted trades or mismatched conventions.

At minimum compare:
- mean/median net return/trade
- win rate
- Profit Factor
- trade count
- yearly positive-expectancy count
- high-upside threshold counts
- concentration sensitivity

If fair comparison is not reproducible, say so explicitly.

## PIT / anti-overfit rules
- 2017-2025 only
- 2026 sealed
- no present-day/static industry backfill
- no accepted-trade replay as source generation
- no year-specific exceptions
- no tuning merely to improve this report unless already authorized by existing Job 1 contract

## Final state
Do not mark Job 1 complete merely because code/tests run.

End with exactly one:
- `JOB_1_CORE_TRADE_VALIDATION_READY_FOR_USER_DECISION`
- `JOB_1_CORE_TRADE_VALIDATION_BLOCKED`

Final package must include:
- Recommended Final if evidence supports one
- up to 3 real candidates only when meaningful alternatives exist
- KPI comparison
- candidate density sufficiency judgment
- high-upside capture sufficiency judgment
- concentration/outlier dependence judgment
- robustness/PIT/source status
- exact blocker if any

## Repo updates
Use existing canonical paths where possible.
Update `CENTRAL/CURRENT_STATUS.md` so industry coverage closure alone is not treated as final Job 1 completion if core-trade validation is still pending.

Before checkpoint/push:
- relevant tests pass
- `DATA/Download/` empty
- 2026 untouched
- no transient Download references remain
- do not advance to Job 2
