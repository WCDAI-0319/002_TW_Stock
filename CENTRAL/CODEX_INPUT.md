status: COMPLETE
task_id: JOB65R-MONSTER50-SOURCE-ROUTE-DECISION-GATE-20260914
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 1ae75286eda4571d4fbd34ea9d1b37938e586be5
dispatch_parent_commit: da07ed725127023afbc3db3be7263a1e33f9345d
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB65R

use_skills: SKILLS/data/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md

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
- RESULTS/JOB64R_MONSTER50_SOURCE_FOUNDATION_CLOSURE_20260914.json

purpose:
Decide the smallest lawful acquisition route for the two exact Monster50 external source gaps left by JOB64R. This is a feasibility/route-decision gate only. Do not purchase, subscribe, contact providers, submit inquiries, bypass access controls, or ingest a large new dataset in this task.

starting_truth:
- Market/0050 source foundation is blocked because retained evidence does not provide complete 2017-2025 versioned listed-market OHLCV plus 0050 benchmark coverage with decision-time availability/vintage controls and accepted CA reconciliation.
- Corporate-action source foundation is blocked because all 111 enumerated strict affected TWT49U events lack one or more entitlement terms needed by the approved CA convention; 70 strict trade-crossing and 250 strict label-crossing paths remain fail-closed.
- D31/D36 formula authority is a separate later gate. Do not design or select formulas here.
- 2026 is sealed.

route_classes_to_evaluate:
A_market_0050:
1. Official free historical route.
2. Official paid historical product/service.
3. Verified non-official fallback consistent with existing source-acceptance policy, if applicable to Monster50.
4. User-supplied licensed/exported data route.

B_CA_entitlement:
1. TWSE / MOPS / TPEx official historical entitlement sources or companion tables.
2. Official paid/archive product where relevant.
3. Verified non-official or vendor fallback only if it can preserve authoritative event terms, provenance, and decision-time semantics under current policy.
4. User-supplied licensed/exported data route.

for_each_route_record:
- exact provider/source/product/endpoint/table identity;
- required fields actually available vs missing;
- period coverage and universe/market coverage;
- historical snapshot/vintage/available_at evidence and revision risk;
- expected PIT status if acquired;
- access method and automation feasibility;
- cost or quote-required status, where publicly identifiable;
- license/internal-use/redistribution constraints relevant to this repo;
- whether access requires user action, credentials, purchase, contract, or manual export;
- smallest proof needed before promotion;
- explicit reason for rejection if route cannot satisfy the frozen contract.

method:
- Reuse existing repo evidence first, including prior official-product feasibility work when directly relevant; RESULTS remains cold/on-demand, so follow only exact pointers needed for these two source gaps.
- Perform bounded current-source/provider verification only where necessary to establish route viability. Do not reopen a broad source-family campaign.
- Do not treat current availability as proof of 2017-2025 PIT history.
- Do not infer missing fields, entitlement terms, or vintage semantics from prices, returns, downstream labels, or later snapshots.
- Distinguish "available today" from "historically replayable with decision-time provenance".

user_authorization_boundary:
- No money may be spent.
- No provider may be contacted and no quote/inquiry submitted.
- No account/login/credential setup may be performed.
- No anti-DDoS/WAF bypass.
- No large/bulk acquisition or canonical promotion.
- If a viable route needs any of those actions, classify it as PAID_OR_USER_AUTH_REQUIRED and state the exact smallest user action/cost/decision needed.

terminal_decision:
Return one overall recommendation and per-source-unit classification using only:
- FREE_ROUTE_AVAILABLE
- PAID_OR_USER_AUTH_REQUIRED
- NO_CREDIBLE_ROUTE

A mixed overall result is allowed in the narrative, but the terminal recommendation must identify the actionable next path without hiding unit-level differences.

acceptance:
- Every credible route for both source units is decision-ready rather than merely named.
- Free routes are called FREE_ROUTE_AVAILABLE only when there is concrete evidence they can satisfy the full frozen contract or a bounded proof path exists without user authorization.
- Paid/user routes state the exact authorization, cost/quote requirement, provider/product, and expected missing proof before purchase.
- NO_CREDIBLE_ROUTE is used only after bounded evidence shows no route meeting the frozen contract under current policy.
- No dataset/model/formula/source is canonically promoted in this feasibility task.
- JOB64R exact blocker counts and CA fail-closed behavior remain unchanged.
- D31/D36 remains deferred until source foundations are actually closed.
- CURRENT_STATUS is updated concisely with the route decision and exact next user/action gate.
- Relevant data checks and workspace hygiene pass or exact blockers are recorded.

outputs:
- RESULTS/JOB65R_MONSTER50_SOURCE_ROUTE_DECISION_GATE_20260914.md
- Optional compact route matrix JSON/CSV if it improves decision clarity.
- CENTRAL/CURRENT_STATUS.md concise terminal sync only.

completion: JOB65R_MONSTER50_SOURCE_ROUTE_DECISION_GATE_COMPLETE | JOB65R_MONSTER50_SOURCE_ROUTE_DECISION_GATE_BLOCKED | JOB65R_MONSTER50_SOURCE_ROUTE_DECISION_GATE_FAILED
