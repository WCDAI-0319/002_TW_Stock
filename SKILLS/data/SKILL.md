---
name: data
description: Acquire, validate, materialize, and certify Run Two data/source evidence.
---

# Data

This skill owns HOW to handle source/data work. Canonical PIT semantics live in `DATA/DATA_CATALOG.md`; source identity/provenance lives in `DATA/SOURCE_MANIFEST.md`; current blockers live only in `CENTRAL/CURRENT_STATUS.md`.

Procedure:
1. read the exact consuming contract and required fields/frequency/period/PIT standard;
2. acquire only allowed sources and preserve raw provenance/hashes;
3. map event/publication/available-at/decision/executable times;
4. materialize deterministically; unresolved fields stay NA/fail-closed;
5. validate schema, coverage intervals, revision/vintage handling, and look-ahead barriers;
6. write current/recovery-relevant evidence under `DATA/derived/` and `RESULTS/ACTIVE/` as appropriate;
7. update the stable catalogs only for source/data definitions, never with current task counts.

Do not judge alpha quality, infer missing source truth from downstream performance, open 2026, or rewrite model contracts.