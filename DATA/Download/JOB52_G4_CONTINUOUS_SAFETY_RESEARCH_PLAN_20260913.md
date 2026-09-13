# JOB52 G4 Continuous Safety Research Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: use repository skills named by dispatch and execute stage-by-stage without requesting approval between authorized stages.

**Goal:** Research and validate a redesigned PIT-safe continuous G4 Safety Score engine, with durable stage artifacts, while preserving 2026 sealing and prohibiting canonical promotion or downstream portfolio optimization.

**Architecture:** Freeze a research contract, build an eligible feature/source matrix, compare a bounded set of structurally distinct continuous-safety architectures, run expanding chronological OOS evaluation, stress-test finalists, then study a monotone operational mapping. Stage artifacts are checkpoints, not stop gates.

**Tech Stack:** existing Python/TW-G research stack, repository Git tooling, deterministic CSV/JSON/Markdown results, focused pytest/unittest coverage.

**Spec:** `DATA/Download/JOB52_G4_CONTINUOUS_SAFETY_RESEARCH_DESIGN_20260913.md` on `gpt-dispatch`.

## Global Constraints
- Use decision-time PIT data only; all release lags must be explicit.
- 2026 is sealed.
- No canonical G/RED promotion in JOB52.
- No downstream stock-selection/PnL/allocation/sizing/NAV/Job2 optimization.
- Search budget after Stage 1 freeze: at most 12 materially distinct candidate specifications.
- Stage transitions are automatic unless a true blocker occurs.
- If runtime interruption stops the turn, set executor activity to INTERRUPTED and resume with Continue under the same RUNNING lock.

---

### Task 1: Freeze research contract and baseline hashes

**Files:**
- Create: `RESULTS/JOB52_STAGE0_G4_RESEARCH_CONTRACT_20260913.md`
- Create: `RESULTS/JOB52_STAGE0_G4_BASELINE_HASHES_20260913.json`

**Produces:** frozen objective/label/fold/search-budget contract plus hashes of JOB51 terminal evidence, JOB48/JOB50 event/timing authorities, current TW-G3 engine, and eligible historical foundation inputs.

- [ ] Record 2026 exclusion and verify no authority input contains rows dated 2026-01-01 or later.
- [ ] Record strict primary pre-peak window 1-20 sessions, extended 21-40, and correction-control semantics.
- [ ] Record expanding chronological folds and candidate search-budget ceiling.
- [ ] Hash authority artifacts and current `CODE/tw_g/engine.py` for non-promotion verification.
- [ ] Commit Stage 0 artifacts locally and continue immediately.

### Task 2: Build feature/source eligibility matrix

**Files:**
- Create: `RESULTS/JOB52_STAGE1_G4_FEATURE_ELIGIBILITY_20260913.csv`
- Create: `RESULTS/JOB52_STAGE1_G4_ARCHITECTURE_CANDIDATES_20260913.md`

**Produces:** a frozen PIT-safe feature universe and bounded architecture candidate set.

- [ ] Inventory current G features by economic meaning rather than legacy slot number only.
- [ ] For each candidate variable record: family, exact construct, source, evidence tier, frequency, publication/release lag, availability-at rule, valid interval, missingness, transform eligibility, and RETAIN/ADD/DROP/RESEARCH_ONLY decision.
- [ ] New variables may be acquired only from free/public auditable sources under existing source policy; no purchase or anti-bot bypass.
- [ ] Fail closed on variables without reproducible PIT timing.
- [ ] Freeze economic-family grouping; legacy P1-P7 may be retained, merged, or replaced.
- [ ] Freeze at least three architecture families: interpretable additive/monotone, multi-task hazard, dynamic latent-state.
- [ ] Freeze total post-screen candidate budget <=12 before any primary OOS scoring.
- [ ] Commit Stage 1 artifacts locally and continue immediately.

### Task 3: Implement deterministic G4 research framework

**Files:**
- Create under: `CODE/tw_g/g4_research/`
- Add focused tests under existing TW-G test locations.

**Produces:** deterministic feature alignment, fold generation, target construction, scoring, event evaluation, calibration, and replay hashes.

- [ ] Write failing tests for strict PIT availability and release-lag alignment.
- [ ] Write failing tests proving ex-post peak/trough fields never enter feature matrices.
- [ ] Write failing tests for expanding-window fold isolation.
- [ ] Write failing tests for 1-20/21-40 pre-peak event scoring and calm false-warning episode accounting.
- [ ] Implement minimal framework until tests pass.
- [ ] Add deterministic seed/config hashing and replay metadata.
- [ ] Run focused tests and existing TW-G regression tests relevant to untouched canonical engine behavior.
- [ ] Commit framework locally and continue.

### Task 4: Development screening

