status: COMPLETE
watcher_execution: MANUAL
task_id: JOB1-M50-CA-ACCOUNTING-CLOSURE-20260910-16
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input

## Completion Record

`JOB1-M50-CA-ACCOUNTING-CLOSURE-20260910-16` completed as `JOB_1_M50_CA_ACCOUNTING_READY_FOR_GPT_REVIEW`. Its closure report is `RESULTS/JOB_1_M50_CA_ACCOUNTING_CLOSURE_20260910.md`. This inbox is not executable and must not be replayed; STOP for GPT review.

## Purpose
Execute only the narrow Monster50 corporate-action holding-path accounting closure approved after GPT review.

This task must close the economic-path accounting for the corrected FEATURE_CA_SAFE Monster50 research foundation, repair the no-event verification deficiency, rerun only fixed comparators, and STOP for GPT review.

Do not perform alpha tuning.

## Read first
Follow current repo recovery order and then read the task-specific authority:
- README.md
- AGENTS.md
- CENTRAL/SPEC.md
- CENTRAL/ROADMAP.md
- CENTRAL/CURRENT_STATUS.md
- HANDOFF.md
- CENTRAL/WORKSPACE_POLICY.md
- RESULTS/JOB_1_M50_DATA_FOUNDATION_AUDIT_20260910.md
- RESULTS/JOB_1_M50_DATA_FOUNDATION_GPT_REVIEW_20260910.md
- MODEL/Monster50/MONSTER50_CA_PATH_CONVENTION.md
- DATA/DATA_CATALOG.md
- DATA/SOURCE_MANIFEST.md

2026 remains sealed. Run One is READ ONLY.

## Phase 0 — Preflight hard gate
1. Confirm this exact task is READY and no other Codex task is active.
2. Confirm repository identity and branch.
3. Confirm DATA/Download is empty before substantive work.
4. Confirm the corrected foundation artifacts under `DATA/derived/monster50_job1/data_foundation_audit_20260910/` are present and hashes/row counts are internally consistent with the audit report.
5. Do not mutate the prior foundation artifacts; write a new versioned closure directory.

## Phase 1 — Reclassify true economic crossings
The prior audit used the diagnostic inclusive window:
`entry_date <= event_date <= exit_date`.

For economic entitlement use the approved rule:
`entry_date < event_date <= exit_date`.

Requirements:
- reclassify all corrected executable-trade paths;
- reclassify all candidate research-label horizons using the same strict entry-date ownership rule;
- retain `ENTRY_ON_CA_DATE` as a separate execution-edge diagnostic only;
- an entry on the ex-date receives no prior distribution;
- an exit on the ex-date is treated as held through the event and receives the entitlement before that exit execution;
- report old inclusive count vs strict economic-entitlement count.

## Phase 2 — Official event-term materialization
Materialize official event-level terms only for events needed by the affected corrected Monster50 trade/label paths. Prefer targeted retrieval over an unrelated full-market scrape.

Source hierarchy:
- listed securities: official TWSE historical ex-right/ex-dividend calculation-result route, including TWT49U where applicable;
- OTC securities: official TPEx historical ex-right/ex-dividend calculation-result route;
- do not substitute unofficial aggregators when the official route is unavailable.

Preserve listed and OTC provenance separately.

For every needed event retain, where the official source provides/supports them:
- event_date
- code
- market
- event_type
- pre_event_close
- ex_reference_price
- cash_dividend_per_share
- free_share_ratio
- cash_subscription_ratio
- subscription_price
- source_name
- source_url_or_route
- retrieved_at
- raw_payload_sha256
- normalization_version
- event_accounting_status

Rules:
- preserve raw official payloads or deterministic source snapshots with hashes;
- preserve source fields before normalization;
- do not infer multiple missing entitlement terms from one reference-price equation when the solution is underdetermined;
- if required economic terms cannot be supported, classify the path/event fail closed rather than guess;
- historical retrieval may support ex-post accounting reconstruction only from the effective event date onward; it may not feed pre-event Select/Entry.

## Phase 3 — Event reconciliation and classification
For each materialized event:
1. compare official pre-event close and ex-reference price with the research raw-price series where comparable;
2. recompute the official reference-price formula when sufficient official fields exist;
3. retain unrounded formula output and official rounded/tick reference separately;
4. document tolerance/rounding logic explicitly;
5. classify exactly one:
   - `CA_SIMPLE_SUPPORTED`
   - `CA_COMPLEX_EVENT_FAIL_CLOSED`
   - `CA_SOURCE_MISSING_FAIL_CLOSED`
   - `CA_SOURCE_CONFLICT_FAIL_CLOSED`

Simple supported events may include cash dividend and/or free stock distribution only when no paid-rights/cash-capital-increase or unsupported restructuring component remains.

Fail closed at minimum for:
- cash-capital-increase / paid-rights ratio > 0;
- subscription-price/rights cases requiring external-capital assumptions;
- capital reduction / return of capital without an explicit approved rule;
- split, merger, exchange, conversion, or other unsupported restructuring;
- unresolved source disagreement;
- missing required entitlement terms.

Do not silently convert complex events into a multiplicative adjustment factor.

## Phase 4 — TDD economic-path implementation
Implement the smallest isolated holding-path accounting helper necessary to apply `MODEL/Monster50/MONSTER50_CA_PATH_CONVENTION.md`.

