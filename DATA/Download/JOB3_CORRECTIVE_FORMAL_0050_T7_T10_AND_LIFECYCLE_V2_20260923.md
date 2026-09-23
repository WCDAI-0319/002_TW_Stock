# Job3 Corrective — formal 0050, T7-T10 completion, lifecycle v2 repair

status: USER_AUTHORIZED_CORRECTIVE_EXECUTION
mainline_job: JOB3
uses_2026_outcomes: false
execution_scope: ROADMAP_JOB

## Why this corrective job exists

The prior terminalization at main 11a151c65c28541a4c870d1dd9c84c6505ca6be2
and lifecycle follow-up aea634da4b694dc2d285c695775888cad61575bd are
durable historical evidence, but the terminal conclusion is substantively
incomplete for the active Job3 contract.

Two defects must be corrected before Job3 can be considered complete:

1. The final package states that formal 0050 Total Return is unavailable.
   This is factually inconsistent with the existing authoritative benchmark:
   - RESULTS/JOB3_REVISION_0050_TOTAL_RETURN_RECONCILIATION_20260921.md
   - DATA/derived/job3_revision/0050_total_return_20260921/
   - status: FORMAL_SOURCE_BACKED_0050_TOTAL_RETURN_RECONSTRUCTION_COMPLETE

2. The active Job3 contract requires T7-T10 when multiple causal targets
   survive. I quality weighting and Allocation-034 both survived T6, but no
   genuine integrated repair-path/full-stack/adversarial sequence was executed
   before T11 terminalization.

A third governance defect must be repaired:
- Hotfix v2 established that durable executor state cannot prove liveness.
- aea634d reintroduced CONTINUE -> ACTIVE while simultaneously writing a
  detached/no-response-hook note. This is contradictory and must be restored
  to fail-conservative detached semantics.

Do not inspect 2026.

## Authority / incremental read

Read only:
1. README.md
2. CENTRAL/CURRENT_STATUS.md
3. CENTRAL/ACTIVE_JOB_CONTRACT.json
4. RESULTS/JOB3_THIRD_REVISION_FINAL_DECISION_PACKAGE_20260922.md
5. RESULTS/JOB3_THIRD_REVISION_CAUSAL_IDENTIFICATION_MATRIX_20260922.md
6. RESULTS/JOB3_THIRD_REVISION_I_COUNTERFACTUAL_20260922.md
7. RESULTS/JOB3_THIRD_REVISION_ALLOCATION_SIZING_COUNTERFACTUAL_20260922.md
8. RESULTS/JOB3_REVISION_0050_TOTAL_RETURN_RECONCILIATION_20260921.md
9. DATA/derived/job3_revision/0050_total_return_20260921/0050_total_return_yearly_reset_2017_2025.csv
10. exact I / Allocation / frozen baseline NAV inputs and engine pointers needed below
11. lifecycle hotfix history and exact tests/tools needed to repair detached semantics
No broad repo rescan.

## C0 — correct terminal premise first

Amend the current Job3 terminal interpretation:
- formal 0050 Total Return IS available and source-backed;
- prior statement that it is unavailable is superseded;
- prior COMPLETE dispatch remains historical transaction evidence but is not
  sufficient evidence that the active Job3 research contract was substantively
  closed.

Do not delete or rewrite historical commits. Add corrective successor evidence.

## C1 — restore executor Hotfix v2 semantics

Required durable semantics:
- RUNNING is the durable Job lock.
- durable executor_status is NOT proof of current executor liveness.
- CONTINUE from PENDING or INTERRUPTED must persist INTERRUPTED, with current
  main checkpoint and detached/no-response-hook note.
- PENDING represents a genuine user-decision wait and must be reachable from
  the detached RUNNING state when the current control flow reaches a real
  user-decision boundary; do not require a fictitious durable ACTIVE state.
- INTERRUPT remains INTERRUPTED.
- no fake heartbeat/background service.

Update:
- tools/set_executor_status.ps1
- tests/test_dispatch_payload_limits.py
- tools/test_executor_lifecycle.ps1
- any exact lifecycle tests required by governance

Required regression:
PENDING -> CONTINUE persists detached INTERRUPTED;
INTERRUPTED -> PENDING is permitted only with exact reason;
CONTINUE never leaves durable ACTIVE after the caller returns.

## C2 — establish formal 0050 gate

Use the existing source-backed series as the canonical Job3 comparator:
DATA/derived/job3_revision/0050_total_return_20260921/0050_total_return_yearly_reset_2017_2025.csv

