# Job2 Block E — Allocation/M frozen-input lineage gate

Status: `SUPERSEDED__D79_DIAGNOSTIC_NOT_CANONICAL_ALLOCATION_PREREQUISITE`

Basis: `FROZEN_JOB1_IDENTITY_LINEAGE_AUDIT__D79_INPUT_FEASIBILITY__NOT_ALLOCATION_OR_PORTFOLIO_NAV`

## Completed exact-lineage audit

The deterministic audit is implemented in
`CODE/research/audit_job2_block_e_d79_lineage.py`; its outputs are in
`DATA/derived/job2_block_e/d79_frozen_lineage_audit_20260920/`.  It compares
only 2017-2025 frozen Job1 identities with the retained Job79 source and the
archived D73 accepted-trade evidence.  It does not calculate allocation, NAV,
or any performance result, and it does not use 2026.

| check | result |
|---|---:|
| frozen retained-policy rows / identities | 515,088 / 515,088 |
| exact Job79 `entry_tier` identity joins | 515,088 |
| joined Job79 labels with a D79 scoring semantic | 0 |
| exact D73 accepted-label identity joins | 0 |
| resolved D79 decision-time inputs | 0 / 4 |

Job79 has only `MONSTER50_RADAR`, `MONSTER50_CORE`, `RAPID20_RADAR`,
`RAPID20_CORE`, and `RAPID20_HIGH_PRECISION`.  These are frozen selection-tier
labels, not any D79 `STRONG`, `WEAK`, `ADDON`, `BRIDGE`, or `RECLAIM` class, so
they cannot be relabelled without changing the M formula's input semantics.
`entry_strength`, `prior_same_key_count_10d`, and
`prior_closed_code_losses_60d` are absent from the frozen/Job79 lineage.

The archived D73 schedule carries the four labels, but has zero exact overlap
with the frozen Job1 date/code/entry-date/lane identity.  Its own lineage audit
also marks those labels and memory state `NON_PIT_DIAGNOSTIC_ONLY`.  It remains
evidence/detail only and is not a substitute source.

Source hashes are retained in `d79_lineage_summary.json`:

- frozen Job1 retained-policy ledger: `49374de2d1e51a61d0e49e6ff09cb0f130ec1d50a621959d33b0208e38b0f6b2`
- Job79 independent ledger: `1a4ad4dc4b4fdd026684b3df8d6a992bee9a15040ea66b306679421a46e8459b`
- D73 accepted ledger (evidence only): `f4213f15d31fc8dc6150c668e3b5f94d5ef155a198a874250ac3e7393be982a7`

## Targeted Run One/archive generator recovery

The authorized generator path has now been executed and is recorded in
`RESULTS/JOB2_BLOCK_E_RUN_ONE_GENERATOR_RECOVERY_20260920.md`.  It recovers
10,496 non-formal D31/D32 state rows from actual generators and proves the
D72/D65/D63 dependency route.  It does not make D79 evaluable: all
`prior_closed_code_losses_60d` remain unknown for frozen identities.  The
later D63 recovery and exact D65-G2/D72 regeneration did recover the old D63
source, but its 221 base identities still have zero exact frozen identity
joins; see `RESULTS/JOB2_BLOCK_E_D63_D65_D72_RECONSTRUCTION_20260920.md`.

## Supersession

The active Block E controller corrects the original premise: D79 is an
implemented non-canonical diagnostic, not a mandatory Allocation/M formula.
The completed D79 lineage/reconstruction work remains valid diagnostic
evidence, but no longer blocks new PIT-safe Allocation Candidates.  The
selected Candidate and replacement evidence are in
`RESULTS/JOB2_BLOCK_E_PIT_SAFE_ALLOCATION_CANDIDATES_20260921.md`.

## Historical gate consequence

The D79 formula is available but not evaluable over the frozen Job1 identities.
Defaulting missing fields to zero, inferring Strong/Weak/Addon from
RADAR/CORE, deriving closed-loss pressure from subsequently completed trades,
or grafting D73 labels would respectively alter the formula or introduce
look-ahead/lineage substitution.

The precise unblocker remains relevant only if a future task elects to evaluate
the legacy D79 diagnostic over exact frozen identities. It is not an
Allocation/M, Sizing, Portfolio/NAV, or YEARLY_RESET prerequisite.