**Files:**
- Create: `RESULTS/JOB52_STAGE2_G4_SCREENING_20260913.json`
- Create: `RESULTS/JOB52_STAGE2_G4_SCREENING_20260913.md`

**Produces:** a small finalist set chosen without looking ahead into held-out fold outcomes.

- [ ] Fit transforms/calibration inside training windows only.
- [ ] Screen candidate specifications using development history and training-fold diagnostics.
- [ ] Penalize unstable feature sets, extreme parameter drift, pathological score occupancy, and warning saturation.
- [ ] Retain only a small finalist set; do not exceed frozen candidate budget.
- [ ] Record exact dropped candidates and reasons.
- [ ] Commit Stage 2 artifacts locally and continue.

### Task 5: Expanding chronological OOS tournament

**Files:**
- Create: `RESULTS/JOB52_STAGE3_G4_OOS_EVENT_MATRIX_20260913.csv`
- Create: `RESULTS/JOB52_STAGE3_G4_OOS_FOLD_MATRIX_20260913.csv`
- Create: `RESULTS/JOB52_STAGE3_G4_OOS_TOURNAMENT_20260913.md`

**Produces:** comparable OOS evidence for Champion and all G4 finalists.

- [ ] For each fold, fit only on earlier data and score the next chronological test period.
- [ ] Report primary event hits on 2020, 2022, 2024 peaks; use 2021 correction as negative/control discrimination.
- [ ] Report first/closest valid lead, extended warning, false-warning episodes/days, warning persistence, whipsaw, and remaining peak-to-trough downside.
- [ ] Report downside-severity ranking/calibration over 20/60/120 sessions where labels are available.
- [ ] Compare against immutable TW-G3/JOB51 baseline.
- [ ] Do not declare a winner yet; pass survivors to robustness.
- [ ] Commit Stage 3 artifacts locally and continue.

### Task 6: Robustness, ablation, and stability

**Files:**
- Create: `RESULTS/JOB52_STAGE4_G4_ROBUSTNESS_20260913.md`
- Create: `RESULTS/JOB52_STAGE4_G4_ROBUSTNESS_20260913.json`

**Produces:** evidence on whether any apparent improvement is structural rather than one-event overfit.

- [ ] Run leave-one-primary-event sensitivity.
- [ ] Run economic-family ablation for each survivor.
- [ ] Measure feature/parameter stability across folds.
- [ ] Measure calibration drift, score monotonicity versus future downside, state occupancy, persistence, and whipsaw.
- [ ] Reject candidates dependent on one exceptional event, one fragile variable, or unstable thresholds.
- [ ] Record whether any candidate is robust enough for decision-mapping study.
- [ ] Commit Stage 4 artifacts locally and continue.

### Task 7: Operational decision mapping study

**Files:**
- Create: `RESULTS/JOB52_STAGE5_G4_DECISION_MAPPING_20260913.md`
- Create: `RESULTS/JOB52_STAGE5_G4_DECISION_MAPPING_20260913.json`

**Produces:** research-only monotone mapping from continuous Safety Score to four display/control states and abstract cap/mode intensities.

- [ ] Freeze strongest surviving continuous score before threshold study.
- [ ] Study Green/Yellow/Orange/Red cutpoints using event lead/false-warning/persistence criteria only.
- [ ] Study monotone pool-cap multipliers and strategy-mode labels as abstract controls, without portfolio PnL or NAV.
- [ ] Require lower Safety Score to never imply a more aggressive cap/mode than a higher score.
- [ ] Record uncertainty and later Job2 validation requirements.
- [ ] Commit Stage 5 artifacts locally and continue.

### Task 8: Terminal synthesis and governance sync

**Files:**
- Create: `RESULTS/JOB52_G4_CONTINUOUS_SAFETY_RESEARCH_20260913.md`
- Create: `RESULTS/JOB52_G4_CONTINUOUS_SAFETY_RESEARCH_20260913.json`
- Modify terminal current-status authority only as required.

**Produces:** one user-decision-ready terminal package, not a canonical model promotion.

- [ ] Summarize each stage and link exact artifacts/hashes.
- [ ] Emit exactly one recommendation token: `G4_RESEARCH_CANDIDATE_READY_FOR_USER_REVIEW`, `G4_RESEARCH_NEEDS_MORE_INFORMATION`, or `G4_RESEARCH_NO_ROBUST_IMPROVEMENT`.
- [ ] If candidate-ready, state exact architecture/features/parameters/mapping and unresolved risks, but do not promote.
- [ ] Verify 2026 exclusion and unchanged canonical TW-G3 engine hash.
- [ ] Run relevant tests, rule audit, workspace hygiene, and Temporary Sweep if required by policy.
- [ ] Synchronize `CENTRAL/CURRENT_STATUS.md` and Next Gate to JOB52 before terminal ACK.
- [ ] Finalize and push only at terminal, then publish matching dispatch ACK.
