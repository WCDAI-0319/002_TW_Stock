# GPT Handoff Manifest

status: NON_CANONICAL_INGRESS
task_id: GOV-REPO-HYGIENE-WORKFLOW-REPAIR-20260910-18
supersedes: GOV-SINGLE-WRITER-DOWNLOAD-INTAKE-20260910-17
recommended_codex_model: GPT-5.6 Sol / High

## Purpose
Repair repository folder ownership and Rule Audit blind spots while restoring the original lightweight GPT/Codex workflow.

## Files
- `REPO_HYGIENE_WORKFLOW_SPEC.md` — authoritative task specification for this dispatch.
- `ACCEPTANCE_MATRIX.md` — mandatory acceptance checks.

## Critical workflow correction
The superseded task incorrectly attempted to make `DATA/Download` replace the canonical dispatch inbox. Do not implement that design.

The required workflow is:

`GPT writes CENTRAL/CODEX_INPUT.md + matching CENTRAL/CODEX_JOB_STATE.md + optional DATA/Download payload -> user says do job -> Codex pulls -> Phase 0 consumes/canonicalizes all Download ingress -> substantive task -> tests -> final Rule Audit when required -> push -> STOP`

`CENTRAL/CODEX_INPUT.md` remains the sole formal human-readable dispatch inbox.

`DATA/Download/**` remains only the temporary payload/evidence ingress lane and MUST be fully scanned and consumed before substantive work.

## Protected boundaries
- Governance/repository hygiene only.
- No Monster50 tuning or new research.
- No CA-censored research gate decision.
- No D23 implementation.
- No TW-G implementation/tuning.
- No Rapid20 research.
- No Job 2.
- No 2026 outcomes.
- Run One read only.
