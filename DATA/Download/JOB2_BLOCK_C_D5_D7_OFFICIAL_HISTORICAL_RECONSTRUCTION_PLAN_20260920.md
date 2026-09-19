status: AUTHORIZED_RESUME_DECISION
task_id: JOB2-ROADMAP-CONTINUATION-TRUST-DOCTRINE-RECONCILE-THROUGH-G-20260919
scope: SAME_RUNNING_ROADMAP_JOB
uses_2026_outcomes: false

# Job2 Block C — D5/D7 official historical reconstruction plan

Resume the SAME RUNNING ROADMAP_JOB. Do not create a new task.

## New source finding

The prior conclusion that Crash D5 requires future accumulation is not yet alternatives-exhausted.

TWSE's official historical daily report route supports a historical date parameter:
https://www.twse.com.tw/exchangeReport/MI_INDEX?date=YYYYMMDD&response=html&type=ALLBUT0999

Verified historical examples show the same dated official daily report contains:
- daily market summary;
- stock up/down/unchanged counts under the stocks column;
- per-security daily volume, open, high, low, close, change sign and change amount;
- the 0050 row itself.

Therefore this route is a concrete authorized reconstruction candidate for the missing D5 chain and must be audited before treating Block C as externally exhausted.

## Phase C1 — official historical route audit

Incrementally test representative dates across every year 2017-2025 plus known stress dates and schema-change boundaries.

For each probe retain:
- exact URL/query;
- retrieval timestamp;
- HTTP status/headers when available;
- raw response bytes/hash;
- parsed table identities/column schemas;
- requested date vs reported date;
- 0050 presence and OHLC;
- stock up/down/unchanged counts;
- per-security volume and change direction;
- explicit missing/no-trade/N-A semantics.

Determine whether schema/semantics are continuously reconstructible across 2017-2025. Do not require original-day live captures merely because the endpoint is historical; apply DATA/PROJECT_DATA_TRUST_POLICY.md. Repeated captures are strengthening evidence, not a blanket prerequisite. Fail closed only for actual unresolved source-specific revision/availability/semantic discontinuity.

Use a conservative T+1 execution convention: any same-day close-derived D5 field becomes usable no earlier than the next Taiwan tradable open.

## Phase C2 — D5 deterministic materialization

If C1 passes, materialize the 2017-2025 daily D5 panel.

0050:
- Extract official daily 0050 O/H/L/C.
- Deterministically compute ret1, ret2, ret3 and rolling20 volatility from prior observations only.
- Compute close_location=(close-low)/(high-low).
- For high==low, first recover any exact Run-One generator convention if available.
- If no exact prior convention is recoverable, use the conservative neutral deterministic convention close_location=0.5 only when O/H/L/C are internally consistent and high==low; otherwise NA/fail closed. Record this as an explicit implementation convention and sensitivity-check it. It may not expand crash permission.

Breadth:
- advancer_ratio and decliner_ratio must use the dated valid stock universe, not static/current membership.
- Prefer official MI_INDEX stocks up/down/unchanged counts when their denominator semantics satisfy the D5 contract.
- Define valid breadth denominator explicitly and reproducibly; exclude unmatched/N-A rows from comparable breadth unless recovered D5 authority says otherwise.
- For up_volume/down_volume, aggregate per-security official daily volume by comparable price-direction sign over the same dated valid stock universe.
- Exclude ETF/non-stock rows from stock breadth. Use an already-certified dated security-type/universe chain where necessary; never infer historical stock membership from current membership.
- Reconcile aggregate counts against MI_INDEX stock summary each date. Mismatches beyond documented categories fail closed.

Retain raw source snapshots/provenance and a date-level audit table.

## Phase C3 — PIT/revision/source gate

Produce an explicit gate covering:
- source identity and official ownership;
- historical date continuity;
- daily-report timing;
- current forward continuity evidence already captured;
- schema/version discontinuities;
- revision risk and fail-closed treatment;
- raw artifact hashes;
- deterministic replay;
- missing-date handling.

Historical retrieval alone must not be called original live capture, but do not impose a stricter repeated-publication rule than the project trust doctrine.

## Phase C4 — D7 rebuild

If D5 passes:
- implement/recover the exact current authority from MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml: crash_pressure, recovery_pressure, stage thresholds, candidate_permission and recovery-credit semantics;
- generate D7 from D5 deterministically;
- validate no future labels/PnL/2026 enter generation;
- compare archived finite schedules/M10 outputs only as diagnostics, not source truth;
- then evaluate/formalize the Job2 Crash Candidate and continue Recovery -> Allocation -> Sizing -> Portfolio/NAV automatically.

## Existing G / profit_sum locks

Preserve:
- COMPOSITION_027;
- current Stage-2 light-switch Candidate LIGHT_SWITCH_015 from B1;
- Job1 frozen identities;
- current G cap mapping until its authorized downstream layer;
- Recovery Wave 2 ownership;
- 2026 sealed.

Final Job2 conclusion still requires true YEARLY_RESET executable AUM/NAV profit_sum, each year 2017-2025 starting NT$1,000,000, with final revalidation of LIGHT_SWITCH_015. If true portfolio evidence later dominates 015, reopen only Stage-2 light-switch parameters, not COMPOSITION_027.

## Controller rule

This official historical reconstruction route is a currently actionable in-envelope alternative. Do not return INTERRUPTED/BLOCKED before it is actually probed and either:
1. succeeds through D5/D7 and Job2 continues; or
2. fails with exact date/schema/source/PIT evidence and all other authorized source-equivalent routes are exhausted.