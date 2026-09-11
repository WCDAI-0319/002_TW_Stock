# Job 1 TW-G Source Materialization Round 2 Rule Audit

Status: `PASS`

## Scope

Final audit for task `JOB1-TWG-SOURCE-MATERIALIZATION-R2-20260910-20`. The scan covered active authority and recovery files, the TW-G contract and implementation, derived outputs, data/source registrations, consumed ingress, backup coverage, and governed-folder ownership.

## Inventory And Ownership

- `CENTRAL/`: 8 expected active authority, dispatch, and recovery files.
- `CODE/tw_g/`: TW-G source parsers, PIT adapters, engine, materializer, and branch-local runner.
- `MODEL/TW_G/`: sole exact owner of the historical TW-G foundation contract.
- `DATA/derived/tw_g_job1/historical_daily_foundation_20260910/`: canonical generated ledger, coverage, lineage, failure, and route-attempt evidence.
- `DATA/raw/tw_g/r2_20260910/`: ignored local raw-source cache with hashes frozen in the runner and source manifest.
- `RESULTS/`: compact completion report and this completed audit evidence.
- `HISTORY/ingress/`: consumed dispatch handoff and route evidence only.
- `HISTORY/backup/`: pre-change rollback snapshot and manifest.
- `DATA/Download/`: 0 files.
- Deterministic ownership helper: `PASS`, 0 violations.

## Conflict Scan

Active authority files consistently identify `TW_G_SOURCE_MATERIALIZATION_R2_READY_FOR_GPT_REVIEW`. The former all-NA foundation result is retained only as an explicit superseded pointer. P4.3 has one exact 70/30 DFII10 formula in the model contract and operational spec. No active file depends on transient Download paths, claims unresolved P4.3 formula authority, or authorizes Monster50, Rapid20, Job 2, allocation, NAV, G tuning, or 2026 outcome work.

Unmaterialized routes remain fail-closed in the source attempt and failure ledgers. These data limitations are review inputs, not unresolved governance conflicts.

## Counts

| Category | Count |
| --- | ---: |
| Semantic Conflicts | 0 |
| Logic Conflicts | 0 |
| AGENTS Conflicts | 0 |
| WORKSPACE_POLICY Conflicts | 0 |
| README Responsibility Violations | 0 |
| Rule/Authority Duplications | 0 |
| Responsibility Overlaps | 0 |
| Legacy Residues | 0 |
| Wrong-location Artifacts | 0 |
| Version/Generation Conflicts | 0 |
| Dead/Stale References | 0 |
| Missing Registrations/Documentation | 0 |
| Orphan/Redundant Artifacts | 0 |
| Unexpected Conflicts | 0 |
| Repairs Applied | 9 |
| User Decisions Required | 0 |
| Total Unresolved | 0 |

## Repairs Applied

1. Consumed and archived the R2 ingress package before substantive execution.
2. Registered eleven materialized sensors with source, hash, schema, timing, formula, and revision lineage.
3. Reconciled P4.3 to the approved exact 70/30 DFII10 formula across contract, spec, implementation, and generated evidence.
4. Reconciled current status, discussion brief, handoff, dispatch state, and matching input blob hash.
5. Superseded the prior blocked foundation report without deleting historical evidence.
6. Recorded all unresolved Tier 1 and Tier 2 source routes as explicit fail-closed attempts.
7. Made same-session source joins select the latest observation date deterministically and regenerated all affected outputs.
8. Reconciled the operational YAML from the stale four-sensor blocked state to the eleven-sensor review-ready state.
9. Corrected P3.7 lineage to identify its public current-history revision limitation instead of calling it a preserved decision-time panel.

## Verification Evidence

- Full repository test suite: 132 passed.
- Python compile: PASS.
- Operational-model YAML parse: PASS.
- Deterministic replay: matching daily-ledger hashes.
- Data assertions: 2,194 dates, P3 maximum coverage 65%, 1,942 operational dates, and exact state counts 976/749/217/0/252.
- Input/state task IDs and final input blob hash: matching.
- Repository ownership audit: PASS, 0 violations.
- `DATA/Download/`: empty.
- Final diff whitespace check: PASS.

Rule Audit result: `PASS`, `Total Unresolved = 0`.