No fresh benchmark reconstruction unless an integrity check fails.
Verify hashes/provenance and exact yearly-reset accounting.

For every repair finalist, report:
- strategy return / year-end value 2017-2025;
- 0050 total return / year-end value;
- annual excess;
- mean year-end value;
- profit-sum;
- mean/worst MDD;
- years under 0050;
- 2022 downside-protection behavior.

## C3 — T7: form genuine repair paths

Because TWO causal targets survived T6, test at least two distinct repair paths.
Required minimum set:

PATH A — I quality weighting only
- use continuous decision-time revenue-quality weighting.
- I 1.25/0.75 is the default center because it is already supported.
- 1.10/0.90 and 1.40/0.60 are neighbourhood/sensitivity points, not distinct paths.

PATH B — Allocation-034 only
- preserve all non-allocation modules exactly.

PATH C — I x Allocation-034 integrated
- apply both supported mechanisms simultaneously.
- same live rule all years.
- preserve frozen Select, Entry/Exit, G, liquidity, sizing, execution unless
  the integration mechanically requires only the already-authorized I/M score
  composition.

Do NOT include D62-F3 as a promotion path; retain it as causal evidence because
its immediate F2 neighbour is negative and turnover/MDD cost is material.

For each path state:
root cause, exact observable logic, changed modules, PIT risk, overfit risk,
expected mechanism, falsification condition.

## C4 — T8: bounded implementation / tuning

Run only bounded, hypothesis-driven local sensitivity:
- I: 1.10/0.90, 1.25/0.75, 1.40/0.60 around the supported monotonic family.
- Allocation: incumbent and Allocation-034; Allocation-033 is an adjacent
  sensitivity/control.
- Integrated path: cross the supported I neighbourhood with Allocation-034
  only; do not explode the grid.

No future labels, no year flags, no 2026.
No G-state-conditioned downstream specialization.

Persist exact manifests and parameter provenance.

## C5 — T9: full-stack 2017-2025 formal 0050 validation

For each finalist and the frozen control, run identical YEARLY_RESET stateful NAV.

Required metrics:
- annual return / year-end wealth;
- formal 0050 annual return and excess;
- profit_sum and mean year-end;
- annual and aggregate MDD;
- utilization / idle cash;
- turnover;
- concentration;
- forced-exit / locked exposure;
- lane/tier contribution where applicable;
- PIT/source status;
- ablation: I marginal, Allocation marginal, interaction residual;
- years under 0050 and diagnosed reason.

Selection rule:
0050 outperformance is a floor, not an endpoint.
Do not force every year to beat 0050 through overfit.
A new baseline requires material robust benefit after downside/execution/complexity.

## C6 — T10 adversarial robustness

For every serious finalist:
- leave-one-year-out or equivalent additive yearly-reset exclusion;
- explicitly exclude 2019, 2024, 2025 separately;
- I parameter neighbourhood stability;
- Allocation-033/034 adjacency;
- integrated interaction stability;
- one-code / one-lane / one-tier concentration check;
- leakage / availability audit;
- complexity-adjusted benefit;
- compare MDD and turnover to frozen baseline;
- verify 2022 protection is not materially destroyed without compensating benefit.

Reject exact-point winners.

## C7 — T11 corrective final decision

Only after C2-C6:
- select a revised integrated baseline if one robustly earns promotion;
- otherwise retain the prior baseline for a CORRECT reason based on formal 0050
  and completed repair-path tests.

Required outputs:
- RESULTS/JOB3_CORRECTIVE_FORMAL_0050_REPAIR_PATHS_20260923.md
- RESULTS/JOB3_CORRECTIVE_FULL_STACK_0050_VALIDATION_20260923.md
- RESULTS/JOB3_CORRECTIVE_ADVERSARIAL_REVIEW_20260923.md
- RESULTS/JOB3_CORRECTIVE_FINAL_DECISION_PACKAGE_20260923.md
- durable supporting tables under DATA/derived/job3_corrective_20260923/
- CENTRAL/CURRENT_STATUS.md corrected terminal sync
- ACTIVE_JOB_CONTRACT may be marked terminal/superseded only in a way consistent
  with project governance; do not authorize Job4.

## Terminal behavior

One ROADMAP_JOB RUNNING lock spans lifecycle repair + C0-C7.
Do not stop after lifecycle repair, benchmark verification, one repair path,
one rejected finalist, or an internal checkpoint.

