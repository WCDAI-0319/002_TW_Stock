# Job 0 Architecture Recommendation Draft

Status: DRAFT

## Recommendation

Use a source-first Run Two architecture with Rapid20 as the first rebuilt generated lane, M10 as a repaired crash-state strong prior, G/TW-G as a required source/PIT/freeze workstream, and Monster50 as historical/behavioral prior until its source/taxonomy chain is repaired or explicitly replaced.

This recommendation prioritizes realizable return while avoiding Run One accepted-path, non-PIT, patch-on-patch, and historical implementation debt.

## Proposed Main Architecture

```text
Source/PIT certified data
-> Universe
-> Lane generators
   -> Rapid20 generated source lane
   -> Monster50 historical/behavioral prior, inactive for forward use until repaired
-> Entry
-> Profit
-> Exit
-> Independent trade ledger
-> Market Safety / G
-> Crash State / M10
-> Crash Permission
-> Allocation / M
-> Information / I = 1.00
-> Sizing
-> Execution / NAV / evaluation
```

## Recommended Job 1 Starting Point

Job 1 should begin from Rapid20 generated-source reconstruction and the preserved Entry/Profit/Exit contracts, not from accepted trades.

Monster50 should not be a forward lane at Job 1 start unless the user explicitly opens a separate source/taxonomy repair or replacement-definition task.

## Recommended Job 2 Starting Point

Use M10 as a strong-prior generated crash-state contract after Run Two source/PIT guard checks.

Do not formalize G until TW-G source/PIT/freeze gaps are addressed. Until then, G can be planned as a required workstream and diagnostic comparison, not a certified exposure governor.

## Alternatives

### Alternative A - Rapid20-First Mainline

Status: Recommended.

Pros:

- strongest repaired generated source evidence
- least dependence on contaminated historical taxonomy
- cleanest route to source-first Job 1

Cons:

- may miss Monster50-style fundamental winners until that source chain is repaired
- requires careful Rapid20 threshold/source guard tests

### Alternative B - Parallel Rapid20 + Monster50 Repair

Status: Not recommended as immediate mainline.

Pros:

- preserves potential Monster50 upside earlier
- directly attacks a known high-value lane

Cons:

- violates the mainline simplicity goal unless explicitly approved
- Monster50 has high source/taxonomy/multiplier/corporate-action blockers
- risks spending Job 1 on source repair rather than core generated trade model

### Alternative C - G/TW-G First

Status: Not recommended as immediate Job 1 start.

Pros:

- addresses major portfolio survival/risk state early
- useful before Job 2

Cons:

- Job 1 is supposed to build core trade model before portfolio/G optimization
- G remains source/PIT/freeze blocked
- may delay establishing a clean generated trade ledger

## Required User Decisions For Job 0 Conclusion

1. Confirm Rapid20-first as the recommended Job 1 starting lane.
2. Decide whether Monster50 source/taxonomy repair is deferred, parallel only by explicit approval, or promoted before Job 1.
3. Decide whether G/TW-G source/PIT/freeze workstream begins before Job 2 or only after Job 1 trade model freeze.
4. Decide whether to patch/import the first local skills: `backup`, `rule_audit`, `workspace-hygiene`, and `data`.

## Draft Status

This is not the final Job 0 conclusion package. Remaining Job 0 work:

- complete Data Meaningfulness Audit details where needed
- complete Skill Inheritance Audit recommendation
- finalize architecture comparison
- produce `JOB_0_AWAITING_USER_DECISION`
