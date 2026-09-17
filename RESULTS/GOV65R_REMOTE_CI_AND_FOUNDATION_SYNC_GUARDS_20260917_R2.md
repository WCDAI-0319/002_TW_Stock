# GOV65R R2 — Validation and Remote CI Guards

Status: `IMPLEMENTED__REMOTE_EXACT_SHA_VERIFICATION_PENDING`

Existing model representation is preserved: `JOB1_RESEARCH_FREEZE.yaml` is the frozen research version owner; module `*_CURRENT_DEFINITION` files and the TW-G historical contract retain their incumbent/candidate/current semantics. There was no existing candidate registry. The gap was model-local, machine-verifiable data-reference coverage and lifecycle validation—not a need for a new model schema.

`SKILLS/validation/SKILL.md` supplies only candidate and freeze profiles. Reference Data Indexes now sit in their existing model owners and point to canonical DATA paths while DATA catalog, source manifest, and trust policy retain semantic, provenance, and PIT ownership. The two Foundation manifests and their validator/governance/CI dependencies were retired because they duplicated those owners.

Root cause of remote managed-TEMPORARY failures: the predicate relied on a filesystem-wide expected/actual enumeration whose actual set was empty in the Windows runner (`expected=[TEMPORARY/replay.csv]`, `actual=[]`). It now checks each slash-normalized `git status` TEMPORARY path directly against the fully mapped manifest set, explicitly allowing only the manifest itself and listed terminal artifacts. Flat and nested managed cases pass; unmanaged dirty input remains fail-closed.

Local verification: candidate model reference audit PASS; managed flat/nested and unmanaged TEMPORARY tests PASS; no Job1 selector/threshold/exit, Job2 Block A, allocation/NAV, release, or 2026 change was made.

The exact final main SHA must now receive a successful `governance.yml` run. This executor has no Actions-read token, so it records an interrupt rather than an unsupported BLOCKED/COMPLETE terminal claim.