Terminalize only when:
- lifecycle v2 detached semantics are regression-tested;
- formal 0050 is actually used;
- T7-T10 are substantively complete;
- corrective T11 package is durable;
- remote governance for the exact final main SHA succeeds.

Do not start Job4.
Do not inspect 2026.


## Preflight workspace-recovery authority — user approved

This section authorizes a one-time PRE-PREFLIGHT recovery of local **untracked**
leftovers that prevent acquisition of this same corrective Job3 RUNNING lock.
It does not authorize a new Job, a model change, a tracked-file rewrite, or a
broad cleanup.

### Hard boundary

Before moving anything, run:

- `git status --porcelain --untracked-files=all`
- `git diff --name-only`
- `git diff --cached --name-only`

If any tracked or staged path is modified, STOP this recovery and report those
exact tracked paths. This authority covers only untracked files/directories.
Do not reset, checkout, stash, stage, commit, or overwrite tracked work.

### Classification and allowed action

Classify every untracked path by exact path/hash/provenance. Preserve relative
paths in all isolation locations.

**A. Generated runtime/cache with no research evidence**
Examples: `tools/.runtime/codex/**`, `__pycache__/**`, test caches, transient
lock/temp files, obviously regenerated interpreter/runtime outputs.
- May be deleted locally.
- Do not delete any research table/report/code merely because it is generated.

**B. Byte-identical or provenance-identical duplicate of evidence already durable on origin/main**
- Verify the durable main counterpart or exact recorded SHA/provenance first.
- Move the local duplicate under
  `TEMPORARY/JOB3_CORRECTIVE_WORKSPACE_RECOVERY_20260923/<original-relative-path>`.
- Record it in `TEMPORARY/MANIFEST.csv` as `PROMOTED` when the exact durable
  counterpart is identified, or `DISCARDABLE` only when it is a pure duplicate
  with no unique information.
- `source_or_basis` must name the main path / commit / hash proving the disposition.

**C. Clearly superseded old Job3 intermediate whose conclusion is already durable on main**
- Move it to the same managed TEMPORARY recovery root.
- Record it as `SUPERSEDED` with the exact durable result/commit that supersedes it.
- Never infer supersession from filename alone.

**D. Unique, ambiguous, conflicting, or not-yet-proven evidence**
- Do NOT delete it and do NOT mark it DISCARDABLE/SUPERSEDED merely to satisfy preflight.
- Move it outside the repository to a sibling quarantine root, e.g.
  `../TW_Stock_WORKSPACE_RECOVERY/JOB3_CORRECTIVE_20260923/<original-relative-path>`.
- Preserve bytes and relative paths.
- Create a quarantine `MANIFEST.csv` with at least:
  original_path, quarantine_path, size_bytes, sha256, classification,
  suspected_task, reason, proposed_disposition.
- Unknown/ambiguous rows remain `QUARANTINED_UNRESOLVED`.
- Do not delete the external quarantine during this corrective Job.

### Managed TEMPORARY manifest contract

If `TEMPORARY/` is used, create/update `TEMPORARY/MANIFEST.csv` with the exact
repository-required columns:

`task_id,main_base_commit,path,created_at,topic,artifact_type,purpose,source_or_basis,status`

Use task_id:
`JOB3-CORRECTIVE-FORMAL-0050-T7T10-LIFECYCLE-V2-20260923`

Use main_base_commit:
`aea634da4b694dc2d285c695775888cad61575bd`

Only `PROMOTED`, `SUPERSEDED`, or `DISCARDABLE` rows may remain in-repo at
preflight. An active `TEMPORARY` or unmapped file must not be used to bypass the
gate.

### Recovery verification

After classification/isolation:

1. Re-run `git status --porcelain --untracked-files=all`.
2. Confirm there are no tracked/staged mutations.
3. Any remaining dirty paths must be only a fully mapped managed `TEMPORARY/`
   set accepted by `CENTRAL/WORKSPACE_POLICY.md`.
4. Re-run the normal `do job` preflight for the SAME READY corrective task.
5. Do not create a replacement dispatch if preflight succeeds.

### After the RUNNING lock is acquired

The corrective Job must read the recovery/quarantine manifests before terminal
closure. For any quarantined unique evidence that materially supports this Job
or cannot be regenerated, promote it into the correct canonical DATA/RESULTS
or scoped HISTORY backup with provenance before terminalization. Irrelevant or
ambiguous external quarantine remains preserved; do not delete it automatically.

This recovery is workspace hygiene only. It does not change any Job3 model
conclusion, Candidate status, formal 0050 evidence, 2026 seal, or Job4 boundary.
