# Job 1 Monster50 Data Foundation GPT Review

Date: 2026-09-10

Status: `GPT_REVIEW_COMPLETE__CA_SOURCE_MATERIALIZATION_PENDING`

## Conclusion

The completed Codex Data Foundation Audit is accepted for the feature-sequence repair and regenerated research-proxy artifacts, but the Monster50 foundation is not yet fully closed for holding-path PnL.

Do not start D23 replacement, G-conditioned tuning, Entry/Exit tuning, Rapid20, Job 2, or 2026 work yet.

## Accepted Audit Findings

- The compressed-time corporate-action feature defect was reproduced before repair.
- Root cause is confirmed: quarantined rows were removed before per-code rolling features, allowing the first post-quarantine row to bridge to pre-event history and contaminate same-date aggregates.
- Correct structural order is now full chronology -> stock features -> quarantine/feature-validity gate -> clean cross-sectional aggregates -> eligible output.
- Corrected fixed-rule research-proxy stream: 9,410 triggers / 3,098 executable trades.
- PRE_CA_SAFE 3,073-trade metrics remain historical diagnostic evidence only.
- Existing RET60 Q20/Q40/Q60 quality separation survives as a comparator, not as a winner-selection authorization.

Source report: `RESULTS/JOB_1_M50_DATA_FOUNDATION_AUDIT_20260910.md`.

## Review Finding 1 — Holding-Path CA Convention

The audit counted 74 executable paths under the inclusive diagnostic window:

`entry_date <= event_date <= exit_date`

including four entries occurring on the corporate-action event date.

For economic ownership this is too broad. A next-open buyer entering on the ex-date does not own the prior distribution. The approved economic-entitlement definition is therefore:

`entry_date < event_date <= exit_date`

`ENTRY_ON_CA_DATE` remains a separate execution-edge diagnostic but is not automatically a held-through economic event.

The exact research contract is now:
`MODEL/Monster50/MONSTER50_CA_PATH_CONVENTION.md`.

Preferred accounting is explicit shareholder economics, not a generic multiplicative adjusted-price shortcut:
- cash dividend -> add to cash balance;
- free stock distribution -> increase shares;
- economic OHLC -> `shares * raw_OHLC + accumulated_cash`;
- paid-rights/cash-capital-increase or unsupported restructuring -> fail closed until separately specified.

This preserves actual economic continuity without assuming dividend reinvestment.

Preferred event-level reconciliation sources are the official TWSE `TWT49U` and TPEx ex-right/ex-dividend calculation-result tables. Both publish the ex-right/ex-dividend reference-price formula and historical result routes. The official reference price is used as a source/reconciliation anchor, not as the sole PnL convention.

## Review Finding 2 — Verification Test Gap

`tests/test_monster50_research_proxy_replay.py::test_no_event_sequence_is_unchanged` currently constructs one input, calls the same current `build_research_proxy_snapshot()` implementation twice, and asserts the two outputs are equal.

That proves determinism only. It does not prove that the repair preserved pre-fix behavior when no corporate action exists.

Required next local verification:
- replace or supplement this test with an independent expected-output fixture or a pinned pre-fix no-event baseline generated from the parent implementation;
- the baseline must exclude event/quarantine effects so it tests only no-event invariance;
- record the exact test command and result in the closure report.

This is a verification deficiency, not evidence that the production repair is wrong.

## Review Finding 3 — Governance Drift

The completed Codex commit correctly updated the top-level state in `CURRENT_STATUS.md` and `HANDOFF.md`, but both retained stale body text from the prior 3,073-trade PRE_CA_SAFE phase. `CURRENT_STATUS.md` also retained the superseded year-conditioned GOOD/BRIDGE/STRESS development language despite the user-approved delta now archived at `HISTORY/decisions/JOB1_G_CONDITIONING_DELTA_20260910.md` and durably owned by `MODEL/MODULE_CONTRACTS.md`.

`ROADMAP.md` described the later Job 4 G-conditioned recursive stage but did not explicitly reconcile the narrower user-approved Job 1 permission to consume frozen daily G as an exogenous branch condition.

These are authority-state drift/documentation defects, not model-result conflicts. They are repaired in the same governance reconciliation checkpoint, with a pre-change backup under:

`HISTORY/backup/2026-09-10T17-17-15+08-00-job1-m50-gpt-review-reconciliation/`

## Next Execution-Dependent Closure

No new Codex task is authorized by this review itself.

When separately authorized, the next local task must be narrow and stop after review-ready output:
1. materialize official TWSE/TPEx event terms for affected corrected Monster50 trade/label paths;
2. reclassify true economic crossings using `entry_date < event_date <= exit_date`;
3. classify simple vs complex events;
4. implement/replay the shares + cash economic path for supported simple events;
5. fail closed on paid-rights/unsupported/source-conflict events;
6. repair the no-event regression verification;
7. rerun only the fixed foundation metrics and existing Q20/Q40/Q60 survivorship comparators;
8. STOP for GPT review.

## Protected Boundaries

- 2026 remains sealed.
- Run One remains read only.
- No new Select/Entry/Exit threshold search.
- No D23 implementation yet.
- No TW-G implementation/tuning in this closure.
- No Rapid20.
- No Job 2.
- No automatic follow-on.
