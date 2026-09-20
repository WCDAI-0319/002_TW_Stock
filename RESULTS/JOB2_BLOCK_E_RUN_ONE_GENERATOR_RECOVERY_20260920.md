# Job2 Block E — Run One / archive generator recovery

Status: `SUPERSEDED_FOR_ALLOCATION__PARTIAL_NON_FORMAL_SIGNAL_STATE_RECOVERED__D72_BASE_ROUTE_UNAVAILABLE`

Basis: `RUN_ONE_ARCHIVE_GENERATOR_RECOVERY__AVAILABILITY_ONLY__NON_FORMAL__NOT_PIT_CERTIFICATION__NOT_PERFORMANCE__NOT_ALLOCATION_OR_PORTFOLIO_NAV`

## Scope and result

This is the authorized generator-reconstruction path, not a repeat of the
frozen-output lineage audit.  It reads the Run One/archive authorities and
their actual generators, then regenerates only D79-semantic state that is
deterministically evidenced for the frozen 2017--2025 Job1 identities.  It
does not alter Select, Entry, Profit, Exit, G composition `COMPOSITION_027`,
light-switch `LIGHT_SWITCH_015`, source/PIT truth, or any 2026 outcome.

The produced panel is
`DATA/derived/job2_block_e/d79_generator_recovery_20260920/d79_generator_recovered_signal_state.csv.gz`.
It has 515,088 frozen identities: 10,496 recovered, non-formal state rows and
504,592 deliberately unresolved rows.  No row has an exact reconstructed
`prior_closed_code_losses_60d`; consequently D79 M and Allocation/M remain
unevaluable and fail closed.

| recovered frozen lane / selection tier | D79 tier | strength | rows |
|---|---|---|---:|
| Monster50 / CORE | STRONG_IGNITION | strong | 3,292 |
| Monster50 / CORE | WEAK_IGNITION | weak | 159 |
| Monster50 / RADAR | STRONG_IGNITION | strong | 5,876 |
| Monster50 / RADAR | WEAK_IGNITION | weak | 286 |
| Rapid20 / CORE | STRONG_IGNITION | strong | 756 |
| Rapid20 / HIGH_PRECISION | WEAK_IGNITION | weak | 127 |

For the recovered Monster50 weak rows, the regenerated D73/D69 prior-entry
count is present on 445 rows and positive on 313.  It is not a substitute for
D72 closed-loss memory.  Rapid20 Radar has no D32 strength semantic and stays
unresolved.

## Recovered authority, formula, and availability semantics

The archived D79A/D79B authority points to the D73-S7-v2 accepted-trade
package; the actual scorer is
`CODE/n100_replay/gim_portfolio_governor_d79.py`.

`M` is exactly: repeat pressure (`prior_same_key_count_10d > 0` or
`prior_closed_code_losses_60d > 0`) = 0.35; Bridge/Reclaim = 0.90;
Strong tier or `entry_strength=strong` = 1.00; Addon = 0.75; Monster50 Weak =
0.65; Filler20 Weak = 0.55; otherwise 0.00.  Thus all four requested D79
fields are semantic inputs, not defaults.

The recovered D31 source is the retained D31/D36 2017--2025 candidate panel.
Its `decision_time_only=true` labels map `STRONG_*` to `STRONG_IGNITION` and
`WEAK_*` to `WEAK_IGNITION`.  These candidates are available only after that
signal-day close for T+1 use, and remain `PIT_UNVERIFIED` / non-formal.  The
Rapid20 source is the retained D32 selector-labelled stream.  Core maps only
when exact selector/date/code is present.  The frozen High selector
`W_V2.100_R0.750_D36_ON` is mapped to archived
`REFINE_W_V2.100_R0.750_D36_ON` only after verifying that *every* frozen High
identity is present in that archived stream; a unit test rejects a partial
alias.  Its availability is likewise signal close for T+1 and its status is
non-formal.

D73/D69's reproducible memory is a prior same `(code, lane, entry_tier)`
entry-date count over inclusive calendar distance 0--10, confined here to
Monster50 `WEAK_IGNITION`/`BALANCED_ADDON`.  It is computed strictly from
already entered recovered rows.  The resulting field is therefore a partial
generator reconstruction, not a permission to calculate M with the other
memory input absent.

