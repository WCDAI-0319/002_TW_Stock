# Project-wide Forward PIT & Historical Reconstruction Design

Date: 2026-09-14
Status: REVIEW_DRAFT
Authority: user-approved architectural design; not yet canonical project policy

## 1. Problem

The current data gate is too binary for historical research: it can require full historical PIT/vintage evidence that is difficult or impossible to reconstruct for 2017-2025, even when the underlying historical data is independently verifiable and reproducible. At the same time, simply relaxing historical provenance would be unsafe if the same data dependency cannot be prospectively captured in a genuinely PIT-safe way from 2026 onward.

The project therefore needs one project-wide policy that separates:

1. prospective forward PIT capability;
2. historical verified reconstruction;
3. actual forward OOS evidence.

The policy must apply to every currently active/canonical model dependency and indicator, not only Monster50 or the currently selected G/F1 path.

## 2. Core Principle

**Prove the future data chain can live before relaxing the past.**

Historical reconstruction is eligible for relaxation only when the corresponding current/future dependency has a credible free prospective PIT capture path under the project's free-only policy.

A dependency that can be prospectively captured but has no defensible historical reconstruction is a **future-only/shadow candidate**. It must not participate in current 2017-2025 parameter selection, current-model tuning, or current-model performance claims.

## 3. Audit Scope

Build an active canonical dependency graph from current model/module authority down to raw source families. Include every dependency that can materially affect model decisions, execution/accounting, or validation.

Required coverage includes at minimum:

- G: all 69 defined sensors, regardless of whether the current F1 champion directly consumes all 69.
- Monster50: all current dependencies used by Universe, Select, Entry, Profit, Exit, accounting, and evaluation.
- Rapid20: all current challenger dependencies while Rapid20 remains part of the active architecture.
- Crash and Recovery: every active input.
- Allocation/M/Sizing: every input already canonically defined for later jobs, without activating those jobs.
- Execution/accounting foundation: OHLCV, benchmark data where actually required, corporate actions, dated industry, listing/delisting/lifecycle state, trading calendar, and any other active source that changes executable paths or realized accounting.
- Evaluation/benchmark data such as 0050 where used for official comparison or validation.
- Every derived indicator must trace to its raw source dependencies.

Exclude only dependencies that are explicitly deprecated, legacy-only, archived, or outside the current canonical architecture.

## 4. Role Classification

Each dependency must first be classified by role because timing requirements differ.

### 4.1 Decision-time input

Inputs that can change a contemporaneous model decision, including candidate eligibility/ranking, G state, Entry, Exit, Crash/Recovery state, allocation or sizing.

These require prospective PIT capability as a hard prerequisite for formal use.

### 4.2 Execution/accounting input

Inputs used to determine executable fills, corporate-action economics, lifecycle validity, or realized accounting. Their availability must be valid for the time at which the engine uses them; they do not all need to be known at signal-generation time.

### 4.3 Evaluation-only input

Post-outcome inputs such as benchmark comparison, realized returns, MFE/MAE, and other diagnostics. These must be trustworthy, reproducible, and isolated from decision features, but are not required to be known at the original decision timestamp.

## 5. Prospective Forward PIT Audit

Every in-scope dependency receives a Forward PIT Eligibility record with at least:

- model/module owner;
- sensor/indicator/dependency name;
- derived-vs-raw lineage;
- exact provider/source/product/endpoint/table identity;
- free / paid / inaccessible classification;
- required fields and units;
- universe/market coverage;
- publication frequency;
- publication/availability semantics;
- revision and overwrite risk;
- ability to retain immutable raw snapshots;
- acquisition timestamp / published timestamp / conservative available_at rule;
- hash/version/schema evidence;
- missing-day / holiday / outage behavior;
- automation feasibility;
- historical equivalent source;
- historical-forward semantic continuity;
- exact current blocker if not viable.

Forward status is one of:

- `FORWARD_PIT_CERTIFIABLE`
- `FORWARD_PIT_CAPABLE_PENDING_EVIDENCE`
- `FORWARD_PIT_NOT_CAPABLE`
- `PAID_ONLY_OR_EXTERNAL_DEPENDENCY`
- `NOT_REQUIRED`

A currently reachable URL or one successful API call is not sufficient for `FORWARD_PIT_CERTIFIABLE`. Certification requires evidence appropriate to the source frequency that raw snapshots, timing semantics, revision behavior, and schema can actually be preserved prospectively.

## 6. Historical Reconstruction Gate

Historical relaxation is considered only for dependencies whose forward status is `FORWARD_PIT_CERTIFIABLE` or, if explicitly allowed by later policy, `FORWARD_PIT_CAPABLE_PENDING_EVIDENCE` with a bounded proof plan.

Historical data must never be relabeled `PIT_CERTIFIED` solely because it is currently verifiable. Instead, qualifying history receives a separate status such as `HISTORICAL_VERIFIED_RECONSTRUCTION`.

