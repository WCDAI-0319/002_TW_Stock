# Job 1 Monster50 CA Accounting Closure

Status: `JOB_1_M50_CA_ACCOUNTING_READY_FOR_GPT_REVIEW`

## Scope And Method

This closure applied only the GPT-approved holding-path accounting contract to the corrected `FEATURE_CA_SAFE` research foundation. It made no Select, Entry, Exit, D23, TW-G/G, Rapid20, Job 2, or 2026 change.

Economic entitlement is strictly `entry_date < event_date <= exit_date`. The former inclusive diagnostic reported 74 trade crossings; strict ownership reports 70, removing four entry-on-event-date false entitlements. Strict label crossings are 250. The targeted union is 111 unique events, all classified as `TWSE` by the dated industry interval evidence.

## Official Sources And Classification

The 111 targeted events were matched to the official TWSE TWT49U historical payload route. It supplies event date, security code, pre-event close, and official ex-reference price, but not the cash dividend, free-share ratio, paid-rights ratio, or subscription price required to construct unique economic entitlements. The TPEx official `tpex_exright_daily` route was probed, but no target was TPEx and its public response is current-day rather than a parameterized historical source.

No term was inferred from the underdetermined reference-price formula. Therefore all 111 events are `CA_SOURCE_MISSING_FAIL_CLOSED`; there are zero `CA_SIMPLE_SUPPORTED`, complex, or conflict cases. Reconciliation mismatches are `0 evaluated / 111 not evaluable`: an official reference price was preserved, but no formula reconciliation is valid without all terms. Deterministic source snapshots and source hashes are under `DATA/derived/monster50_job1/ca_accounting_closure_20260910/official_source_snapshots/`.

## Economic Outputs

| Path population | Count | Treatment |
| --- | ---: | --- |
| corrected trade paths | 3,098 | raw diagnostic population |
| no-event trade paths | 3,028 | formally economic eligible; wealth equals raw path |
| strict trade crossings | 70 | excluded, source missing |
| no-event label paths | 9,047 | `CA_NO_EVENT_PATH` |
| strict label crossings | 250 | excluded, source missing |

Raw corrected-base diagnostic: mean return `1.4793%`, median `-2.1516%`, win rate `41.5107%`, PF `1.2611` across 3,098 trades. Formal economic-eligible/no-event subset: mean `1.5887%`, median `-2.0845%`, win rate `41.6777%`, PF `1.2837` across 3,028 trades. This difference is exclusion attribution only, not a strategy improvement or a candidate-selection result.

There were no supported event paths, so no D44 proof-failure, D42 warning/reversal/continuation/terminal execution date was economically recomputed. The 70 affected paths are excluded rather than silently retaining their raw exits. No-event paths preserve raw realized return and MFE exactly; raw MAE was not present in the inherited active ledger, so no MAE value is fabricated. There are no supported-event winner-bucket changes.

Fixed quality comparisons retain the raw ordering while their fail-closed crossings are excluded: Q20 `1.8060%` raw mean / `1.8875%` eligible, Q40 `2.2672%` / `2.3557%`, Q60 `2.1443%` / `2.2486%`. The corresponding eligible trade counts are 2,551, 2,014, and 1,445. These are fixed comparator observations only, not tuning.

## Verification

Executed:

```powershell
& C:\Users\User\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe -m unittest tests.test_monster50_ca_accounting -v
& C:\Users\User\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe tools/run_monster50_ca_accounting_closure.py
```

The CA test module passed 10 tests: cash-only, free-stock-only, mixed compounding, entry-day non-entitlement, exit-day entitlement, paid-rights/missing/conflict fail-closed, 2026 rejection, and an independently pinned no-event expected wealth path. The no-event invariant does not generate its expected values by calling the production function.

The runner wrote all required versioned artifacts, used the strict rule, left the prior foundation intact, and left `DATA/Download/` empty. The complete repository suite also passed: `python -m unittest discover -v` -> `Ran 89 tests` / `OK`. Run One showed only its pre-existing untracked `tmp_out/` directory and no tracked-file modification from this task.

## Remaining Blocker

The accounting implementation is closed and ready for GPT review, but event-level economic correction remains unavailable for all 111 affected historical events until a verifiable official historical entitlement-term ledger is materialized. This is a source/PIT blocker before any D23 or G-conditioned Monster50 research; this task does not authorize that follow-on work.
