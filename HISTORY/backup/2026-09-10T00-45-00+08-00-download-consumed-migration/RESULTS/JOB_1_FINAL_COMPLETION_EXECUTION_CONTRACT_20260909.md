# Job 1 Final Completion Execution Contract

Status: `AUTHORIZED_BY_USER__READY`

## Purpose

Complete the remaining **Job 1 - Core Trade Model** work and stop at the Job 1 user gate. This task may complete Job 1 only if the evidence supports a valid freeze. It must **not** force a freeze through unresolved source/PIT blockers.

This task starts only after the parameter handoff gate:

`JOB_1_FINAL_PARAMETER_HANDOFF_SELF_CHECKED_AND_PUSHED__AWAITING_CENTRAL_REVERIFICATION`

Central has independently re-verified the parameter handoff as sufficient for Job 1 execution.

## Governing authority

Read in this order:

1. `CENTRAL/ROADMAP.md`
2. `HANDOFF.md`
3. `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml`
4. `DATA/Download/Run1_Final_Handoff_20260909/JOB1_DATA_DEPENDENCY_MANIFEST.md`
5. `RESULTS/JOB_1_FINAL_PARAMETER_HANDOFF_SELF_CHECK_20260909.md`
6. `CENTRAL/CURRENT_STATUS.md`
7. only the exact implementation/source files named by the operational spec and dependency manifest

Run One is read only. Do not broadly rescan Run One.

## Hard boundaries

- Development/validation period: **2017-2025 only**.
- **2026 remains sealed.**
- No Job 2 work: no portfolio compounding, no daily NAV optimization, no TW-G/G portfolio sizing optimization, no M sizing optimization, no Job 2 market-safety tuning.
- G/TW-G, Crash/M10 and M may be used only where Job 1 requires contract compatibility checks; do not optimize them.
- Do not start from accepted-trade tables as the source of truth. Job 1 must use source-generated `Universe -> Select -> Entry -> Profit -> Exit -> Independent Trade Ledger` semantics.
- Do not silently replace Monster50 D31 industry semantics with current/static industry labels or an industry-free model.
- Do not promote historical outcome-selected D31/D36 or D32/D36 thresholds as forward-valid merely because they replay well.
- Do not use D73/D74/D75 or other regression/freeze artifacts as live source truth.
- No year-specific rescue rules.
- No hidden use of future PnL/NAV/MFE/MAE/first-hit/future return as decision inputs.

## Current hard blocker that must be handled explicitly

Monster50 is the primary/core Job 1 lane. The current D31-style incumbent requires dated historical industry membership to compute `industry_rs20` and `stock_vs_ind20`. Run One closure previously found the complete 2017-2025 interval source unrecoverable from Run One, and current/static backfill is forbidden.

Therefore:

- If an approved dated-industry PIT source is still unavailable, **do not claim Monster50 is freeze-ready**.
- Do not autonomously create/promote an industry-free Monster50 challenger; that requires explicit user authorization.
- In that case, finish Job 1 as a **blocked final decision package**, not as a false freeze.

Rapid20 remains secondary/challenger. Its D93-8 prior-year generated scanner and D46 family may be validated only to the degree source/PIT certification permits. If formal source certification remains unresolved, mark it explicitly and do not overstate freeze readiness.

## Required execution sequence

### Phase A - Preflight / authority reconciliation

1. Confirm the operational spec contains exact Monster50, Rapid20, Crash/M10 compatibility, M/I boundaries and TW-G boundaries.
2. Confirm no stale parameter gap remains from the completed handoff.
3. Confirm source/PIT blockers separately from parameter completeness.
4. Reconcile stale status documents if their text still predates the completed parameter handoff. Do not rewrite historical conclusions; update only current authority/status.

Output/update:

`RESULTS/JOB_1_FINAL_COMPLETION_PREFLIGHT_20260909.md`

Required outcome:

- `PASS_READY_FOR_JOB1_EXECUTION`, or
- `FAIL_PARAMETER_OR_AUTHORITY_GAP`

If FAIL, stop. Do not continue model work.

### Phase B - Monster50 final Job 1 closure

Use the current Monster50 objective and recovered priors without reviving D20 legacy taxonomy/multiplier semantics.

Required checks:

1. Verify whether the exact current Monster50 source-generated path can be executed outcome-safely with approved 2017-2025 inputs.
2. If dated industry intervals remain missing, prove the exact blocker and stop the Monster50 lane at `SOURCE_BLOCKED`.
3. If a valid approved source exists, execute progressive validation:
   - Stage A: cheap sanity/PIT/coarse KPI/sample checks.
   - Stage B: yearly/downside/concentration/neighborhood/stability/interactions.
   - Stage C: walk-forward/LOO/rolling/neighborhood/regime validation.
