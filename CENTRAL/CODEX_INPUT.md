status: COMPLETE
task_id: JOB73R-R1-MONSTER50-CHALLENGER-RUNTIME-RECOVERY-20260915
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: c35d5eb3b4951eec86f10c7385f8b5e2d5216ca9
dispatch_parent_commit: 3122ab101bac47dd1aad6fecb9a155c10494c8b8
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB73R-R1

use_skills: SKILLS/research/SKILL.md, SKILLS/data/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/research/SKILL.md, SKILLS/data/SKILL.md

authority:
- README.md
- AGENTS.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md
- DATA/DATA_CATALOG.md
- MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json
- MODEL/Monster50/MONSTER50_FREE_ONLY_RESEARCH_BOUNDARY.md
- MODEL/Monster50/MONSTER50_D31_D36_RESEARCH_PROTOCOL.md
- RESULTS/JOB73R_MONSTER50_OUTCOME_INDEPENDENT_CHALLENGER_ROUND_20260914.md
- DATA/derived/monster50_job1/job73r_m50_a_20260914/protocol_manifest.json
- DATA/derived/monster50_job1/job73r_m50_b_20260914/protocol_manifest.json
- DATA/derived/monster50_job1/job73r_m50_c_20260914/protocol_manifest.json

target:
Recover the local Python execution environment that blocked JOB73R, then resume the same frozen Monster50 challenger round from the three already-frozen M50-A/B/C protocol manifests. Runtime recovery is a prerequisite only; it must not change any frozen formula, threshold, feature direction, warm-up, ranking, tie-break, candidate cap, PIT/source boundary, or research semantics. After runtime verification, materialize all three challenger candidate streams before opening any CA-censor or label diagnostic, then perform exactly one descriptive post-freeze comparison against M50 under the existing research-only boundary.

lineage_and_freeze:
- This is a re-arm of the blocked JOB73R lineage, not a new research hypothesis round.
- Preserve the prior BLOCKED result unchanged as historical evidence; do not rewrite RESULTS/JOB73R_MONSTER50_OUTCOME_INDEPENDENT_CHALLENGER_ROUND_20260914.md.
- Before any candidate materialization, verify the three frozen configuration SHA-256 values exactly:
  - M50-A: 1c58851aad7cc1596e02e1b7e0390dde294cbf22eca2ab925fb9c91e4cc7959c
  - M50-B: 56bad2aec2b24146f32f26941e602f6710b6f4f264baac9045ef954fd957df69
  - M50-C: fc408ac11c5167fe130839593cc704fef8aaaf0ccbb876778f2670ab03cde1b5
- Any SHA mismatch, manifest mutation, or ambiguity is fail-closed BLOCKED. Do not regenerate or alter a protocol to make it executable.

runtime_root_cause_and_recovery:
- Treat the JOB73R terminal evidence as the initial root-cause hypothesis: the configured Python installation lacks a complete standard library (`Lib/__future__.py` missing; `encodings` cannot initialize without PYTHONHOME; with PYTHONHOME, pandas is reachable but `__future__` import fails).
- First reproduce and inventory read-only using PowerShell: resolve all Python candidates via `Get-Command python* -All`, `where.exe python`, `where.exe python3`, `where.exe py`, and common user-local Python install roots. Record executable paths and versions without changing PATH.
- For each candidate interpreter, run a minimal smoke test that imports `encodings`, `__future__`, `sys`, then separately `numpy`, `pandas`, and `pytest`. A working interpreter must have a complete stdlib; missing third-party packages alone do not make the interpreter invalid.
- If an already-installed complete interpreter exists, prefer it and do not install another Python.
- If no complete interpreter exists, check for official Windows Package Manager (`winget`). If available, install official `Python.Python.3.12` side-by-side in user scope only. Do not uninstall, repair in place, overwrite, or mutate the broken interpreter. Do not require admin elevation. Do not use Microsoft Store aliases as the selected runtime.
- If winget is unavailable or official user-scope installation fails, stop BLOCKED with the exact command/output and required user action. Do not download arbitrary executables, use unofficial mirrors, alter execution policy, or weaken machine security settings.
- After obtaining a complete base interpreter, create an isolated virtual environment only under ignored runtime space: `tools/.runtime/python312/job73r-r1-venv` (or a semantically equivalent ignored path under `tools/.runtime/`). Do not create `.venv` at repo root and do not modify `.gitignore`.
- Determine prior pandas/numpy/pytest versions from surviving package metadata on disk when available. If exact versions are recoverable and compatible with the complete base interpreter, install those exact versions in the runtime venv. If they are not recoverable/compatible, install the minimal required packages `numpy`, `pandas`, and `pytest` into the isolated venv and record the resolved exact versions in the terminal result. Do not add or modify canonical dependency files solely for this recovery.
- Do not modify system-wide PATH. All subsequent JOB73R commands must invoke the selected venv interpreter by exact path or task-local environment activation.

runtime_acceptance_gate:
Before any challenger candidate materialization or outcome/CA access, all of the following must pass with the selected venv interpreter:
- `import encodings, __future__, sys`
- `import numpy, pandas`
- `import pytest`
- report exact `sys.executable`, Python version, numpy version, pandas version, pytest version
- run the smallest relevant existing Monster50 protocol tests that do not inspect future labels/outcomes
- `git status --short` remains free of unintended tracked/untracked runtime artifacts; ignored `tools/.runtime/` content is allowed
If this gate fails, terminal BLOCKED. Do not proceed to research execution.

