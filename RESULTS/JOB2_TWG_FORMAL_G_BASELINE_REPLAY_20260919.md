# Job2 formal G baseline replay

Task: `JOB2-ROADMAP-CONTINUATION-TRUST-DOCTRINE-RECONCILE-THROUGH-G-20260919`

Scope: formal source/PIT and deterministic G-engine replay only. No alpha,
trade, PnL, NAV, performance, or 2026 strategy outcome was used.

## Candidate input set

- The frozen 67 unchanged conceptual slots retain their prior inputs and
  fail-closed treatment.
- P5.1 is represented by the authorized `P5R.1` release-held reported
  revenue-deterioration breadth at weight 4.8/12.
- P7.5 is represented by the authorized `P7R.1` expanding PIT
  margin-financing balance level at weight 3.2/8; it is distinct from P2.5
  deleveraging velocity.
- P7R.1 has an explicit `valid_to` of 2024-07-11. The as-of join is tested to
  stop carrying a value after that timestamp.

## Formal predicate result

`DATA/derived/job2_g_gate/job2_formal_g_candidate_replay_20260919/readiness/candidate_b_readiness.json`
records:

| Criterion | Result |
| --- | --- |
| Candidate-B row-ready dates | 781 |
| Longest contiguous ready interval | 781 |
| Interval >=252 | pass |
| Complete-year release exists | pass |
| Complete P5/P7 years | 2019–2023 |
| Formal predicate | `RELEASED` |

2017–2018 remain unavailable because the P7 level transform has not completed
its daily PIT warm-up. 2024 after 2024-07-11 and all of 2025 retain P7 `NA`
because its certified source interval ends; these are intentional fail-closed
gaps, not coverage fills.

## Boundary

This establishes a deterministic formal G *baseline Candidate* and authorizes
Stage 1 composition optimization under the active Job2 Contract. It does not
Freeze or release a final Module Version, tune a G parameter, use performance,
or authorize Job2 Blocks B--G. Stage 1 must select and lock composition before
Stage 2 may tune G light-switch sensitivity.
