# Job4.5 G-gated Dynamic Top-K / 50%-CAGR architecture challenger reopen

status: USER_AUTHORIZED_REOPEN
task_id: JOB4_5-G-GATED-DYNAMIC-TOPK-50CAGR-ARCH-REOPEN-20260929
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
mainline_job: JOB4_5
reopen_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

## User correction and authorization

On 2026-09-29 the user explicitly corrected a prior assumption and authorized this architecture challenger.

There is NO user rule stating "YELLOW / ORANGE per-stock target ceiling = 1%". Any inherited 1% replay/candidate ceiling is prior candidate-specific evidence only and MUST NOT be treated as user policy, hard governance, or a constraint on this challenger.

The user authorizes a new Job4.5 architecture challenger:

> At any time, hold only the currently most worthwhile 0-5 stocks. G determines how many positions may be active: safer environment -> more slots; less-safe environment -> fewer slots; sufficiently unsafe/RED -> zero positions is allowed. Ranking/conviction determines which stocks receive those slots and capital.

This is an authorized architecture-level research change within Job4.5. It does not Freeze or replace V4 unless measured evidence later supports a separate user decision.

## Primary objective

The strategy is a long-horizon investment model.

SOLE ranking KPI:
- maximize full 2017-2025 compounded terminal wealth / same-chain geometric return.

The user's performance aspiration is approximately 50% CAGR. Treat 50% as a research target/gap-decomposition reference, NOT a guaranteed threshold and NOT permission for hindsight/leakage/overfit.

Diagnostics/guards such as MDD, yearly returns, turnover, idle cash, 0050, cost sensitivity and tracking do not form a weighted objective.

## Dynamic Top-K architecture

Research a persistent-slot portfolio, not daily full-target rebalance:

1. G-GATED SLOT COUNT
   - K(G) must be monotone with safety and bounded 0 <= K <= 5.
   - RED / zero-G permits K=0.
   - Do not hard-code one mapping without neighborhood comparison.
   - G retains its portfolio-level total exposure meaning; K controls concentration/slot count.

2. GLOBAL DECISION-TIME RANKING
   - When a slot is available, choose the highest-ranked lawful candidate from the full current eligible universe using only decision-time/PIT-safe evidence.
   - Reuse existing V4 / Conviction / I x M / ret20 / tier / repeat evidence before inventing new alpha.
   - No hindsight realized-return rank may enter live selection.

3. CAPITAL ALLOCATION
   - Invest available exposure into the active Top-K rather than spreading target weights over a broad universe.
   - Compare simple equal allocation versus bounded conviction-weighted allocation and any retained lawful allocation prior.
   - No inherited 1% per-stock ceiling applies unless independently justified as a tested challenger; it is not user policy.
   - Explicitly measure idle cash decomposition: cash required by G versus cash left unused despite G capacity.

4. PERSISTENT HOLD / REFILL
   - Do not rerank-and-rebalance the entire Top-K every day.
   - Existing holdings persist until a lawful exit, G slot contraction, or meaningful challenger replacement.
   - When a slot opens, refill from the current global ranking subject to G and action budget.

5. BAD-STOCK EARLY EXIT
   - Reuse retained BACK/lifecycle/deterioration evidence first.
   - Test residual decision-time deterioration capable of removing weak holdings earlier, especially where 2024/2025 diagnostics show capital persistence in losers.
   - No calendar-year live feature.

6. CHALLENGER REPLACEMENT
   - A new candidate may replace the weakest acceptable holding only when its decision-time advantage exceeds a tested replacement hurdle.
   - This prevents rank jitter/churn while allowing exceptional new opportunities to displace mediocre holdings.
   - Test replacement interaction with K(G), allocation and early exit.

## Human action constraint

The user's operational reason is limited human execution capacity.

- HARD MAXIMUM = 10 TOTAL HUMAN ACTIONS per trading day.
- Count entries, exits, G reductions, lifecycle/risk exits, replacements, Add/Reduce and profit-taking if a human order is required.
- Do NOT exclude "mandatory" actions from this total.
- With at most five positions, a full five-sell/five-buy rotation is the absolute 10-action envelope; prefer substantially fewer through persistence/refill rather than daily rotation.
- Report max / p95 / mean total actions/day and days >10. Any candidate with max >10 is invalid.

