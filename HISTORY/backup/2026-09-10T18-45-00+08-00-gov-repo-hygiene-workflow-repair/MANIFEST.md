# Backup Manifest

Purpose: pre-change recovery point for `GOV-REPO-HYGIENE-WORKFLOW-REPAIR-20260910-18`.

Scope: complete affected governance/control surface, CENTRAL ownership candidates, dated G delta and its durable owners, research runners, operational-tool documentation, Rule Audit skill, active references, backup index, and the validated Download ingress package.

Rollback: restore each listed file to its source-relative path. Files moved during the repair can be restored from this directory without reading unrelated backups.

Post-change verification: `PASS` — all copies exist with recorded pre-change hashes; ownership audit passes; runner imports pass; full suite passes 90 tests; `DATA/Download/` is empty; Run One tracked files are unchanged.

| Source-relative path | Bytes | Pre-change SHA256 |
| --- | ---: | --- |
| `AGENTS.md` | 1034 | `e517d186a766026ccfa5a461f0fc6b9e6cbdb77c991809d61b9fd5a37a2f6b4f` |
| `HANDOFF.md` | 1625 | `c71b42c1de1bd399680e320aed787022eba09a1c3b8f913bf27d5e1fe317fa0f` |
| `README.md` | 2136 | `be2e67689cf5abe5c02912ff26f4fbd1c09146e8937ee54bff5253bdd5317be0` |
| `CENTRAL/BOOTSTRAP_AUDIT.md` | 5173 | `de3dd4fe63fb24080754f2b08ee63ea7b201566ad5ede92e54d683c6e32d9f90` |
| `CENTRAL/CODEX_INPUT.md` | 4005 | `b0dc7f260957686bd218ebe98f8217334f1adecb7f1bb0db192c6818b0e44475` |
| `CENTRAL/CODEX_JOB_STATE.md` | 1333 | `8793b0af126ee775a756b7dfca5ca4b23aca4321b1864e5046ce78bf3a8fee04` |
| `CENTRAL/CURRENT_STATUS.md` | 2547 | `afe58618bdc759e3eb7e1cf257fb8677e359f7eedf681115804ad62337529893` |
| `CENTRAL/DECISION_LOG.md` | 6654 | `c49691c25ce3ab5b85f65618b5809e1e1f8ebfdb036422d6e38e4d9e8b56327e` |
| `CENTRAL/DISCUSSION_BRIEF.md` | 17420 | `647e41be4aa39d1a887e649040453ff27ce65fcedc9060e121dd29165a4b764e` |
| `CENTRAL/EXECUTION_LOG.md` | 2091 | `6973d78b9cc73d9a8a71976424784a8d79feedc726433ac9c4a005effe88b064` |
| `CENTRAL/JOB1_G_CONDITIONING_DELTA_20260910.md` | 6051 | `7e25d2568532474b7565fbcd2708a9abd27a23b32f337e463019f000f1e89740` |
| `CENTRAL/ROADMAP.md` | 7596 | `ee6c7193aa3f56bd1d73f2ddaf7a150c89a80114f77985f8de7567dd2bada906` |
| `CENTRAL/WORKSPACE_POLICY.md` | 7475 | `9b26999d40c379e572995b2f39b9eaa593526089bd32b88d864d9c05f5e8da7a` |
| `DATA/Download/GPT_HANDOFF_20260910_1800_REPO_HYGIENE_WORKFLOW_REPAIR/ACCEPTANCE_MATRIX.md` | 2619 | `7f06488e30030ccb7446435f549819ddd29a5cca39f8e2dff4af8b1c5b7f90c4` |
| `DATA/Download/GPT_HANDOFF_20260910_1800_REPO_HYGIENE_WORKFLOW_REPAIR/HANDOFF_MANIFEST.md` | 1508 | `dbaa912d572b88825befeb4fb4faa062851a2770827b19156cfebdaa17addb7e` |
| `DATA/Download/GPT_HANDOFF_20260910_1800_REPO_HYGIENE_WORKFLOW_REPAIR/REPO_HYGIENE_WORKFLOW_SPEC.md` | 11430 | `70fd79286c7b2c2c48d16409b925316444f83c3c97f88956ed8a943044d5670c` |
| `HISTORY/backup/BACKUP_HISTORY.md` | 6039 | `67d92aa4cb04303cd0ac43b117d15e62c0c795259c313d2d296d7653358a8363` |
| `MODEL/MODULE_CONTRACTS.md` | 4831 | `42e3f2fb4231238b818b08181af7abc4637a65dd380f7ad52c22bfde91128183` |
| `MODEL/Monster50/MONSTER50_CURRENT_DEFINITION.md` | 2122 | `ab700e6211ec765fcb5b9ef777d9af45ae6576a43cf15ae367042ce4575ea9ab` |
| `RESULTS/JOB_1_M50_CA_ACCOUNTING_CLOSURE_20260910.md` | 4677 | `7efcd611e7ff30a9801fa4c8d2269ba5195ea6ce1944f5752639adeb6ada60be` |
| `SKILLS/rule_audit/SKILL.md` | 2682 | `4c4bbf82388d111760b914d5782f1844fb00f7da96f2dbbcdbcd959ead58b29c` |
| `tools/do_job_preflight.ps1` | 2826 | `31fe0c51b29e618f73b222e156fe1c16dd4f669b7b8ea830e48cdc6298a2ed2d` |
| `tools/README.md` | 417 | `f96276a91c642323862e54b2a874a92051e9077045039f9e05f7563291087f94` |
| `tools/run_monster50_ca_accounting_closure.py` | 13256 | `cc5a1166ed8f6c14c767ca562b354e7dccfa536f280bb23b4b002f94f989221b` |
| `tools/run_monster50_data_foundation_audit.py` | 12070 | `05f91fb7924fdc9af3179b6697de55602336943cefc782357b018bbc89ff4a1b` |
| `tools/run_monster50_research_proxy.py` | 5574 | `1dabc7069dcc789102a474641faa2c7a04742497d4c905557946e4f689dca972` |
| `tools/run_monster50_tuning.py` | 13163 | `1420a0b3daf2ef89fee96a7ef69f9e945df224e753f5dfa5f72a4d66ebd53ae1` |
| `tools/run_rapid20_recovery.py` | 4768 | `1febc8185358657b03bc96bc51d231407e1eb333a45b3152cc4d58a4f9b24d3b` |
