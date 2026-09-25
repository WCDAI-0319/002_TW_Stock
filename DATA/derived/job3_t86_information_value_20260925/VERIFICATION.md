# Verification and execution ledger

Task: JOB3-T86-INFORMATION-VALUE-TEST-20260925

## Focused tests and fixes

TDD public seams: complete-source-session rolling, previous-available snapshot,
label-independent priorities, exact identity preservation, diagnostic AUC ties,
equal-date controls, exact lot attribution and inherited equal-M execution branch.
Date normalization and calendar-order review findings reproduced and corrected;
tests passed after each fix. Frozen NAV engine is unchanged.

The original build failed during identity reconciliation because source CSV dates
were strings while the as-of result used timestamps. Parsing identity dates on
carrier input fixes the boundary; no identities/eligibility changed. Sources were
reverified and the builder completed. The original source and quarantine files
remain unchanged.

Exact lot attribution initially detected 167 T86-only entries on 2025-02-06 whose
notionals differed from proportional input weights. Investigation found the frozen
engine's existing all-M=1 branch: it equally funds that entry cohort, even when
suspension-delayed entries originate from differently sized signal cohorts.
The diagnostic now honours that branch; no execution change was made.

## Full-suite result (not globally green)

`python -m unittest discover -s tests` using bundled research Python:
505 tests, 2 failures, 6 errors, 92.079 seconds. This includes the then-current
8 new task tests. Later focused tests cover subsequent additions.

Pre-existing current-authority/history mismatches (source files unchanged from
task base f56fb883a4753a19ba170537cae6ad1367e3091f):

- `test_historical_reconstruction_gate.test_reconstruction_only_follows_forward_certification_and_shadow_is_consistent`:
  obsolete allowed set rejects explicit legacy foreign NA.
- `test_historical_reconstruction_gate.test_twg_reconciliation_keeps_complete_integrity_slots_as_reconstructed_only`:
  expects 34 reconstructed slots, current completed source work has 37.
- `test_historical_reconstruction_gate.test_reconciliation_renderer_preserves_69_sensor_and_pool_year_coverage`:
  old renderer rejects P3.8 as non-COMPLETE.
- `test_job2_autonomy_contract.test_candidate_lifecycle_is_autonomous_but_freeze_remains_reserved`:
  expects Job2 `user_decisions` in the current bounded Job3 Contract.
- `test_job_scoped_controller.test_active_authorities_define_job_scoped_continuation_without_a_daemon`:
  expects ROADMAP_JOB controller fields in the current TASK contract.

Environment import errors: `test_job3_integrated_baseline_attribution`,
`test_job3_revision_0050_total_return`, `test_job3_second_revision_root_cause`
require pytest, absent in bundled research Python. System Python has no pandas.
No global package installation or unrelated frozen-history repair was performed.
These failures are disclosed, not silently treated as successful tests.

## Review

Standards axis: date serialization and calendar chronology findings fixed with
regression tests; no substantial maintainability smell requiring refactoring.
Spec axis: actual-carrier diagnostics, equal-date controls, cumulative flow
diagnostics, complete NAV/conversion outputs added. Original R2 scored carrier
and ret20 NAV input reconcile one-to-one to the same 496,969 identities; earlier
unfiltered audit cohorts are not relabeled as this OBS10 cohort.

## Authority / hygiene

Scoped prechange authority ZIP and SHA256 manifest are under
`HISTORY/backup/job3_t86_information_value_terminal_20260925/`.
All large new machine evidence stays in the explicitly manifested ignored
`DATA/cleaned/job3_t86_information_value_20260925/` durable research lane;
compact comparisons, hashes and definitions are tracked under this directory.
No new model snapshots, source trust change, Rescue reopen or Job4 action.
No original quarantine artifacts moved, removed or overwritten.

## Final local gates

- Focused task tests: 11 passed, including the eligibility-exit override and
  inherited equal-M funding branch.
- Governance CI-equivalent unittest selection: 49 passed.
- Model version audits (governance/cutover): CUTOVER; model reference audit: PASS.
- Exact frozen V2 dependency declarations for all 10 functional modules: PASS.
  The standalone CLI first rejected omitted required arguments; its actual
  `audit_dependencies` interface was then run against those exact declarations.
- Repository ownership audit: PASS, zero violations. `git diff --check`: PASS.
- Final machine seal checks: 72 annual comparison rows, 63 cap-audit rows,
  252 leader/control conversion rows; six new input hashes match NAV manifests;
  fixed G, no replacement, unit execution buffer, all G/cash checks pass.
- Full-suite failure inputs were unchanged from task base before terminal status
  synchronization; protected MODEL/source authorities remain untouched.

The legacy runner's static equal-M allocation metadata was corrected only in
the task-owned generated result manifests, retaining `legacy_engine_allocation_label`;
the actual candidate definition/input hash is explicit. The frozen engine's
SHA256 is retained in `terminal_summary.json` and its file was not edited.

Scope-limited rule audit: Semantic Conflicts 0; Logic Conflicts 0; AGENTS
Conflicts 0; WORKSPACE_POLICY Conflicts 0; README Responsibility Violations 0;
Rule/Authority Duplications 0; Responsibility Overlaps 0; Legacy Residues 0;
Wrong-location Artifacts 0; Version/Generation Conflicts 0; Dead/Stale
References 0; Missing Registrations/Documentation 0; Orphan/Redundant Artifacts 0;
Unexpected Conflicts 0; Repairs Applied 2 (terminal status/contract sync);
User Decisions Required 0 for this bounded closure; Total Unresolved 0; PASS.
This is changed-owner/manifest/ownership verification, not a prohibited full-repo
semantic rescan or a claim that the disclosed historical test debt is repaired.