Minimum historical requirements:

- independently verifiable source or source family;
- sufficient period/universe coverage for the claimed analysis;
- explicit schema and units;
- deterministic replay;
- immutable artifact/hash where retained;
- no future-derived fields in decision inputs;
- conservative availability rule where exact historical publication timestamp is unavailable;
- defensible semantic mapping to the prospective forward source;
- known gaps/censoring explicitly quantified;
- no inference of missing source truth from downstream performance.

For low-revision-risk daily market data, exact historical publication timestamps need not be reconstructed when a conservative rule such as `day t close -> earliest usable at t+1` is sufficient to eliminate lookahead.

Corporate-action economic terms, dated universe/industry state, and other high-semantic-risk data may still require stricter path-level fail-closed behavior; missing entitlement terms must not be inferred.

## 7. Historical/Forward Outcome Matrix

Each dependency ends in one of these operational states:

1. **Forward PASS + Historical PASS**
   - eligible for current formal historical research and future prospective use.

2. **Forward PASS + Historical reconstructed PASS**
   - eligible for current historical research under `HISTORICAL_VERIFIED_RECONSTRUCTION` caveats and future prospective use.

3. **Forward PASS + Historical FAIL**
   - `FORWARD_ONLY_SHADOW`.
   - may be prospectively collected for a future model/version.
   - may not enter current 2017-2025 parameter selection, tuning, or current-model claims.

4. **Forward FAIL**
   - cannot be a formal current model input under the free-only policy, regardless of historical attractiveness.
   - historical archaeology should stop unless separately justified for forensic research.

## 8. Special Rule for G

All 69 G sensors must be audited individually.

Current F1 direct dependency minimization does not exempt unused sensors from the project-wide prospective feasibility audit because later G versions may legitimately reactivate them. However, forward feasibility alone does not authorize them for the current F1 or any current model.

Only sensors that pass the historical gate may participate in current 2017-2025 G model research. Forward-only sensors remain future-version candidates.

## 9. 2026 and Forward OOS

The existing 2026 strategy holdout remains sealed. This audit may inspect source availability, schemas, raw-source timestamps, and retained provenance evidence, but must not inspect or use 2026 strategy outcomes for model selection or tuning.

The audit must distinguish:

- `LIVE_FORWARD_CAPABILITY`: whether a dependency can be captured prospectively from now onward;
- `2026_HOLDOUT_PIT_COVERAGE`: whether contemporaneous source/provenance evidence already exists for the sealed 2026 holdout interval.

A source becoming capturable today must never retroactively certify earlier 2026 data.

If the sealed 2026 interval lacks contemporaneous PIT evidence, it may later be classified only under the appropriate reconstructed-evidence status. True prospective OOS begins from the first date on which the project actually captures and preserves PIT-certified inputs.

## 10. Non-negotiable Anti-leakage Rules

This policy does not relax:

- no future labels/outcomes in decision-time feature construction or parameter selection;
- no downstream-performance inference of missing source truth;
- no static present-day universe/industry backfill into historical dates;
- no guessed corporate-action entitlement terms;
- no use of sealed 2026 outcomes for tuning;
- no censor flag as an alpha feature;
- reproducible formulas/protocols/artifacts with hashes;
- explicit isolation of evaluation-only outcomes from decision inputs.

## 11. Canonical Outputs Required from Implementation

Implementation should create project-wide canonical artifacts, not model-specific one-offs:

1. Active canonical dependency graph.
2. Project-wide Forward PIT Eligibility Matrix.
3. G69 complete sensor submatrix.
4. Historical Reconstruction Eligibility Matrix.
5. Historical-forward semantic continuity matrix.
6. Exact blocker list for free-only policy.
7. Prospective capture plan for every forward-viable dependency.
8. A concise CURRENT_STATUS sync that names which model research lanes may resume and which remain blocked/shadow-only.

## 12. Effect on Existing Work

- JOB67R remains valid terminal evidence for the research protocol it actually executed, but it does not override this new project-wide source policy once implemented.
- No existing research result is deleted merely because its source tier changes.
- No model is automatically promoted or invalidated by this audit; the audit determines which inputs can support future formal work and which historical results require caveats.
- No Job2+ execution, portfolio/NAV work, model retuning, or 2026 outcome use is authorized by this design.

## 13. Acceptance Criteria

The architecture is ready to govern later work only when:

- every active canonical dependency is inventoried and role-classified;
- all 69 G sensors appear explicitly;
- every dependency has a forward status with evidence or exact blocker;
- historical relaxation is evaluated only after forward feasibility;
- forward-only/historical-fail items are quarantined from current model selection;
- historical exact-publication-time requirements are relaxed only where a conservative timing rule is sufficient and semantic/revision risk is controlled;
- the free-only policy is preserved;
- the sealed 2026 outcome boundary is preserved;
- canonical authorities are synchronized before subsequent dispatch relies on the new policy.