research_resume:
- Reuse the exact existing M50 baseline and exact frozen M50-A/B/C manifests. Do not rename M50 to V1.
- Materialize M50-A, M50-B, and M50-C candidate streams using only admitted decision-time fields and strictly-prior transforms as frozen.
- All three candidate streams and their manifest/hash evidence must be durably materialized before any worker/coordinator reads or joins CA-censor state or research labels.
- Candidate generation must reject 2026, future-return, future-high, hit label, MFE, MAE, PnL, NAV, accepted legacy trade, D20 outcome-selected evidence, CA-censor input, or any other unlisted field.
- Preserve 252 prior-row/session warm-up, deterministic tie-breaks, and maximum 5 candidates/day exactly as frozen.
- After all three streams are frozen/materialized, apply the existing evaluation-only CA fail-closed censor contract and exactly one descriptive label diagnostic per challenger.
- Coordinator compares M50, M50-A, M50-B, M50-C on candidate density, yearly density/stability, CA censor count/rate, admissible label-path count, descriptive label hit rate and recall, concentration, pairwise overlap, and incremental candidates versus M50.
- No post-outcome mutation, tuning, threshold sweep, weight search, formula combination, or repair based on observed hit rate is allowed.

execution_model:
- Runtime recovery is single-owner/sequential. Do not launch challenger workers before the runtime acceptance gate passes.
- After runtime acceptance, reuse prior JOB73R worker/agent handles when the runtime supports resumption and their scopes remain trustworthy; otherwise use up to 3 non-overlapping workers, one each for M50-A/B/C, plus one coordinator.
- Workers write only their own challenger directories. Coordinator owns cross-comparison and terminal integration.
- If subagents are unavailable, execute the exact same scopes sequentially without changing contracts.

boundaries:
- Research-only Monster50 D31/D36 Select/Entry work. Formal Monster50 source/release lane remains BLOCKED wherever PIT_CERTIFIED is required.
- Do not mark `fresh_select_entry_generator` RESOLVED.
- No source acquisition campaign, source substitution, paid data, account creation, quote request, or terms acceptance.
- No Profit, Exit, Hold, D42/D43/D44, D69, D72, G/TW-G, F1, Rapid20, Crash, Recovery, allocation, sizing, execution, NAV, portfolio, or Job2+ work.
- No 2026 strategy outcomes.
- No D23 pool reuse, D30 outcome-selected threshold reuse, D36 recovered exclusion reuse, legacy accepted-trade selection, or downstream-performance-driven formula choice.
- Runtime recovery must not modify governance, repository architecture, frozen protocol authority, or global machine security settings.
- Do not uninstall or mutate the broken Python installation. Side-by-side user-scope install and ignored task-local runtime are the only authorized environment changes.
- No cleanup/archive/governance refactor.

outputs:
- Existing frozen protocol manifests remain byte-for-byte unchanged.
- Candidate/diagnostic artifacts completed inside the existing JOB73R M50-A/B/C derived directories or clearly linked continuation directories without rewriting frozen manifests.
- One machine-readable M50_vs_A_B_C comparison matrix under DATA/derived/monster50_job1/.
- RESULTS/JOB73R_R1_MONSTER50_CHALLENGER_RUNTIME_RECOVERY_AND_RESUME_20260915.md as the single new primary terminal result for this re-arm; include runtime root-cause evidence, selected interpreter path/version, exact dependency versions, runtime smoke-test evidence, research results or exact blocker, and frozen-SHA verification.
- CENTRAL/CURRENT_STATUS.md concise replace-not-append terminal sync.
- Focused tests for challenger generation/freeze barriers using the recovered runtime, plus relevant ownership/workspace checks.

acceptance:
- The broken interpreter is not modified or uninstalled; no system-wide PATH/security changes are made.
- A complete Python runtime is proven by fresh stdlib/import smoke tests before any research continuation.
- Runtime artifacts are confined to ignored `tools/.runtime/` space and do not dirty tracked workspace state.
- All three frozen protocol SHAs exactly match the pre-blocked values before execution and remain unchanged afterward.
- M50 baseline semantics remain unchanged.
- All three challenger candidate streams are materialized before any CA/label join.
- All candidate generation remains outcome-independent, strictly-prior, deterministic, <=5/day, 2017-2025 only, and research-only/PIT-proxy/CA-censored.
- Exactly one post-freeze descriptive comparison is produced; no same-task retuning occurs.
- No formal PIT/source gate is relaxed, no fresh_select_entry_generator resolution is claimed, and no 2026 outcome is used.
- Relevant focused tests and repository/data/ownership checks pass, or exact pre-existing/out-of-scope failures are reported without disguising them.
- Terminal recommendation is exactly one of:
  MONSTER50_CHALLENGER_ROUND_RESEARCH_COMPLETE
  MONSTER50_CHALLENGER_ROUND_RESEARCH_INCONCLUSIVE
  MONSTER50_CHALLENGER_ROUND_BLOCKED

completion: JOB73R_R1_MONSTER50_CHALLENGER_RUNTIME_RECOVERY_COMPLETE | JOB73R_R1_MONSTER50_CHALLENGER_RUNTIME_RECOVERY_BLOCKED | JOB73R_R1_MONSTER50_CHALLENGER_RUNTIME_RECOVERY_FAILED
