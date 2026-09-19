# Job2 P5/P7 redesign availability simulation

Evidence class: `AVAILABILITY_ONLY / NON_FORMAL / NOT_PIT_CERTIFICATION / NOT_PERFORMANCE`.

`availability_coverage.csv` takes P1-P4/P6 coverage unchanged from the
current 2,194-row daily research ledger. It substitutes only P5R.1 coverage
of 0.4 from 2017-02-10 and P7R.1 coverage of 0.4 for the pre-existing official
TWSE margin interval 2018-04-24 through 2024-07-11. The unchanged JOB2A4
readiness evaluator produces the three `candidate_b_*` files.

`source_repeatability_manifest.json` records raw and normalized hashes for
the two repeated official-source probes. It is provenance for source-chain
research only; it does not promote trust.

This directory is a feasibility simulation. It contains no risk values, G
state, formal source promotion, DATA trust change, performance input, or
formal ledger. See
`RESULTS/JOB2_P5P7_POOL_REDESIGN_CANDIDATE_AND_AVAILABILITY_MATRIX_20260919.md`
for candidate definitions and limitations.
