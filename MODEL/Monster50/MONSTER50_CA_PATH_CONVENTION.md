# Monster50 Corporate-Action Holding-Path Convention

Date: 2026-09-10

Status: `CA_CENSORED_RESEARCH_ALLOWED__FORMAL_FREEZE_BLOCKED`

## Purpose

Define how Monster50 trade paths and research-label paths must account for corporate actions without turning mechanical ex-right/ex-dividend price changes into false alpha, false failure, or false realized PnL.

This contract does not change the existing feature-quarantine rule and does not authorize tuning.

## Separation Of Roles

### Upstream feature construction

Keep the current chronological feature contract:
- calculate stock rolling features on the complete chronological raw-price sequence;
- event date t0 through t+60 remains signal-ineligible;
- only clean + finite-feature constituents enter same-date cross-sectional aggregates;
- do not use future corporate-action terms to repair pre-event Select/Entry features.

### Holding-path accounting

Corporate-action economics affect a trade/label path only when the position actually owns the entitlement.

Economic-entitlement window:

`entry_date < event_date <= exit_date`

Implications:
- `ENTRY_ON_CA_DATE` is not a held-through event and receives no prior distribution; keep it as a separate execution-edge diagnostic.
- `EXIT_ON_CA_DATE` is held through the event and receives the event entitlement before the exit execution on that date.
- for research labels, apply the same rule using the label's next-open entry date.

The earlier inclusive audit window `entry_date <= event_date <= exit_date` remains historical diagnostic evidence only and must not be reused as the economic-entitlement definition.

## Supported Simple Events

A simple event is one whose economics can be represented entirely by:
- cash dividend per pre-event share; and/or
- free stock distribution / stock dividend ratio;
- with no paid-rights/cash-capital-increase component and no unsupported restructuring component.

For each active path maintain:

`shares_t`

`cash_t`

Initialize at entry:

`shares_entry = 1.0`

`cash_entry = 0.0`

At a supported event date, using the share count immediately before the event:

`cash_after = cash_before + shares_before * cash_dividend_per_share`

`shares_after = shares_before * (1 + free_share_ratio)`

For every raw OHLC observation after applying all effective events through that timestamp:

`economic_open = shares_t * raw_open + cash_t`

`economic_high = shares_t * raw_high + cash_t`

`economic_low = shares_t * raw_low + cash_t`

`economic_close = shares_t * raw_close + cash_t`

Trade/label return relative to entry price:

`economic_return_t = economic_price_t / raw_entry_price - 1`

Use the economic OHLC path for holding-period quantities whose meaning is shareholder wealth rather than quoted per-share price, including realized return, MFE, MAE, proof/failure thresholds, giveback, warning/reversal, and terminal-path attribution.

Cash is retained as cash inside the trade path; this contract does not assume dividend reinvestment into additional shares.

## Complex Events — Fail Closed

Do not silently force complex events into the simple-event formula.

At minimum classify as `CA_COMPLEX_EVENT_FAIL_CLOSED` when any of the following is present:
- cash capital increase / paid-rights ratio > 0;
- a subscription price or paid-rights entitlement requiring an external-capital assumption;
- capital reduction / return of capital not covered by an explicit approved rule;
- split, merger, exchange, security conversion, or other restructuring whose economic entitlement is not fully represented by the supported fields;
- source disagreement or missing required event terms.

Complex-event paths may remain in diagnostic counts but may not enter formal PnL, winner/failure labels, tuning, or candidate selection until a separate exact economic convention is approved.

## Source Contract

Preferred authoritative historical sources:

### Listed securities
Taiwan Stock Exchange `TWT49U` ex-right/ex-dividend calculation result table.

Official formula published by TWSE:

`ex_reference = (pre_close - cash_dividend + subscription_price * cash_subscription_ratio) / (1 + free_share_ratio + cash_subscription_ratio)`

The TWSE historical table has been available for dates since 2003-05-05.

### OTC securities
Taipei Exchange ex-rights/ex-dividend calculation result table.

TPEx publishes the same reference-price structure and states that its result table is available from 2008-01-02, with a separate historical route for 2000-09 through 2007-12.

## Required Materialized Event Fields

For each affected event retain at minimum:
- `event_date`
- `code`
- `market`
- `event_type`
- `pre_event_close`
- `ex_reference_price`
- `cash_dividend_per_share`
- `free_share_ratio`
- `cash_subscription_ratio`
- `subscription_price`
- `source_name`
- `source_url_or_route`
- `retrieved_at`
- `raw_payload_sha256`
- `normalization_version`
- `event_accounting_status`

Do not collapse listed and OTC provenance into one anonymous event source.

## Reconciliation / Validation

For every materialized event:
1. preserve the official reported pre-event close and ex-reference price;
2. preserve all available entitlement terms rather than only a derived adjustment factor;
3. recompute the applicable official reference-price formula as a validation field where inputs exist;
4. retain official rounding/tick behavior separately from unrounded formula output;
5. fail closed on unexplained source/formula mismatches;
6. deduplicate multiple source rows only with explicit source priority and retained provenance.

The official ex-reference is a reconciliation anchor. It is not by itself the trade-return convention because a single multiplicative back-adjustment would implicitly choose a dividend-reinvestment/rights treatment. Monster50 instead uses explicit shares + cash accounting for supported simple events.

## PIT / Decision-Time Rule

Corporate-action event terms are accounting inputs, not pre-event alpha features.

They may be applied to path accounting on the effective event date and afterward. They may not be fed backward into pre-event Select/Entry/ranking or used to label a pre-event signal as good/bad before the event occurs.

Historical official retrieval may be used for ex-post accounting reconstruction when the event date/terms are authoritative and the reconstructed values are applied only at the event date or later. Any unresolved vintage/source issue must remain visible in source status.

## Research Output States

Until source materialization and replay complete:
- all prior crossing results remain `PATH_CA_CONVENTION_PENDING`;
- `PATH_CA_CLEAN_ONLY` remains diagnostic only, not the preferred final research universe;
- no full all-trade PnL is called CA-safe.

After implementation, each path must be exactly one of:
- `CA_ECONOMIC_PATH_VALID`
- `CA_NO_EVENT_PATH`
- `CA_COMPLEX_EVENT_FAIL_CLOSED`
- `CA_SOURCE_MISSING_FAIL_CLOSED`
- `CA_SOURCE_CONFLICT_FAIL_CLOSED`

## Current Censored-Research Gate

User-approved decision: `CA_CENSORED_RESEARCH_ALLOWED__FORMAL_FREEZE_BLOCKED`.

The corrected foundation contains 3,098 executable trades. The 3,028 `CA_NO_EVENT_PATH` trades are eligible for censored research; 70 strict entitlement-crossing trades remain fail-closed. The label set contains 9,047 CA-clean eligible paths and 250 strict entitlement-crossing fail-closed paths. Official entitlement terms remain missing for 111 historical events, so full-sample formal performance and final freeze remain blocked.

Fail-closed rows may not feed outcome labels, tuning objectives, candidate-quality metrics, or formal performance. CA/censor status may not become a live Select/Entry feature. Every serious comparison must report censor counts, rates, and concentration. This decision does not make CA status a TW-G input and does not block independent TW-G source/materialization work.

## Non-Goals

This contract does not:
- tune Monster50;
- reopen Q20/Q40/Q60 thresholds;
- change Select/Entry rules;
- change G/TW-G;
- alter Rapid20;
- permit 2026 outcome use;
- mutate Run One.
