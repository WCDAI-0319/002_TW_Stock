# JOB76R M50-B D20-Inspired Same-Lineage Refinement

Task: `JOB76R-M50-B-D20-INSPIRED-SAME-LINEAGE-REFINEMENT-20260915`

Status: `COMPLETE`  
Recommendation: `JOB76R_D20_INSPIRED_REFINEMENT_RECOMMENDED`

## Scope

This is 2017-2025 research-only fine-tuning under the frozen Monster50 next-open/+50%-within-20-code-session label and existing CA fail-closed censoring.  The D20 mapping is an explicitly labelled reference-only research prior: on every decision date, industries are sorted by `industry_rs20` descending, ties break by ascending industry code, ranks 1–10 receive 1.10 through 1.01, and all later ranks receive 1.00.  It is not claimed as the recovered original D20 ledger.

All 16 bounded configurations were frozen in `configuration_grid_pre_outcome.csv` before labels were read.  No mandatory Top-K/day cap, 2026 data, Rapid20 merge, exit/NAV work, or formal source/PIT change was used.

## Direct answers

1. **Value beyond JOB74 percentile multipliers:** yes, for bounded research.  The leading soft-rank configuration beats JOB74's closest precision-focused P80 hybrid in both precision and 1-session-gap Monster-episode recall.
2. **Soft weighting trade-off:** yes. `B_SOFT_W0.5_S3.50` reaches 4.4616% precision and 20.8700% episode recall, versus P80's 4.3692% and 17.1972%.  It has 142,371 CA-admissible observations versus P80's 118,053, so the gain is not a tiny-sample result.
3. **B industry>=median hard gate:** it helps precision when retained; removing it expands coverage but does not uniformly improve the frontier.  The relaxed family creates a useful high-coverage branch, not a wholesale replacement.
4. **Frontier extension:** Family B soft weighting meaningfully extends the JOB74 precision-focused branch.  Family C relaxation extends the coverage branch: `B_RELAX_W1_S2.50` reaches 50.51% episode recall, but precision falls to 2.3938% at 958,670 CA-admissible observations.
5. **Research decision:** retain uncapped M50-B as the parent reference and keep `B_SOFT_W0.5_S3.50` as the leading same-lineage research candidate.  Do not promote either to a formal model or release lane.

## Key comparison

| Selector | CA-admissible | Positives | Precision | Date-code recall | Episode recall (gap=1) |
| --- | ---: | ---: | ---: | ---: | ---: |
| M50-B capped reference | 9,229 | 1,002 | 10.8571% | 1.8174% | 4.0616% |
| M50-B uncapped parent | 484,023 | 14,354 | 2.9656% | 26.0348% | 36.2955% |
| JOB74 P80 hybrid | 118,053 | 5,158 | 4.3692% | 9.3554% | 17.1972% |
| **JOB76 soft W0.5 / score 3.50** | **142,371** | **6,352** | **4.4616%** | **11.5210%** | **20.8700%** |
| JOB76 relaxed W0.5 / score 3.50 | 143,589 | 6,391 | 4.4509% | 11.5918% | 20.9996% |
| JOB76 top-3 industry diagnostic | 93,887 | 3,874 | 4.1262% | 7.0265% | 12.8331% |

The leading soft candidate's positive codes number 784; its median first-hit lead time remains 13 sessions.  Its five largest point-in-time industry shares are codes 24 (17.77%), 28 (11.19%), 26 (10.06%), 25 (8.64%), and 22 (8.09%).  Concentration is disclosed in the machine table and remains a research caveat.

All 6,352 positives are necessarily contained in the uncapped B parent.  Relative to the capped B reference, 5,558 are incremental; relative to JOB74 P80, 1,500 are incremental.  These overlap counts are descriptive outcomes under the frozen label, not a claim of independence from the parent family.

## Sensitivity and frontier

The local score-3.00/3.50 region is stable in direction: soft W0.5 moves from 3.5971% precision / 27.2361% episode recall at 3.00 to 4.4616% / 20.8700% at 3.50.  The relaxed W0.5 counterpart moves from 2.9735% / 36.2091% to 4.4509% / 20.9996%.  These are coverage/precision trade-offs, not a single isolated optimum.  The complete multiobjective frontier, all grid rows, candidate-day distribution, CA results, lead-time quantiles, positive overlap, yearly density, and episode sensitivities are retained under the JOB76R derived directory.

## Boundaries

The candidate is `RESEARCH_ONLY_PENDING_PRICE_CERTIFICATION`; it does not alter M50-B's formal semantic identity, source certification, current production status, or the sealed 2026 forward validation.  The historical D20 numerical ledger remains unrecovered per JOB75R.

`JOB76R_M50_B_D20_INSPIRED_SAME_LINEAGE_REFINEMENT_COMPLETE`
