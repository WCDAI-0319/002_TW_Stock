status: COMPLETE
task_id: GOV78R-WORKFLOW-SKILL-INTEGRATION-V2-20260919
task_class: code_workflow
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 90827328ec595d1bc28c7f1a8e4fcf85764a6cf4
dispatch_parent_commit: f83839f8a6128746fced925ecde7122db0cd3a44
mainline_job: JOB2
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: SKILLV2
use_skills: SKILLS/backup/SKILL.md,SKILLS/rule_audit/SKILL.md,SKILLS/workspace-hygiene/SKILL.md

objective:
Refactor the existing TW_Stock workflow/skills into a coherent v2 in which project-local TW_Stock skills are the authoritative project-specialized procedures and Matt/global skills are methodology sources/supporting methods. Do not add new domain skills or duplicate validation/optimization concepts. Reconcile Candidate/Freeze semantics and simplify routing so future Job2+ work uses one consistent workflow.

user-approved_design:
1. Project-local TW_Stock skills are specialized versions for this project. Absorb useful Matt methodology into them rather than creating parallel domain skills.
2. Do NOT add domain skills such as model_bug, model_optimization, candidate_validation, portfolio_evaluation, or similar aliases.
3. Candidate is one unified concept. Inside an active Job Contract, AI may autonomously create, modify, validate, compare, combine, retain, replace, and reject Candidates. Candidate creation/promotion/validation is not itself a user gate.
4. Freeze remains user-owned. Cross-Job transition and irreducible material trade-offs remain user-owned.
5. Validation and Performance are distinct:
   - validation = structural/reproducibility/version/dependency/PIT/trust integrity of Candidate or Freeze state.
   - performance = performance evaluation of a fixed Candidate/package without tuning.
6. profit_sum = stacked portfolio/yearly-reset comparison. In Job2 its primary result is each calendar year 2017-2025 independently starting with NT$1,000,000 and reporting year-end value/return. MDD, utilization, idle cash, turnover, missed upside, crash/recovery diagnostics, etc. explain the primary result; they do not replace it.
7. optimize = Candidate search/optimization. Job2 B-G may recursively cross-compare, backtrack, retune and recombine within Job2 ownership using full-stack evidence. Job1 frozen Select/Entry/Profit/Exit remain untouched; Job4 retains G-conditioned changes that cross back into frozen Job1 alpha.
8. Matt/global methods are HOW-support:
   - diagnosing-bugs method when a domain workflow hits a bug;
   - TDD for applicable code changes;
   - code-review before accepting material implementation;
   - improve-codebase-architecture for architecture review;
   - planning methods (wayfinder/grill/questionnaire/to-spec) remain GPT/coordinator-side for material Job planning and must not be automatically recreated as Codex HITL.
9. Do not expand the skill taxonomy merely to represent task categories. Router chooses/supports existing project skills and global execution methods; it does not invent new domain skills.

