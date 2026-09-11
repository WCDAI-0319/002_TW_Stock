# Roadmap

This file owns research sequence and gates only. It does not own current status, model formulas, source counts, workflow mechanics, or execution state.

## Research sequence

### Job 0 — Planning / Reboot Intake
Recover and classify Run One contracts/evidence, establish data/PIT meaning, and define Run Two architecture. No model optimization.

### Job 1 — Core Trade Model
Build source-generated `Universe -> Select -> Entry -> Profit -> Exit -> Independent Trade Ledger` with Monster50 primary and Rapid20 retained as challenger. Required source/PIT gates must pass before formal downstream use. Frozen G may be consumed only under its canonical model contracts; Job 1 does not own portfolio allocation/sizing/NAV.

Gate: source/PIT prerequisites pass, research comparison is complete, and the user selects the Job 1 result.

### Job 2 — Portfolio / Market Safety / Allocation / Sizing
May start only after explicit user approval and a selected Job 1 freeze. Owns portfolio exposure, allocation, sizing, add/reduce, compounding, and NAV.

Gate: user selection after validated 2017-2025 evaluation.

### Job 3 — 0050 Relative Attribution + Integrated Repair
3A diagnoses Strategy vs 0050 without repair. 3B may apply interaction-driven multi-module repair after attribution.

Gate: user selection of an integrated baseline.

### Job 4 — G-Conditioned Recursive Block Optimization
Optimize the integrated stack block-by-block with G as conditioning state, not an optimization target. Each serious finalist requires validation and user selection.

### Job 5 — 2026 Sealed Forward Check
Open the sealed 2026 holdout once, using the frozen Job 4 final. Do not refit Jobs 1-4 after observing the forward result.

## Permanent gates

- Run One is read-only.
- Development/research uses 2017-2025 unless a contract explicitly states a narrower PIT-valid interval.
- 2026 remains sealed until Job 5.
- PIT/source failures fail closed; downstream performance never reconstructs missing source/taxonomy truth.
- Job 2 cannot begin without explicit user approval.
- Current work and blockers are read only from `CENTRAL/CURRENT_STATUS.md`.

Control-plane transaction labels such as `Job37` are not research-roadmap Jobs. Governance and maintenance work use descriptive task IDs rather than consuming research Job numbers.