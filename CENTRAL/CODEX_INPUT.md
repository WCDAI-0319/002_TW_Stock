status: COMPLETED
watcher_execution: MANUAL
task_id: JOB1-GPT-HANDOFF-UPLOAD-20260910-14
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input

## Purpose
Upload/copy the local-only inputs GPT still needs into the existing ingress lane so GPT can continue execution here.

This is an UPLOAD/HANDOFF task only. Do not tune, backtest, repair models, change strategy rules, or start any follow-on job.

## Destination
Place all handoff artifacts under a new versioned folder:

`DATA/Download/GPT_HANDOFF_20260910_14/`

Then commit and push to `main`.

## Required handoff items
Locate and copy, where they actually exist locally, the latest authoritative Run Two TW-G materials needed to reconstruct daily G without guessing. Prioritize:

1. latest TW-G market-safety spec / exact contract, including any local files corresponding to or superseding:
   - `TW_G_V01_MARKET_SAFETY_SPEC.md`
   - `TW_G_V02_P2_P7_CONTRACT.md`
   - `DATA_PIT_CERTIFICATION_FINAL.md`
2. exact later-generation TW-G parameters and formulas, including:
   - P1-P7 weights `25/15/20/12/12/8/8`
   - PoolRisk family using `0.70 WeightedMean + 0.30 Top2Tail` when this is the actual latest authority
   - CoverageFactor / minimum coverage rules
   - StressBreadth
   - Velocity / Acceleration / Pressure
   - Orange / Red escalation rules
   - Recovery / Wave-2 rules
   - G state / cap mapping
   - exact PIT rolling-percentile / lookback / min-history rules
3. any already-materialized historical daily TW-G sensor/state ledger for 2017-2025, if it exists.
4. any compact source/coverage manifest mapping each G sensor to its local source and PIT status.
5. the local `rule_audit` implementation/skill/spec actually used by this repo workflow, if it exists and can be copied as text without modifying its source.

## Important authority rule
Do NOT treat the older `0.60 median + 0.40 max` G construction as current authority. If only that older version is found, label it clearly as superseded evidence and do not present it as latest.

Do not infer missing exact parameters. Missing items must be reported as missing.

## File format constraints
GPT must be able to read the files directly through GitHub text access.

Use only:
- `.md`
- `.yaml` / `.yml`
- `.json`
- `.csv`
- `.txt`
- source code text files such as `.py`

Do NOT upload:
- zip archives
- parquet
- pickle
- databases
- other binary formats

If a text dataset is large, split it into deterministic chunks of at most about 10 MB each, preserving a stable sort order.

## Manifest
Create:
`DATA/Download/GPT_HANDOFF_20260910_14/HANDOFF_MANIFEST.md`

For every copied artifact record:
- original local path
- destination path
- file role
- bytes
- row count if tabular
- SHA256 of source bytes
- whether copied byte-for-byte or transformed/split
- authority status: `LATEST_AUTHORITY`, `SUPPORTING_EVIDENCE`, `SUPERSEDED`, or `UNKNOWN`
- any known PIT limitation

If a source is split, record the source SHA256 plus ordered chunk list and per-chunk SHA256.

## Hard boundaries
- Do not modify Run One; read only.
- Do not modify source originals being copied.
- Do not execute Monster50/Rapid20 tuning.
- Do not fix CA bugs in this task.
- Do not run portfolio/Job2 work.
- Do not inspect or use 2026 outcomes.
- Do not automatically start another task.

## Completion
Update `CENTRAL/CODEX_JOB_STATE.md` to exactly one of:
- `JOB1_GPT_HANDOFF_UPLOAD_READY_FOR_GPT_REVIEW`
- `JOB1_GPT_HANDOFF_UPLOAD_BLOCKED`

Report the pushed commit SHA and the destination folder.

## Execution Result
Final state: `JOB1_GPT_HANDOFF_UPLOAD_READY_FOR_GPT_REVIEW`.

Uploaded 30 text artifacts and the required manifest to
`DATA/Download/GPT_HANDOFF_20260910_14/`. The payload is a byte-for-byte copy
of the identified local sources; no strategy, model, tuning, backtest, Job 2,
or 2026 work was performed. No complete materialized 2017-2025 TW-G daily
sensor/state ledger was available; PIT-certified daily FRED input panels are
included and labelled as inputs rather than reconstructed TW-G states.
