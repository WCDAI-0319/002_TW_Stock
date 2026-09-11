# Backup Manifest

Task: `JOB1-TWG-HISTORICAL-DAILY-FOUNDATION-20260910-19`
Created: `2026-09-10T20:30:54+08:00`
Base commit: `9e16b4c1e20e97f68a30f016a01d970eee9d251f`

Purpose: preserve the pre-change governance, model, data-authority, dispatch, and ingress surface before canonicalizing the TW-G historical daily foundation and implementing its deterministic state engine.

Rollback: restore each listed file to its original repository-relative path. Files created by the task are not part of this snapshot and must be removed separately when rolling back.

| Source path | Backup path | Action | Pre-change SHA256 |
| --- | --- | --- | --- |
| `HANDOFF.md` | `HANDOFF.md` | copy | `d95607b39c6c7bc8b9bac093f94358f5e2ad952d516979febb008f390fe2a222` |
| `README.md` | `README.md` | copy | `79442cb3a3b9bb446e69feb302d77230270dc1f0f70a79dba617e5ee565a9bbd` |
| `CENTRAL/CODEX_INPUT.md` | `CENTRAL/CODEX_INPUT.md` | copy | `d20695fa83644811078aa4a6b5d2c955039bb1c9cabdc2a48a9b6fd57549b046` |
| `CENTRAL/CODEX_JOB_STATE.md` | `CENTRAL/CODEX_JOB_STATE.md` | copy | `e3841aa024c3d0d3bca47b4b57c7ffdebeb37ac2c73c418fed141c9ea41f93e3` |
| `CENTRAL/CURRENT_STATUS.md` | `CENTRAL/CURRENT_STATUS.md` | copy | `9c8dad312c0ccce4128acdc0b191568eab527803c7bc4139222d5c99644ab7a8` |
| `CENTRAL/DISCUSSION_BRIEF.md` | `CENTRAL/DISCUSSION_BRIEF.md` | copy | `09667e1dc4813ae98ba0e8f6a638cefdd394f7c3e747c80641080a9a8c671f71` |
| `DATA/DATA_CATALOG.md` | `DATA/DATA_CATALOG.md` | copy | `c554b91d45fdfcf756bf3ec0378e9ca11f4f31e458be69d6baf3ae88b2ff3087` |
| `DATA/SOURCE_MANIFEST.md` | `DATA/SOURCE_MANIFEST.md` | copy | `f64e726855e8a6397c84eded3cd0d64901e9f668df219f6c108c87d21859bfff` |
| `DATA/Download/GPT_HANDOFF_20260910_2020_TWG_HISTORICAL_DAILY_FOUNDATION/ACCEPTANCE_MATRIX.md` | same relative path | copy | `bc16c16e0669869260d20a390df25a47746e8b69dad61593dca8fedcbc7de937` |
| `DATA/Download/GPT_HANDOFF_20260910_2020_TWG_HISTORICAL_DAILY_FOUNDATION/HANDOFF_MANIFEST.md` | same relative path | copy | `9c5917125d8d75af70a3c7f19187a1c6c5fb5a930c92e218458e7a64a1d65476` |
| `DATA/Download/GPT_HANDOFF_20260910_2020_TWG_HISTORICAL_DAILY_FOUNDATION/TWG_EXECUTION_SPEC.md` | same relative path | copy | `f536318c09b6165f957fddf1b20c2f618aeb526bbdac0e114940a0dae7b968d7` |
| `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml` | `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml` | copy | `93308a585e7b6fbe6f42ea47791179b0b2ffd478773110f61688d2e9032d5027` |
| `MODEL/MODULE_CONTRACTS.md` | `MODEL/MODULE_CONTRACTS.md` | copy | `32845b8b95c64f0805046726575c8ddef039392c52461991961e812314c20849` |
| `MODEL/Monster50/MONSTER50_CA_PATH_CONVENTION.md` | `MODEL/Monster50/MONSTER50_CA_PATH_CONVENTION.md` | copy | `4218aedfe35bd2da27675768b5a7e8b75b7256c5a565b829d86bbdc3ddee574d` |

Post-change verification: `PASS`. Backup coverage, Download cleanup, authority ownership, 120-test suite, deterministic replay, input/state hash, source hashes, and Run One read-only boundary were verified before checkpoint.
