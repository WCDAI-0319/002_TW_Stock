status: AUTHORIZED_RESUME_DECISION
task_id: JOB2-ROADMAP-CONTINUATION-TRUST-DOCTRINE-RECONCILE-THROUGH-G-20260919
scope: SAME_RUNNING_ROADMAP_JOB

# Job2 Block C historical-source execution gate

Purpose: prevent a predicted blocker from substituting for execution of an authorized source-recovery path.

## Mandatory rule

Before Block C may again be marked INTERRUPTED/BLOCKED for Crash D5/D7 source exhaustion, the executor MUST actually execute the authorized TWSE historical-date MI_INDEX route and commit durable evidence to main.

Prediction, policy interpretation, or another forward capture does NOT satisfy this gate.

Required historical probe route:
https://www.twse.com.tw/exchangeReport/MI_INDEX?date=YYYYMMDD&response=html&type=ALLBUT0999

## Minimum acceptance evidence

Probe representative historical trading dates across every calendar year 2017-2025, including stress periods and at least one normal date per year.

For every tested date, durable evidence must record:
- requested date and returned report date;
- HTTP/result status;
- raw response hash/provenance;
- table/schema identities;
- presence/absence of 0050;
- 0050 O/H/L/C;
- stock advance/decline/unchanged counts;
- per-security volume and price-direction fields sufficient to assess up/down-volume reconstruction;
- any schema/semantic discontinuity or missing-field reason.

Required output before interruption:
- a date-by-date probe matrix under DATA/derived/job2_block_c/;
- a result memo under RESULTS/ stating PASS_RECONSTRUCTION_ROUTE or FAIL_RECONSTRUCTION_ROUTE with exact evidence.

## If route passes

Continue immediately to deterministic 2017-2025 D5 materialization, PIT/source gate, D7 rebuild, then Crash -> Recovery -> Allocation -> Sizing -> Portfolio/NAV under the same ROADMAP_JOB.

## If route fails

Only then may the executor evaluate whether all other already-authorized semantic-equivalent source routes are exhausted. If yes, record exact alternatives-exhausted evidence and INTERRUPT.

## Prohibited shortcut

Do not perform another forward capture as a substitute for this historical probe.
Do not stop after describing the plan.
Do not create a new task.
Preserve COMPOSITION_027, LIGHT_SWITCH_015, frozen Job1 identities, and sealed 2026.