## D72 generator route: executed and unavailable

The actual D72 generator first takes D63 trades through D71 preparation and
computes closed loss from the D65 base-route fields
`base_overlay_return` and `base_effective_exit_date`: only a previously closed
Monster50 weak/addon D65 loss, with effective exit strictly before the current
entry and within 60 calendar days, counts.  It cannot be derived from frozen
Job79 `realized_return` without changing the input contract and introducing a
different exit policy.

The archived D72 output was tested as an input proof, not merely dismissed for
non-join: it contains 1,547 rows (2018--2025), all with D72 prior-memory
fields and 1,540 non-null base-overlay returns, but has **zero** exact joins
to the 515,088 frozen `(signal_date, entry_date, code, lane)` identities.
More importantly, its required D63 source
`DATA/derived/D63_CONDITIONAL_FOLLOW_THROUGH/conditional_follow_through_trades_D63.csv`
is absent from the archive.  D65's generator explicitly requires that D63
path; D73 in turn consumes D65 G2 accepted trades.  Therefore an exact D72
regeneration cannot proceed from the frozen Job1 identities or from the
archived D72 output.  Filling missing closed-loss counts with zero would
silently change D79's repeat-pressure rule and is prohibited.

D74 (`DATA/RESEARCH_V2_FREEZE_D74.md`) and D75
(`DATA/V2_PERFORMANCE_RC1_D75.md`, `CODE/n100_replay/v2_performance_rc1_d75.py`)
are freeze/performance pins downstream of D73; neither supplies a live entry
generator or the missing D63 base data.

## Provenance and verification

The recovery implementation is
`CODE/research/recover_job2_block_e_d79_signal_state.py`; its focused tests
are `tests/test_job2_block_e_d79_generator_recovery.py`.

| archived authority / generator | SHA-256 |
|---|---|
| `DATA/GIM_PORTFOLIO_GOVERNOR_D79A.md` | `8c57a0b63a39864c2958a7453fc066946a21fefdde8ffd6ac4d6abd5307568b2` |
| `DATA/GIM_PORTFOLIO_GOVERNOR_D79B.md` | `555f1f379c84ee8075f14bd12b96493d010ab33c307ea54692c7d06ba515f4cc` |
| `CODE/n100_replay/gim_portfolio_governor_d79.py` | `5b9f1272a79ccde6deefa1f75c69d3c93a16cd231eabdc7bd365684364657109` |
| `DATA/SELECTION_ENTRY_LINEAGE_AUDIT_D93_3C.md` | `89bb548affba974664f342038c596defb58eddb2acb8ea7e08634bab11bc28d3` |
| `CODE/n100_replay/integrated_v2_stack_d73.py` | `61a259793e3cbdda2a18e29bddba3f7cf49693cfd0311a0cc33e469d9fae3093` |
| `CODE/n100_replay/company_loss_memory_exit_d72.py` | `19762b55ecdff5b787fc90ec519671ff8900d80042b1c2a946511cb31deea435` |

The generated summary records the frozen, D31, and Rapid source hashes:
`d79_generator_recovery_summary.json`.

## Historical gate consequence

This completes the requested Run One/archive generator recovery.  The later
D63/D65/D72 recovery found the preserved D63 source and re-executed its exact
D65-G2/D72 path; see
`RESULTS/JOB2_BLOCK_E_D63_D65_D72_RECONSTRUCTION_20260920.md`.  That stronger
test still has zero exact frozen identity joins.  The remaining
external/recoverable blocker is therefore a provenance-preserving D63
accepted-path generation (or fully equivalent D65-G2 base route) for the exact
frozen identities, not merely recovery of the old D63 CSV.  It blocks only a
future exact legacy-D79 diagnostic reconstruction. The active controller
subsequently clarified that D79 is not a canonical Allocation/M prerequisite;
the separate PIT-safe Allocation Candidate path is recorded in
`RESULTS/JOB2_BLOCK_E_PIT_SAFE_ALLOCATION_CANDIDATES_20260921.md`.
