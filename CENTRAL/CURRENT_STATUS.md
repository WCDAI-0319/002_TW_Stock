# Current Status

mainline_status: `JOB4_TARGET_WEIGHT_SEMANTIC_REPAIR_ACTIVE__PRIOR_FINALIST_NOT_FROZEN__2026_SEALED`
governance_status: `JOB4_PORTFOLIO_SEMANTIC_MISMATCH_UNDER_REPAIR`
job_status: `JOB4_TARGET_WEIGHT_SEMANTIC_AUDIT_AND_REPAIR__ACTIVE__JOB5_NOT_STARTED`

## Operative truth

- User clarified the canonical portfolio rule: current NAV X -> G determines total target exposure G×X -> all currently valid stocks compete by normalized decision-time I×M -> each code is rebalanced toward its target; existing holdings do not retain capital merely because they already occupy G capacity.
- Current Block G implementation is not semantically equivalent: it reduces existing positions only for aggregate G-cap excess and funds new entries from residual capacity; allocation fractions apply within the new-entry cohort rather than the complete active target cohort.
- Job2 Blocks E/F explicitly deferred cash/overlap/rebalancing to Block G. Their proxy tests did not validate executable full-portfolio rebalance semantics. Run1 independent-trade accounting also could not validate this invariant.
- Therefore the prior Job4 finalist remains research evidence but is NOT Frozen. Leader-autopsy/funding conclusions that depend on the residual-capacity engine are deferred until the corrected baseline replay.
- Active task: `JOB4-TARGET-WEIGHT-SEMANTIC-REPAIR-20260926`.
- This task changes only portfolio rebalance semantics for the clean replay; upstream Select/Entry/Profit/Exit/G remain fixed. Smarter discretionary add/reduce priority logic is explicitly the NEXT stage, not mixed into this baseline.
- 2026 remains sealed. Job5/Job6 are not authorized.

## Next Gate

`JOB4TARGETWEIGHT`: reconstruct exact I/M authority, implement/test the full-cohort target-weight engine, replay 2017-2025, redo 2019/2024/2025 leader exposure attribution, classify prior conclusions, and inventory data for the next add/reduce algorithm.
