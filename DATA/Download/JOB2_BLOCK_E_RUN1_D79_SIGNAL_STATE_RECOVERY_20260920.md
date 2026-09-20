status: AUTHORIZED_RESUME_DECISION
task_id: JOB2-ROADMAP-CONTINUATION-TRUST-DOCTRINE-RECONCILE-THROUGH-G-20260919
scope: SAME_RUNNING_ROADMAP_JOB
uses_2026_outcomes: false

# Job2 Block E — Run One / archive D79 signal-state recovery

User explicitly authorizes targeted read-only inspection of archived files and Run One packages to recover the exact decision-time D79 input semantics and generators.

Do NOT create a new task. Resume the same RUNNING ROADMAP_JOB.

## Objective
Reconstruct a date-level frozen Job1 signal-state panel carrying the exact D79 inputs:
- entry_tier
- entry_strength
- prior_same_key_count_10d
- prior_closed_code_losses_60d
with exact decision-time / available_at provenance.

## Targeted read order — no broad repo rescan
1. Current authority pointers in MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml and MODEL/JOB2_ENTRY_OWNERSHIP_CONTRACT.yaml.
2. Read-only Run One / archived sources, including the user-supplied 飆股.zip and retained legacy_sources, targeting exact historical paths/names:
   - DATA/GIM_PORTFOLIO_GOVERNOR_D79A.md
   - DATA/GIM_PORTFOLIO_GOVERNOR_D79B.md
   - CODE/n100_replay/gim_portfolio_governor_d79.py
   - DATA/SELECTION_ENTRY_LINEAGE_AUDIT_D93_3C.md
   - related D73/D74/D75 signal-state / memory-ledger artifacts referenced by those files.
3. Follow only exact pointers discovered from those authority files to the upstream Entry/signal generators that emit entry_tier and entry_strength.

Do not infer field semantics from names if exact generator code/contract is recoverable.

## Recovery rules

entry_tier / entry_strength:
- recover exact Run One definitions and generation timing;
- replay from frozen Job1 decision-time inputs only;
- preserve lane-specific semantics; do not map current retained ledger tier/selector labels unless exact equivalence is proven.

prior_same_key_count_10d:
- recover the exact definition of same_key from Run One code;
- reconstruct only from earlier decision-time signal records strictly available before the current decision;
- no future signal or completed outcome may enter.

prior_closed_code_losses_60d:
- recover exact Run One definition from code/contract;
- only trades whose close/exit was already known before the current decision may count;
- if loss state depends on realized return, require the trade to have fully closed and its outcome to be decision-time available before counting;
- never use a future close relative to the current decision date.

## Provenance / acceptance gate
For every recovered field, record:
- exact Run One source path;
- source hash / archive member identity where available;
- exact formula / state machine / key definition;
- observation_time, available_at, decision_time relation;
- deterministic replay implementation;
- reconciliation against any retained Run One output rows when available;
- unresolved semantic gaps as explicit NA/fail-closed, never guessed.

Required outputs:
- RESULTS/JOB2_BLOCK_E_D79_RUN1_RECOVERY_20260920.md
- DATA/derived/job2_block_e/d79_signal_state_reconstruction_20260920/ date-level panel + provenance/audit summary.

## Continue path
If the four fields are reconstructed with PIT-safe evidence, immediately continue:
Block E Allocation/M -> Block F Sizing -> Block G Portfolio/Execution/daily NAV -> true YEARLY_RESET AUM/NAV profit_sum -> final Stage-2 light-switch revalidation -> Job2 final package.

If some fields cannot be exactly recovered, exhaust all exact Run One pointers and deterministic reconstruction alternatives first. Only then may Block E remain INTERRUPTED, with field-by-field alternatives-exhausted evidence.

Preserve COMPOSITION_027, LIGHT_SWITCH_015, frozen Job1 identities, and sealed 2026.