## 50%-CAGR gap decomposition

Use the new architecture as the main challenger and quantify where the gap from incumbent performance toward the ~50% aspiration comes from.

At minimum decompose and interact:
- opportunity/selection quality;
- capital utilization (G-required cash vs avoidable idle cash);
- concentration / allocation into best-ranked names;
- winner persistence / holding;
- loser early exit;
- challenger replacement;
- Action10 constraint.

Produce bounded ceiling/ablation evidence using lawful decision-time variants. Oracle/hindsight may be used only as clearly labeled diagnostic upper bounds, never as a candidate/live rule.

The key question is not "did one parameter improve 0.x pp?" but:
- how much compounded wealth is lost at each layer;
- whether Dynamic Top-K materially changes the architecture ceiling;
- if the result remains far below the aspiration, whether the residual bottleneck is upstream alpha/selection rather than allocation/lifecycle.

## Required comparisons

Preserve and compare at least:
- fixed V4 research baseline;
- A10_Q90_D10_ADV25 as the prior Action10 incumbent evidence;
- naive/persistent Dynamic Top-K controls;
- serious K(G) / allocation / exit / replacement integrated survivors.

2024 and 2025 are primary failure-diagnostic cohorts; 2019 is a non-target diagnostic. No year-specific rule or tuning.

Use the existing central research cost convention for primary ranking and retain 5/10/25-bps sensitivity for serious survivors. Exact same-day market capacity/order-book/fill remains external production uncertainty and is not a research gate.

## Search design and interaction

This task has multiple interacting architecture dimensions. Use a coordinator-led decomposition with up to three independent read/research workers only where scopes do not mutate the same files:
- Worker A: K(G), capital utilization/concentration and allocation neighborhood.
- Worker B: persistent hold, early exit and challenger replacement using retained lifecycle evidence.
- Worker C: 50%-CAGR gap/ceiling attribution and non-hindsight diagnostic upper bounds.
- Coordinator: shared definitions, fixed carrier, interaction/factorial design, integrated replay, deterministic guards, candidate selection and governance synchronization.

Workers must reuse retained evidence and return compact artifacts; coordinator owns integration. Do not create parallel conflicting implementations.

## Boundaries

- Preserve V4 as incumbent/champion evidence; architecture challenger may differ in portfolio construction but may not silently rewrite V4 history.
- No 1% YELLOW/ORANGE per-stock user ceiling.
- No leverage; preserve G/RED portfolio-level safety semantics.
- Continuous fractional-equivalent research accounting remains authorized.
- No paid execution data or exact market-capacity hard gate.
- No 2026 outcomes.
- No Freeze/production.
- No Job5/6.
- No calendar-year identity as a live rule.
- Closed research must be reused from RESEARCH_KNOWLEDGE_REGISTRY/retained evidence; do not rerun generic FRONT/MIDDLE/BACK/Select/Allocation/lifecycle merely under new labels.
- No hindsight MFE/perfect-exit/live realized-return features.

## Completion

Continue autonomously through the same Job4.5 envelope.

Terminal package must:
1. identify the highest full-horizon compounded-wealth lawful Dynamic Top-K survivor under total-actions/day <=10;
2. compare it with V4 and prior Action10 incumbent on the same compound-return convention;
3. report K(G) mapping, allocation rule, persistence/exit/replacement rule and exact action semantics;
4. report idle-cash decomposition into G-required versus avoidable unused capacity;
5. report 2024/2025 causal attribution and 2019 non-target behavior;
6. report 50%-CAGR gap decomposition / architecture ceiling evidence without claiming the target is guaranteed;
7. run deterministic PIT/leakage/G/RED/cash/accounting/no-2026 guards, independent semantic review and terminal Jev ranking after deterministic filtering when available;
8. stop at the user gate before any Freeze/production/Job5/6/2026 transition.

Do not stop merely because the challenger misses 50% CAGR. Stop only for a genuine reserved user decision or terminal evidence-backed blocker after productive in-envelope paths are exhausted.
