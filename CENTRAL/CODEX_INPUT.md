status: COMPLETE
task_id: JOB66R-MONSTER50-FREE-ONLY-RESEARCH-BOUNDARY-20260914
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 6cf5200e8dfdc8e2b3ecc3b1ebdd9e868fe8bb2d
dispatch_parent_commit: 8ad3f1c324ed90bbad10f00b048690ebeac75698
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB66R

use_skills: SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md, SKILLS/research/SKILL.md

authority:
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/ROADMAP.md
- CENTRAL/WORKSPACE_POLICY.md
- MODEL/MODULE_CONTRACTS.md
- MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json
- MODEL/Monster50/MONSTER50_CA_PATH_CONVENTION.md
- DATA/DATA_CATALOG.md
- DATA/SOURCE_MANIFEST.md
- RESULTS/JOB64R_MONSTER50_SOURCE_FOUNDATION_CLOSURE_20260914.md
- RESULTS/JOB65R_MONSTER50_SOURCE_ROUTE_DECISION_GATE_20260914.md

target:
Implement the user-approved free-only Option A boundary for Monster50: continue Job1 research without weakening the formal source/PIT contract. Paid routes are closed by user policy. The source foundations remain formally blocked, but they must no longer prevent clearly labeled research-only D31/D36 work that respects explicit proxy/censoring restrictions.

core_decision:
- User policy: FREE_ONLY. Do not purchase, quote, inquire, create paid accounts, accept paid-product terms, or request paid delivery.
- Preserve the existing formal Monster50 dependency manifest requirements unchanged for formal freeze/release: raw_market_and_benchmark and corporate_action_price_convention remain CURRENT_REQUIRED, gate_required=true, PIT_CERTIFIED requirements remain intact.
- Do not relabel any PIT_PROXY_RESEARCH_ONLY/PIT_AMBER/PIT_UNVERIFIED data as PIT_CERTIFIED.
- Create one explicit canonical Monster50 research-boundary authority (prefer a focused MODEL/Monster50 file rather than weakening the formal dependency manifest) stating what research may proceed and what conclusions remain forbidden.

research_lane_allowed:
- Retained market/0050 proxy data may be used only for RESEARCH_ONLY / PIT_PROXY_RESEARCH_ONLY D31/D36 protocol development and deterministic candidate-stream experiments.
- Corporate-action handling must remain censored/fail-closed under the existing convention. Every strict entitlement-crossing path lacking source-complete terms remains excluded/fail-closed; current known residuals include 111 source-missing events, 70 strict trade-crossing paths, and 250 strict label-crossing paths.
- Use only CA-safe/non-crossing paths already allowed by the existing CA convention. Do not infer missing cash dividend, free-share, paid-rights ratio, subscription price, or any other entitlement term.
- Dated-industry PASS remains usable. Monthly revenue remains optional. Rapid20 remains independent.
- 2017-2025 only. 2026 remains sealed.

research_lane_forbidden_claims:
- No formal PIT certification.
- No canonical production/freeze/release promotion.
- No claim that the full historical universe/performance is unbiased or fully CA-safe.
- No Job2 portfolio/allocation/NAV authorization.
- No source-gap closure claim.
- No use of censored/excluded paths as negative/positive evidence for formula selection.
- No downstream performance/labels to infer missing source truth.

D31_D36_handoff:
- This job does NOT design/select/optimize a D31/D36 formula.
- It must define the exact admissible research input boundary and output labeling so a later separately authorized D31/D36 transparent, outcome-independent formula protocol can proceed lawfully in RESEARCH_ONLY mode.
- The later D31/D36 protocol must remain independent of future labels/outcomes and must surface all proxy/censoring caveats in every research result.

formal_vs_research_status:
- Keep one clear dual-status model: FORMAL source gate remains BLOCKED; RESEARCH lane is AUTHORIZED_FREE_ONLY_WITH_CENSORING if and only if the boundary can be expressed without contradicting current authority.
- Do not create a second competing dependency manifest. If a sidecar research-boundary file is created, it must explicitly defer formal gate ownership to CURRENT_REBUILT_DEPENDENCY_MANIFEST.json and CA accounting semantics to MONSTER50_CA_PATH_CONVENTION.md.
- CURRENT_STATUS should state concise operative truth: paid routes closed by user policy; formal source foundations blocked; research-only lane authorized under explicit proxy/censoring limits; next gate is a separately authorized transparent D31/D36 research protocol.

boundaries:
- No new source acquisition campaign.
- No paid source action of any kind.
- No D31/D36 formula selection or parameter tuning in this task.
- No Profit/Exit optimization, G/F1 tuning, Rapid20 research, allocation/NAV/PnL, Job2+, or 2026 access.
- No weakening of PIT/source/CA formal requirements.
- No broad repo rescan or unrelated cleanup.

acceptance:
- Formal Monster50 dependency gates remain unchanged and still block formal freeze/release.
- A single explicit canonical research-boundary authority defines the free-only proxy/censored lane and its forbidden claims.
- The 111 CA source-missing events, 70 strict trade paths, and 250 strict label paths remain fail-closed/excluded; no entitlement is inferred.
- Research-only market/0050 proxy use is explicitly labeled and cannot be mistaken for PIT_CERTIFIED evidence.
- Paid routes are recorded as closed by user policy without deleting their historical evidence.
- CURRENT_STATUS is concise/replace-not-append and identifies the next gate as transparent, outcome-independent D31/D36 research protocol under the new boundary.
- Relevant focused checks/workspace hygiene pass or exact blockers are recorded.
- Terminal recommendation is exactly one of:
  MONSTER50_FREE_ONLY_RESEARCH_BOUNDARY_READY
  MONSTER50_FREE_ONLY_RESEARCH_BOUNDARY_BLOCKED

outputs:
- MODEL/Monster50/MONSTER50_FREE_ONLY_RESEARCH_BOUNDARY.md (preferred unless an existing exact owner is better)
- RESULTS/JOB66R_MONSTER50_FREE_ONLY_RESEARCH_BOUNDARY_20260914.md
- CENTRAL/CURRENT_STATUS.md concise terminal sync
- Update other canonical files only if strictly required to prevent authority conflict; do not weaken formal dependency gates.

completion: JOB66R_MONSTER50_FREE_ONLY_RESEARCH_BOUNDARY_COMPLETE | JOB66R_MONSTER50_FREE_ONLY_RESEARCH_BOUNDARY_BLOCKED | JOB66R_MONSTER50_FREE_ONLY_RESEARCH_BOUNDARY_FAILED
