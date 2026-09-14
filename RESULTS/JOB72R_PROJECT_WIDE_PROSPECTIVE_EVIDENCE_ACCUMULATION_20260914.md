# JOB72R — Project-Wide Prospective Evidence Accumulation

Task ID: `JOB72R-PROJECT-WIDE-PROSPECTIVE-EVIDENCE-ACCUMULATION-20260914`

Status: `PROJECT_WIDE_PROSPECTIVE_EVIDENCE_ACCUMULATION_PARTIAL`

Dispatch terminal state: `COMPLETE` — the bounded retry and due-gate work is complete without manufacturing repeated observations.

`DATA/derived/project_data_audit/prospective_evidence_accumulation_20260914.csv` is the durable 23-row source-level result matrix. The first ten rows are deterministic Baseline A retries; the remaining thirteen are deterministic Baseline B due gates.

| Measure | Count |
| --- | ---: |
| Baseline A: JOB71R transient routes retried | 10 |
| `RETRY_CAPTURED_FIRST_OBSERVATION_PENDING_REPEAT` | 0 |
| `RETRY_FAILED_TRANSIENT_NETWORK` | 10 |
| Baseline B: successful JOB71R first observations due-gated | 13 |
| `NOT_DUE_FOR_DISTINCT_REPEAT` | 13 |
| Distinct repeat observations counted | 0 |
| Same-observation diagnostics counted | 0 |

All ten FRED retry routes (`SRC_TWG_BAA10Y`, `SRC_TWG_BAMLH0A0HYM2`, `SRC_TWG_COMP`, `SRC_TWG_DEXJPUS`, `SRC_TWG_DFEDTARU`, `SRC_TWG_DFII10`, `SRC_TWG_DGS2`, `SRC_TWG_MEAN_DRTSCILM_DRTSCIS`, `SRC_TWG_SOX`, and `SRC_TWG_T10Y2Y`) timed out under their one bounded JOB72R attempt. Their exact JOB70R contracts remain intact; each requires a later source publication/session retry and gains no observation from the failed request.

The 13 retained JOB71R first observations were not re-fetched. The frozen evidence exposes no second source-native publication/session/event/version identity distinct from each retained first observation, so all have `NOT_DUE_FOR_DISTINCT_REPEAT`. Each row's exact remaining gate is persisted in the matrix and schedule: observe a distinct source-native cycle/version for its documented cadence, then retain it append-only and compare the source-native identity before it can count. This includes distinct trading/publication sessions for DAILY rows, actual weekly/monthly/quarterly publication cycles for periodic rows, and a new actual event/version for EVENT rows.

No new payload was retained during JOB72R. The registry preserves `FORWARD_PIT_CAPABLE_PENDING_EVIDENCE`; no source is certified or historically relaxed. All 43 JOB70R blocker rows remain unchanged.

## Verification

Focused capture/data-audit tests pass (12 tests), `project_data_audit.py` validation passes, and `repository_ownership_audit.py .` reports `PASS`. A full 236-test run has two pre-existing, out-of-scope dispatch-tool test failures: one test omits the now-required `PENDING` yield reason, and another exposes acceptance of an empty `TEMPORARY/MANIFEST.csv` as managed. JOB72R does not change those dispatch tools.

## Recommendation

`PROJECT_WIDE_PROSPECTIVE_EVIDENCE_ACCUMULATION_PARTIAL`

The next bounded task may retry the ten recorded transient failures only in a later source session, and may revisit a retained first observation only after its source-native distinct-cycle eligibility condition is demonstrably met. It must not count a same-session re-fetch, use 2026 strategy outcomes, or promote certification by assertion.
