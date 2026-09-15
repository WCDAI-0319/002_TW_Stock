# JOB75R M50 Legacy Ledger Recovery and Archived Replay

Task: `JOB75R-M50-LEGACY-LEDGER-RECOVERY-AND-ARCHIVED-REPLAY-20260915`

Status: `COMPLETE_PARTIAL_RECOVERY`  
Recommendation: `JOB75R_LEGACY_RECOVERY_PARTIAL`

## Result

Neither of the two requested replay inputs was recovered as bytes or as a proven semantic equivalent.  No D31/D36 historical performance replay and no D20 numerical multiplier replay was run.  This is a data/provenance finding, not a model change.

| Artifact | Status | Exact evidence |
| --- | --- | --- |
| Archived D24 candidate ledger | `NOT_RECOVERED` | The 2026-09-09 recovery commit `36ee324f3b6a3090a32760ceff4b0f7e7e2bee32` proves that it was used, but the CLI's required `--d23-candidate-path` value, its blob, hash, and row ledger were never recorded. |
| D31/D36 selector clauses | `REFERENCE_ONLY` | Existing exact clauses remain available, but cannot reconstruct D24 pool membership or the final 59 in reverse. |
| D20 multiplier concept | `REFERENCE_ONLY` | Run One's D20 request describes ranks 1–10 mapping to 1.10–1.01 and remaining ranks to 1.00.  It is a requirements/remediation description, not a dated original ledger. |
| D20 coefficient / Type1 mapping ledger | `NOT_RECOVERED` | The Run One D93 closure explicitly marks both the 1.10–1.01 ledger and dated semiconductor Type1 taxonomy source-missing. |

## Exact recovery chain

1. Inspected recovery commit `36ee324…`, parent `7c91a44…`, newly added `incumbent_reconstruction.py`, its test, recovery result, and the recovery backup manifest.  These establish the D24 replay claim but provide no input pathname.
2. Followed the D24 implementation.  It requires an external `--d23-candidate-path`; its function does not derive the input.  Exact filename searches in the immutable Run One worktree found only the D24 implementation and test, not a ledger.
3. Inspected the exact Run One recovery-anchor package `HISTORY/legacy_sources/00_Recovery_Anchor_CORE.zip` by index only (SHA-256 `f6844ec56155bb253641b8b0b018c83cedfc589a4de97dcb6602bcea3f2f75f6`; 146 entries).  It contains static-industry Monster diagnostics, but no D24/M50D23 ledger or D20 multiplier artifact.
4. Read the exact D20 data request and D93 source-to-generated closure.  The former provides only a conceptual rank mapping; the latter records the required original ledger as missing.  No number was inferred from performance or from later hybrid work.

## Replay decision

The archived 59-entry reproduction remains a historic claim from the prior recovery result, but is not independently reproducible from the present recovered evidence.  Replaying it would require the original D24 candidate rows with `date`, `code`, `candidate_id`, `industry_rs20`, `stock_vs_ind20`, `vol20`, `ret60`, `vol5_20`, and `ret20`.  Reconstructing those rows from the 59 final entries, current M50 streams, or outcome labels is forbidden and was not attempted.

The D20 concept is likewise not replayable: it lacks the original dated Type1 membership, multiplier key ledger, approval/source reference, and required decision-time ranking inputs.  The conceptual 1.10–1.01 sentence is preserved as `REFERENCE_ONLY`, not promoted into an exact mapping.

## Machine evidence

The complete per-artifact provenance, hashes, expected schema, and recovery classifications are in `DATA/derived/monster50_job1/job75r_legacy_recovery_20260915/recovery_manifest.csv`.

No 2026 outcome or price was read.  No M50-B, hybrid, or Rapid20 rule was changed.  Monster50's formal source/release blocker remains unchanged.

`JOB75R_M50_LEGACY_LEDGER_RECOVERY_AND_ARCHIVED_REPLAY_COMPLETE`