required_work:
A. PRE-CHECK / BACKUP
- Incremental read only: WORKSPACE_POLICY, ACTIVE_JOB_CONTRACT, SKILL_ROUTING_POLICY, MODEL/ARCHITECTURE lifecycle section, existing SKILLS/* exact files touched, relevant router/dispatch tests.
- Use the existing backup skill before modifications and preserve required backup/history structure.
- Identify all current semantic conflicts specifically around Candidate, managed Candidate, user-approved Candidate, frozen candidate, Performance-vs-Validation ownership, and Codex-side planning meta-skill routing.

B. PROJECT SKILL INTEGRATION
Update existing skills minimally and concretely; no new skill directories.

SKILLS/optimize/SKILL.md:
- Keep PIT-safe, baseline/champion, cross-year robustness and reproducibility requirements.
- Add explicit hypothesis/success-criteria/baseline discipline and small attributable experiment discipline.
- One experimental delta/block at a time may remain a method for attribution, but must NOT prohibit Job2 recursive B-G optimization across iterations/full-stack feedback.
- Job2 may reopen any Job2-owned B-G block based on full-stack evidence; Job1 freeze remains hard boundary.
- Candidate results remain Candidates; Candidate creation does not require user approval.
- Performance/profit_sum/validation have distinct downstream roles; optimize itself does not Freeze or Release.
- When code defects occur, apply diagnosing-bugs/TDD/code-review methodology without creating a new project bug skill.

SKILLS/validation/SKILL.md:
- Remove the requirement that a Candidate must first be user-approved.
- Candidate profile may run for any Candidate created within an authorized active Job Contract.
- Validation owns structure, reproducibility, exact definition/parameters, Module Version transaction where applicable, dependency equality, PIT/trust/reference integrity, audits/CI.
- Candidate validation must not imply Freeze/current adoption.
- Preserve unambiguous current/frozen truth even when LATEST_MODEL points to a latest snapshot containing Candidates.
- Freeze profile still requires explicit user approval and strict trust requirements.
- Do not duplicate performance evaluation responsibilities.

SKILLS/performance/SKILL.md:
- Change from "frozen candidate" validation wording to evaluation of a FIXED Candidate/package without tuning.
- Candidate need not already be Freeze.
- Performance owns trade/performance metrics, yearly tables, robustness/sensitivity/attribution where applicable; it does not own structural Candidate validation, promotion, Freeze, Release, or parameter tuning.
- Preserve 2026 seal before Job5 and PIT/source/comparison-basis disclosure.
- Clarify handoff: performance evidence informs Candidate comparison and final user Freeze decision; it does not itself Freeze.

SKILLS/profit_sum/SKILL.md:
- Keep stacked-trade/portfolio aggregate distinct from non-stacked Performance.
- Make YEARLY_RESET the explicit Job2 primary comparison basis unless a task explicitly authorizes another basis.
- For Job2, primary output is year-by-year: start capital (default NT$1,000,000), year-end value, yearly return for 2017-2025.
- Secondary diagnostics include MDD, utilization, idle cash, turnover, exposure/opportunity loss and relevant crash/recovery costs where available.
- profit_sum reports/evaluates; it does not tune, validate model structure, Freeze, or Release.

Review SKILLS/research/SKILL.md and SKILLS/data/SKILL.md only for a SMALL targeted integration if necessary to absorb clearly useful primary-source/hypothesis/reproducibility methodology. Do not rewrite them merely for style.
Review SKILLS/release/SKILL.md only for consistency with Candidate -> validation/performance -> user Freeze -> release semantics; edit only if an actual conflict exists.

C. AUTHORITY RECONCILIATION
- Reconcile CENTRAL/WORKSPACE_POLICY.md, CENTRAL/ACTIVE_JOB_CONTRACT.json, and MODEL/ARCHITECTURE.md lifecycle wording only as needed so they agree:
  Candidate autonomous inside active Job; Freeze user-owned; no "managed Candidate" special user-gated lifecycle remains.
- Do NOT change functional module topology, Job1 frozen model rules, G formula/state semantics, Job2 source gate, Roadmap ownership, or 2026 seal.
- Candidate remains distinct from Freeze/current. Preserve existing Module Version snapshot architecture unless a semantic contradiction requires a minimal wording repair.
- If historical/result files contain old "managed Candidate" wording, leave them as historical evidence unless they are incorrectly presented as current authority.

D. ROUTER V2 SIMPLIFICATION
Update CENTRAL/SKILL_ROUTING_POLICY.json and tooling/tests only as needed:
- project-local TW_Stock skill is the primary domain procedure when explicitly selected by dispatch/use_skills or an existing project-primary mapping.
- global Matt skills are supporting methodology, not duplicate domain owners.
- GPT/coordinator planning chain must not be auto-routed as a Codex execution HITL flow.
- Avoid adding new domain task classes solely to mirror optimize/validation/performance/profit_sum.
- Preserve current bug/code execution support where useful: diagnosing-bugs/TDD/implement/code-review may remain global support methods.
- Preserve architecture-review behavior.
- Prefer backward compatibility: if legacy task_class identifiers are referenced by tests/tooling, retain the identifiers but mark/route them consistently rather than creating another taxonomy.
- Keep router understandable from the file itself with concise comments/fields; avoid an elaborate ontology.

E. WORKFLOW CONTRACT
Make the normal model-research lifecycle explicit and concise:
research/data -> optimize -> Candidate -> validation -> profit_sum/performance as applicable -> iterate optimize if evidence warrants -> finalist Candidate(s) -> GPT coordinator review -> USER Freeze -> validation Freeze profile -> release.
Notes:
- Not every task needs every skill.
- profit_sum is the Job2 stacked/yearly-reset lens; performance is fixed-Candidate performance evaluation.
- Validation is integrity/governance, not a performance synonym.
- Matt methods are embedded/supporting HOW, not a parallel lifecycle.

F. TESTS / AUDIT
Add or update focused regression tests so at minimum:
- Candidate validation does not require user approval.
- Freeze still requires explicit user approval.
- performance does not require already-Frozen status and cannot tune/promote.
- optimize does not prohibit Job2 recursive B-G iteration but preserves Job1 frozen boundary.
- profit_sum Job2 YEARLY_RESET primary output contract is explicit.
- router does not automatically recreate GPT planning questionnaire flow on Codex side.
- no new duplicate domain skill directories/classes were introduced.
Run relevant unit tests, rule audit, repository ownership audit, model/reference/dependency audits as applicable, git diff --check, and workspace hygiene.
Fix in-envelope failures autonomously.

output:
RESULTS/GOV78R_WORKFLOW_SKILL_INTEGRATION_V2_20260919.md

completion:
GOV78R_WORKFLOW_SKILL_INTEGRATION_V2_COMPLETE
GOV78R_WORKFLOW_SKILL_INTEGRATION_V2_BLOCKED
GOV78R_WORKFLOW_SKILL_INTEGRATION_V2_FAILED

interruption_rule:
This is an already-approved governance/skill integration. Do not PENDING for wording choices, ordinary test failures, router compatibility repairs, or documentation reconciliation. PENDING only if an unavoidable change would alter functional model topology, Job1 frozen model semantics, Job2 G/source release criteria, 2026 seal, or another user-reserved boundary. Otherwise repair/recheck/continue through exact-SHA CI and terminal ACK.