4. Preserve D42/D44/D69/D72 as priors unless evidence justifies a challenger under the existing replacement rule `CLEAR_ROBUST_WIN`.
5. No new industry-free challenger without explicit user authorization.

Required output:

`RESULTS/JOB_1_MONSTER50_FINAL_CLOSURE_20260909.md`

Status must be one of:

- `MONSTER50_FREEZE_CANDIDATE`
- `MONSTER50_SOURCE_BLOCKED__USER_DECISION_REQUIRED`
- `MONSTER50_VALIDATION_FAILED__USER_DECISION_REQUIRED`

### Phase C - Rapid20 final Job 1 closure

Rapid20 is preserved; do not reject it because a weak Fast baseline underperforms.

Use current authority:

`D93-8 generated scanner -> D32/D36 strong prior -> D46 family`, with D58/D62/D63/D64 retained only at their documented historical/diagnostic status unless a forward-valid challenger is explicitly demonstrated.

Required checks:

1. Reconfirm prior-year threshold generation and 60-session CA quarantine.
2. Validate source/PIT status before claiming formal results.
3. Evaluate current approved candidate family using progressive validation A/B/C where source status permits.
4. Compare at minimum trade density, avg/median return per trade, profit factor, downside tail, yearly stability, concentration, and execution feasibility.
5. Do not optimize against 2026.
6. Do not force Rapid20 to replace Monster50 merely because Monster50 is source-blocked.

Required output:

`RESULTS/JOB_1_RAPID20_FINAL_CLOSURE_20260909.md`

Status must be one of:

- `RAPID20_FREEZE_CANDIDATE`
- `RAPID20_RESEARCH_CANDIDATE_ONLY`
- `RAPID20_SOURCE_BLOCKED`
- `RAPID20_VALIDATION_FAILED`

### Phase D - Integrated Job 1 conclusion

Create/update:

`RESULTS/JOB_1_FINAL_CONCLUSION_PACKAGE_20260909.md`

It must contain:

- exact recommended Job 1 final state
- Monster50 result and blocker/source status
- Rapid20 result and role
- exact frozen or non-frozen parameter owners
- PIT/source status
- KPI table only where formally supported
- robustness and downside summary
- unresolved user decisions
- exact implication for Job 2 eligibility

Do not begin Job 2.

#### Allowed final states

**A. Full Job 1 freeze possible**

Only if the primary/core model has an outcome-safe source-generated path and passes required validation:

`JOB_1_CORE_TRADE_MODEL_FREEZE_CANDIDATE__AWAITING_USER_DECISION`

**B. Job 1 cannot be honestly frozen**

If Monster50 primary remains source-blocked and no user-authorized challenger replaces it:

`JOB_1_PRIMARY_SOURCE_BLOCKED__AWAITING_USER_DECISION`

**C. Validation failure**

`JOB_1_VALIDATION_FAILED__AWAITING_USER_DECISION`

Never convert B/C into A by assumption.

## Mandatory Codex self-check before check and push

After all Job 1 work is finished, stop implementation and create:

`RESULTS/JOB_1_FINAL_COMPLETION_SELF_CHECK_20260909.md`

Perform a fresh-operator reread of the final Job 1 artifacts. The self-check must explicitly answer PASS/FAIL for:

1. Was Job 1 source-generated rather than accepted-trade-driven?
2. Are Monster50 parameters and source status separated correctly?
3. Was missing dated industry history handled fail-closed with no static/current backfill?
4. Was no industry-free Monster50 challenger silently introduced?
5. Are Rapid20 formulas/thresholds/source status exact and not overstated?
6. Were D58/D62/D63/D64 and D73/D74/D75 kept at correct authority levels?
7. Was 2026 untouched?
8. Was no Job 2 optimization/work performed?
9. Are every reported KPI and freeze claim supported by the actual source/PIT status?
10. Does the final state match the evidence rather than the desired outcome?
11. Are CURRENT_STATUS/HANDOFF/ROADMAP transitions consistent?
12. Can a fresh operator state exactly why Job 1 is freeze-ready or blocked without rescanning Run One?

Self-check success marker:

`SELF_CHECK_PASS__JOB1_FINAL_STATE_EVIDENCE_CONSISTENT`

If any critical item fails, fix the Job 1 artifacts and re-run the self-check. If it cannot be fixed without a user decision/source, finish fail-closed and do not claim completion.

## Check and push

Only after the self-check passes:

1. execute repository `check and push` under current HANDOFF/governance;
2. update `CENTRAL/CODEX_JOB_STATE.md` to the evidence-supported final Job 1 state;
3. stop.

## Completion output

Return only the evidence-supported state plus concise blocker/decision if needed.

No Job 2.
