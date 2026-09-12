# JOB37B user-directed stop

Terminal task: `JOB37B-TWG-END-TO-END-RECOVERY-20260912`

Terminal dispatch status: `BLOCKED`

## Reason

The user explicitly directed execution to stop after the Job37B checkpoint. The dispatcher supports only `COMPLETE`, `BLOCKED`, and `FAILED`; `BLOCKED` here records the withdrawn execution authorization. It does **not** assert that the remaining lawful source routes or replacement-contract research were exhausted, and it is not an `IRREDUCIBLE_BLOCKER` classification for any remaining sensor.

## Preserved state

- Checkpoint: `aa770d4fe8604b270f355112ee4f510e1ce602ba`.
- Replay state: 39 `PIT_CERTIFIED_MATERIALIZED` sensors and 30 pending contracts over the existing 2,194 decision dates.
- Downloads inventory, full hashes, canonical raw-path verification, the duplicate ZIP-wrapper determination, and exact resume pointers are in `CENTRAL/DISCUSSION_BRIEF.md`.
- No Windows Downloads file was deleted, moved, or ingested during this stop procedure.

## Resume condition

Resume only under a newly authorized dispatch. Begin with the preserved Job37B raw/derived manifests and the P3.8 and P6.1 resume pointers; do not reacquire the retired Job37B RUNNING lock.
