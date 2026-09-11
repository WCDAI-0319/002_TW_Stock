# Backup Manifest

Purpose: pre-change checkpoint for `JOB1-TWG-FINAL-G-CLOSURE-20260911-24`.

Scope: active TW-G authority/control, source catalog/manifest, deterministic implementation/tests, and the previous derived foundation output. The consumed ingress handoff is preserved separately at `HISTORY/ingress/JOB1-TWG-FINAL-G-CLOSURE-20260911-24/HANDOFF.md`.

| Source | Backup path | Action | Pre-change SHA256 / note |
| --- | --- | --- | --- |
| `CENTRAL/CURRENT_STATUS.md` | same relative path | copy | `294097f08b6642f4f46da60c9b6dca861b01a192b5b683a458a3ab6b3988e916` |
| `CENTRAL/CODEX_INPUT.md` | same relative path | copy | `92929817e4800d9ab096fe6ec4c51123203237ff85a287f9e11ce7803b56150c` |
| `CENTRAL/CODEX_JOB_STATE.md` | same relative path | copy | `04be93cfba7bdcda7f551b1dfa87988329dfadcefe11e9d4b5e0898f94e61336` |
| `HANDOFF.md` | same relative path | copy | `3ae8b67b7b21bfdf50d25d74d2a581ce35dd6934a5e0457d9caf91a19e526a1a` |
| `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md` | same relative path | copy | `f0417ac83908f282b3aff471ffc1b8f66af8966ff857902a9f9f1354c190bbaf` |
| `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml` | same relative path | copy | `d728ced18c261a48fe2e0afa9e86e64b3c145a64ee760f7f1ea0ecfe992fc391` |
| `DATA/SOURCE_MANIFEST.md` | same relative path | copy | `edd79416c5fd34afff4cc4a97ec60ccba63cb85436734919276cac001ab80447` |
| `DATA/DATA_CATALOG.md` | same relative path | copy | `3f7fb5765588f846feac8ac753942aab068493a797ac66d294dbb7b95b4d1d20` |
| `CODE/tw_g/`, `tests/test_tw_g_*.py` | same relative paths | copy | source implementation and focused tests |
| `DATA/derived/tw_g_job1/historical_daily_foundation_20260910/` | same relative path | recursive copy | prior deterministic output |

Rollback: restore only the listed active files/output from this folder, then rerun the deterministic foundation test suite. Post-change verification is recorded in the final Job 1 result and Rule Audit.
