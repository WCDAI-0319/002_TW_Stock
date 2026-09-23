# Job3 Third Revision — Run One Full Recovery and Validation

status: USER_AUTHORIZED_MANDATORY_RECOVERY_AND_VALIDATION
task_id: JOB3-THIRD-REVISION-COUNTERFACTUAL-IDENTIFICATION-20260922
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

## User intent

The prior Run One transfer block is NOT complete merely because R1/R4/R5/R6 were blocked or fail-closed.

The user explicitly requires:
- mechanisms historically effective in Run One must be genuinely tested on the current model;
- if current carrier fields are missing, recover the source/state;
- if exact historical state is not directly present, rebuild it from decision-time data;
- if a current frozen implementation prevents observation/execution, run a bounded diagnostic interaction to determine whether the mechanism itself is valid and what current layer suppresses it;
- do not stop at missing state or not executable until recovery paths are actually exhausted.

This remains research-only. No 2026 outcomes. No hindsight live feature.

## Known existing recovery sources — read these first

These already exist in the repo and MUST be consumed before declaring R4/R5 unrecoverable:

1. MODEL/RUN1_FINAL_SELF_CONTAINED_SPEC.yaml
   - preserved STRONG/WEAK semantics and exact D69/D72 contracts.
2. RESULTS/RUN1_FINAL_AUTHORITY_RESOLUTION_DETAIL_20260909.md
   - exact D69/D72 scope and behavior.
3. RESULTS/JOB2_BLOCK_E_D63_D65_D72_RECONSTRUCTION_20260920.md
   - D63 -> D65-G2 -> D72 reconstruction already exists and matched archived D72 rows exactly.
4. DATA/derived/job2_block_e/d63_d65_d72_reconstruction_20260920/
   - reconstructed D65/D72 materialization and hashes.
5. HISTORY/backup/2026-09-10T00-45-00+08-00-download-consumed-migration/DATA/Download/Run1_Final_Handoff_20260909/low_growth_exclusion_minimized_rules_D35.csv
   - preserved minimized D35/D36 exclusion clauses.
6. Targeted Run One backup / commit-history recovery is allowed for missing current-layer parameters only.

## Mandatory recovery rule

A block may be classified FINAL_UNRECOVERABLE only after a durable recovery matrix documents:
- exact missing field/state;
- every repo / backup / commit-history source checked;
- whether the state can be regenerated from decision-time inputs;
- whether a semantic-equivalent current reconstruction is possible;
- why each remaining route is invalid;
- what evidence would be needed to unblock.

Current frozen carrier lacks a column is NOT sufficient.

## R1 — D56 targeted coverage: validate the mechanism, not only OBS10 compatibility

Current finding:
- 16 restored 2019 identities / 9 codes including 5259 exist;
- 0/16 pass frozen OBS10;
- therefore current frozen production compatibility is zero.

This does NOT finish mechanism validation.

Required R1 work:

R1-A. Execution-feasibility profile
For the exact same 16 restored identities, test only decision-time execution availability under:
- no liquidity filter diagnostic;
- OBS5;
- OBS10 frozen baseline;
- OBS20 diagnostic.
Do not tune on outcome.

R1-B. Fixed-exit/stateful NAV where executable
Use fixed D46 family / next-open semantics and current G/portfolio engine.
Report 2019 contribution under each execution context.

R1-C. Interaction conclusion
Classify one of:
1. NO_ALPHA — restored identities do not help even when executable;
2. LIQUIDITY_SUPPRESSED_ALPHA — mechanism helps outside OBS10 but current liquidity rule suppresses it;
3. CURRENT_COMPATIBLE — mechanism helps and remains compatible with OBS10;
4. EXECUTION_UNSAFE — source/execution evidence is not credible enough.

If LIQUIDITY_SUPPRESSED_ALPHA is found, Job3 is authorized to test a bounded, year-agnostic R1 x liquidity interaction rather than stopping at OBS10.

## R4 — D69 repeated weak/addon permission: reconstruct the actual state

The previous RADAR proxy is rejected as an invalid mapping. Do NOT use all Monster50/RADAR as WEAK_IGNITION.

Required recovery sequence:

R4-A. Recover exact Run One state generator inputs
- targeted search for the missing M50D23-0006 weak-ignition final clause;
- targeted search for BALANCED_ADDON construction / event semantics;
- use Run One backup / commit history / preserved handoff only;
- append recovered exact parameters to the self-contained spec or linked durable recovery appendix.

R4-B. Reconstruct current decision-time state
For current Monster50 identities, produce a state ledger with:
- STRONG_IGNITION;
- WEAK_IGNITION;
- BALANCED_ADDON;
- OTHER / UNMAPPED.

Use current decision-time features only. No realized return, MFE, future winner, year flag, or accepted-path membership may define the state.

R4-C. Validate mapping
Report coverage by year, provenance, overlap with current Radar/Core, state counts, unmapped fraction, and sensitivity if one historical clause remains unrecoverable.

R4-D. Stateful D69 test
Apply the historical bounded semantics:
- WEAK: block after 3 prior same-code weak entries inside the recovered 10-day/session convention;
- ADDON: block after 2 prior same-code addon entries;
- STRONG: excluded.

Then run problem-year NAV and full-period side effects for any survivor.

## R5 — D72 weak-repeat proof tightening: reconstruct and test

R5 depends on the recovered R4 state ledger, but D72 historical reconstruction already exists in Job2 evidence.

Required work:
- reuse exact D72 semantics: entry allowed; weak repeat can tighten D5 -> D3; addon remains D5; strong excluded;
- map onto current identities via recovered R4 state ledger;
- rebuild proof checks using observable D1/D3/D5 and next-observable-open execution;
- run stateful NAV for baseline, repeated-WEAK D3 tightening, ADDON D5 control, STRONG untouched.

Primary target: 2025. Controls: 2019 and 2024.

R5 may not be declared blocked merely because the frozen carrier originally lacked a weak/addon column.

## R6 — integrated D73/D74 analogue: must be tested after recovery

R6 is not allowed to close as R3-only until R4/R5 recovery is exhausted.

Required integrated candidates:
1. R3 only;
2. R3 + R4;
3. R3 + R5;
4. R3 + R4 + R5;
5. optional strength-aware capital routing only if earlier evidence supports it.

Use current frozen Select and current G/Crash outer control. This is a current-model analogue, not a claim that historical D73 accepted trades are deployable truth.

## Required robustness

For every survivor:
- 2017-2025 unchanged live rule;
- YEARLY_RESET NAV;
- formal 0050 comparison;
- MDD;
- turnover;
- concentration;
- utilization / idle cash;
- forced exits / locked exposure;
- parameter-neighbourhood stability;
- focal-year exclusion / leave-one-year-out where meaningful;
- no one-code / one-cluster dominance.

## Final completion requirement

Job3 may not terminalize until:
- R1 has a mechanism-level execution-context verdict;
- R4 has a genuine reconstructed stateful NAV result OR a fully exhausted recovery matrix;
- R5 has a genuine reconstructed stateful NAV result OR a fully exhausted recovery matrix dependent on R4;
- R6 has been tested with all recoverable survivors;
- R2/R3 results remain included;
- the final Run One transfer matrix distinguishes historical mechanism / recovered current state / executable current test / problem-year effect / full-period side effect / disposition.

Required updated report:
RESULTS/JOB3_THIRD_REVISION_RUN1_TRANSFER_VALIDATION_20260923.md

Do not stop between recovery and validation steps merely because one subpath is blocked. Persist and continue to the next recovery route.

Do not read 2026.