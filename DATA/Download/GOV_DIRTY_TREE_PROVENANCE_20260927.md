# Dirty-tree provenance preservation for governance maintenance

task_id: GOV-TWSTOCK-GOVERNANCE-JEV-DATA-HYGIENE-JOB3-CONTINUATION-20260927
status: SUPPORTING_INPUT

## Provenance decisions

1. .gitignore
- local delta: add .env ignore rule
- classification: PRIOR_TASK_UNCOMMITTED
- intent: preserve local Typesafe/Jev secret hygiene
- governance task must re-apply this delta after acquiring legal mutation authority

2. DATA/derived/job4_im_addreduce_lifecycle_20260926/exact_lineage_manifest.csv
- classification: GENERATED_DRIFT
- reason: the manifest and referenced Job4 files have no committed changes after terminal commit ae1d0e85, while only the manifest is dirty locally
- disposition before preflight: restore this manifest from origin/main; do not preserve the local hash rewrites as evidence

3. DATA/Download/TW_Stock_Governance_Audit_20260927.md
- classification: EXPECTED_GOVERNANCE_INPUT
- sha256: 4e7a65aab5e2be44d0f0aaaff542c2c2664fc8d453f51a8d9c6678f8da5ccace4
- preserve an exact copy outside the repo before removing the untracked in-repo copy
- preferred external preservation path: C:\Users\User\Desktop\OPEN_AI\TW_Stock_Governance_Audit_20260927.md
- verify the copied file has the same SHA256 before deleting the in-repo transient copy
- the governance task may read the external preserved copy as audit input

## Safety

Do not stash unknown evidence. Do not force/reset branches. Do not delete any unique file without verified preservation.
After these three items are resolved, require git status --short to be clean before activation/READY/do job.