Write tests before production implementation for at least:
- cash-dividend-only held-through event;
- free-stock-distribution-only held-through event;
- mixed cash + free-stock simple event;
- entry on event date receives no prior entitlement;
- exit on event date receives entitlement;
- multiple simple events compound shares/cash correctly;
- paid-rights/cash-capital-increase fails closed;
- missing required event terms fail closed;
- source-conflict status fails closed;
- 2026 input/path is rejected.

Economic path for supported simple events:
- initialize `shares=1.0`, `cash=0.0` at entry;
- cash dividend: `cash_after = cash_before + shares_before * cash_dividend_per_share`;
- free shares: `shares_after = shares_before * (1 + free_share_ratio)`;
- event entitlement is effective before the event-date market execution for a position already held from a prior date;
- `economic_OHLC = shares * raw_OHLC + accumulated_cash`;
- realized return / MFE / MAE / proof-failure / warning-reversal / continuation / terminal path metrics must use economic wealth path when the path is valid.

Important Job 1 scope note:
- dividend cash is an economic entitlement for trade-path wealth accounting;
- do not introduce portfolio cash-availability/reinvestment assumptions; payment-date deployability belongs to later portfolio accounting, not this task.

No Select/Entry threshold change is allowed.

## Phase 5 — Repair the no-event verification deficiency
The current `test_no_event_sequence_is_unchanged` is insufficient because it calls the same current implementation twice.

Replace or supplement it with an independent invariant check, preferably:
- a pinned expected no-event output fixture produced from the pre-fix parent implementation on a no-event sequence; or
- independently specified expected values that do not call the production function to generate the expected output.

The invariant must demonstrate that the chronological CA repair did not alter no-event feature semantics.

Also rerun the bug-specific CA regression tests and record the exact commands/results. Do not claim red-green evidence that was not actually observed.

## Phase 6 — Rebuild CA-accounted research outputs
Write new versioned outputs under:
`DATA/derived/monster50_job1/ca_accounting_closure_20260910/`

At minimum produce:
- `event_terms_affected_paths_2017_2025.csv`
- `event_source_manifest.csv` or `.json`
- `trade_ca_accounting_2017_2025.csv`
- `label_ca_accounting_2017_2025.csv`
- `economic_trade_ledger_2017_2025.csv`
- `ca_accounting_status_summary.json`
- `before_after_ca_metrics.csv`
- `yearly_metrics.csv`
- `ret60_survivorship.csv`

Preserve prior artifacts; do not overwrite the Data Foundation Audit directory.

Every trade/label path must end in exactly one relevant accounting state:
- `CA_NO_EVENT_PATH`
- `CA_ECONOMIC_PATH_VALID`
- `CA_COMPLEX_EVENT_FAIL_CLOSED`
- `CA_SOURCE_MISSING_FAIL_CLOSED`
- `CA_SOURCE_CONFLICT_FAIL_CLOSED`

Do not include fail-closed paths in formal economic PnL summaries as if valid. Report their counts separately.

## Phase 7 — Fixed comparisons only
Rerun only:
- corrected base Monster50 fixed-rule stream metrics;
- yearly metrics;
- existing RET60_Q20;
- existing RET60_Q40;
- existing RET60_Q60.

No new threshold search.

Report separately:
1. valid economic-accounted all-eligible paths;
2. no-event paths;
3. fail-closed excluded paths;
4. historical raw-path comparison for attribution only.

Purpose: determine the numerical impact of correct CA path accounting and whether the existing fixed RET60 quality-separation observation survives. This is not candidate selection.

## Phase 8 — Verification
Run all relevant Monster50 tests plus the new CA-accounting tests.

Verify explicitly:
- strict entitlement rule is used;
- entry-on-event-day reclassification is correct;
- supported simple events reconcile to official event data within documented rounding/tick treatment;
- no unsupported event is silently treated as simple;
- no-event invariant is independently verified;
- one-active-position-per-code remains intact;
- 2026 seal remains enforced;
- Run One was not modified;
- DATA/Download remains empty;
- no follow-on task is created.

Record exact test commands, counts, pass/fail output, and any blocked source cases in the final report.

## Required report
Create:
`RESULTS/JOB_1_M50_CA_ACCOUNTING_CLOSURE_20260910.md`

It must answer:
1. strict economic-entitlement crossing count after removing entry-on-event false ownership;
2. trade and label crossings by market/event/accounting status;
3. official-source coverage for required events;
4. simple vs complex vs missing/conflict counts;
5. reconciliation mismatch count and explanation;
6. corrected economic PnL overall/yearly vs raw-path diagnostic;
7. D44/D42 exit behavior changes caused by economic paths;
8. MFE/MAE/winner-bucket changes;
9. Q20/Q40/Q60 survivorship after economic accounting;
10. exact no-event invariant verification method and test result;
11. remaining source/PIT blockers before D23/G-conditioned Monster50 research.

## Hard boundaries
- No autonomous tuning.
- No new Select/Entry/Exit thresholds.
- No D23 replacement implementation.
- No TW-G/G implementation or tuning.
- No Rapid20.
- No Job 2 allocation/sizing/add-reduce/NAV.
- No 2026 outcomes.
- Run One READ ONLY.
- No automatic follow-on.

## Completion
End in exactly one:
- `JOB_1_M50_CA_ACCOUNTING_READY_FOR_GPT_REVIEW`
- `JOB_1_M50_CA_ACCOUNTING_BLOCKED`

Update `CENTRAL/CODEX_JOB_STATE.md`, `CENTRAL/CURRENT_STATUS.md`, and `HANDOFF.md` consistently at completion, run any required rule audit for changed governance/state files, push, and STOP.
