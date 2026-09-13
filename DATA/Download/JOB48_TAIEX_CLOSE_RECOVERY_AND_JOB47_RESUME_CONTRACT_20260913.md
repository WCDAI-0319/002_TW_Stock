# JOB48 — TAIEX Close Recovery + JOB47 Resume Contract

Status: USER_APPROVED
Date: 2026-09-13
Main base: `4c5d901e420c15119cd2de988acf030b938cb9bb`
Prior blocked task: `JOB47-TWG-RED-LINE-PREDICTIVE-TUNING-20260913`

## Purpose

Clear JOB47's two explicit blockers and continue the already-approved RED-first study in one execution path:

1. recover/certify a canonical 2017-2025 TAIEX close panel sufficient for objective drawdown-event and 5/20/60-day label generation;
2. resume the JOB47 study immediately after certification;
3. treat Challenger A and B as formal winner-eligible challengers;
4. run Challenger C as sensitivity only, not as a canonical winner candidate.

Do not stop after data recovery if A/B work is executable. Continue until all authorized JOB47 work is exhausted.

## A. Canonical TAIEX close panel

Required schema per observation:
- `observation_date`
- positive `close`
- `available_at`
- source/provider identity
- source path/reference/URL
- acquisition/as-of timestamp
- source tier under `TW_G3_SOURCE_ACCEPTANCE_POLICY.md`
- raw/extract hash
- schema/unit note
- revision/vintage note

Required period: 2017-01-01 through 2025-12-31, with unique monotonic Taiwan trading dates and no 2026 rows.

Source policy remains `OFFICIAL_PREFERRED + VERIFIED_NON_OFFICIAL_FALLBACK`:
- Tier A official primary is preferred and should be attempted first through free public/authorized historical routes.
- If Tier A is unavailable/blocked/incomplete, targeted Tier B/C recovery is authorized under the existing policy.
- Tier C needs two genuinely independent evidence chains for canonical use.
- Tier D may be diagnostic only and cannot become the canonical label panel.
- Total spend NT$0.
- No anti-bot/anti-DDoS bypass or unauthorized access.

Target precise TAIEX close evidence. Do not reopen broad 69-sensor source discovery.

Panel certification must include anchor agreement checks across early/mid/late history and material stress periods, deterministic normalization, date-count/duplicate checks, hash recording, and conservative available-at timing. Because a market close is an end-of-session observation, same-day close may be used only for labels/ex-post event definition; any feature use must obey next-decision availability. Future outcomes remain labels only.

## B. Resume JOB47 immediately after label-panel certification

Use the approved design and implementation plan:
- `DATA/Download/JOB47_TWG_PREDICTIVE_EARLY_RISK_DESIGN_20260913.md`
- `DATA/Download/JOB47_TWG_RED_LINE_IMPLEMENTATION_PLAN_20260913.md`

Preserve TW-G3 and `CODE/tw_g/engine.py` as immutable champion.

Execute:
- objective 10-15%, 15-20%, and >=20% non-overlapping drawdown-event registry;
- 5/20/60-day supervised labels;
- chronological expanding walk-forward, test years 2020-2025;
- incumbent RED evaluation;
- Challenger A tuned-rule RED;
- Challenger B pool-level Meta-G RED;
- per-event timing/protection;
- false-RED/opportunity-cost;
- ablation/event-exclusion/sensitivity;
- terminal champion-vs-challenger recommendation.

A and B are formal winner-eligible only if all their actual inputs satisfy the existing JOB47 PIT/available-at rules. A/B may consume the already-published canonical TW-G3 decision-time ledger/state fields; they may not reach into uncertified raw sensor values merely to improve fit.

## C. Challenger C policy — user decision resolved

Challenger C is `SENSITIVITY_ONLY` in this task.

Run, where technically practical:
1. `C5_STRICT`: the five fully `PIT_CERTIFIED` sensor slots identified by JOB47; and
2. `C34_PROVISIONAL`: the 34 observed/materialized slots, with the 29 `PIT_AMBER_EXPLICIT_GAP` slots explicitly flagged as provisional.

Rules:
- neither C5 nor C34 may win or trigger canonical RED recommendation in JOB48;
- C34 must be labeled `PROVISIONAL_SENSITIVITY_ONLY` everywhere;
- no amber slot may be silently relabeled certified;
- compare C5 vs C34 only to learn whether the amber feature set materially changes apparent predictive ceiling;
- do not let C block A/B completion.

## D. RED semantics and validation

Preserve original semantics:
- GREEN cap 1.00 normal
- YELLOW cap 0.80 early warning
- ORANGE cap 0.50 material de-risking
- RED cap 0.00 severe/systemic full-exit state

JOB48/JOB47 tunes only RED. Yellow/Orange/Recovery remain incumbent semantics.

Historical drawdown percentages are outcome severity labels, not RED trigger definitions.

Keep 2026 sealed. No Monster50/Rapid20 PnL, alpha, allocation, sizing, NAV, or Job2 information may enter G tuning.

## E. Terminal behavior

If canonical TAIEX close certification succeeds, do not stop for another user gate before executing all authorized A/B work and C sensitivity.

Terminal recommendation remains exactly one of:
- `CLEAR_ROBUST_WIN`
- `TRADEOFF_NOT_CLEAR_WINNER`
- `NO_CLEAR_WINNER`

A/B only are winner-eligible. C is evidence/sensitivity.

If the close panel still cannot be certified after exhausting all free authorized Tier A/B/C routes, terminal BLOCKED must record every attempted source family and exact reopen condition.

Do not canonically replace RED in this task. Any winner remains recommendation-only pending explicit user approval.
