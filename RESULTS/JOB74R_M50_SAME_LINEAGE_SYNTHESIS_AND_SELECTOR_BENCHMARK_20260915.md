# JOB74R M50 Same-Lineage Synthesis and Selector Benchmark

Task: `JOB74R-M50-SAME-LINEAGE-SYNTHESIS-AND-SELECTOR-BENCHMARK-20260915`

Status: `COMPLETE`  
Recommendation: `JOB74R_M50_LINEAGE_RESEARCH_INCONCLUSIVE`

## Scope and controls

This is a research-only 2017-01-01 through 2025-12-31 diagnostic.  It preserves the frozen Monster50 label: signal at *d*, next-session open entry, a +50% future high within the following 20 code sessions, with source-missing corporate-action paths fail-closed censored.  No 2026 price was read.  All five hybrid configurations were written to `hybrid_configurations_pre_outcome.csv` before any outcome labels were materialized.

The full positive mother set contains 55,305 date-code labels before the CA screen and 55,134 CA-admissible labels after it; 171 positive paths are censored.  The selector union frozen before evaluation was 496,472 date-code rows.

## Lineage finding

The original D20 industry-multiplier concept survives as historical lineage only.  `MODEL/Monster50/RUN1_FINAL_SELF_CONTAINED_SPEC.yaml` identifies it as superseded and does not preserve a numerical multiplier ledger.  JOB74R therefore does **not** invent a missing legacy factor.  Instead it evaluates a bounded, explicit same-lineage family against uncapped M50-B:

`M50-B confirmation_count × (1 + strictly-prior industry_rs20 percentile)`.

The historical D23/D30/D31/D36 chain remains a legitimate independently outcome-tuned archival benchmark, not an invalid one.  Its exact D31/D36 reconstruction is recorded as 59 entries in `RESULTS/JOB_1_MONSTER50_INCUMBENT_RECOVERY.md`, but the archival D24 candidate ledger required to rerun those 59 labels is not checked into the active authority paths.  Consequently it is reported as an unreproducible archival comparator, not replaced by a new rule.  `D31D36_REBUILT_INDEPENDENT` below is separately labelled as the existing outcome-independent reconstruction and is not substituted for that archival fine-tuned comparator.

## Selector results

| Selector | CA-admissible | Positives | Hit rate | Date-code recall | Median lead sessions |
| --- | ---: | ---: | ---: | ---: | ---: |
| M50-B capped reference | 9,229 | 1,002 | 10.8571% | 1.8174% | 13 |
| M50-B uncapped | 484,023 | 14,354 | 2.9656% | 26.0348% | 13 |
| Hybrid P50 / score 3.5 | 369,398 | 12,186 | 3.2989% | 22.1025% | 13 |
| Hybrid P60 / score 4.0 | 206,673 | 7,799 | 3.7736% | 14.1455% | 13 |
| Hybrid P70 / score 4.5 | 164,859 | 6,534 | 3.9634% | 11.8511% | 13 |
| Hybrid P80 / score 5.0 | 118,053 | 5,158 | 4.3692% | 9.3554% | 13 |
| Hybrid P90 / score 5.5 | 65,614 | 3,435 | 5.2352% | 6.2303% | 13 |
| D31/D36 rebuilt independent | 9,295 | 88 | 0.9467% | 0.1596% | 13 |
| Rapid20 cross-label only | 9,364 | 824 | 8.7997% | 1.4945% | 13 |

The capped reference exactly reproduces the JOB73R-R1 diagnostic (9,229 admissible, 1,002 positives, 10.8571%), validating the new evaluator against the frozen prior result.  Every hybrid is an interpretable subset of uncapped M50-B, so each has zero incremental positives versus that parent; the hit-rate/coverage trade-off is real but is not evidence of an independent legacy multiplier effect.  The five bounded hybrids all remain on the defined multiobjective frontier because each exchanges coverage/episode recall for density.

Positive uncapped M50-B outcomes concentrate by point-in-time industry code: 24 (15.47%), 28 (13.24%), 26 (9.93%), 25 (9.37%), and 22 (7.14%).  Full code/year/industry concentration is retained in the machine table rather than collapsed into a narrative selection claim.

## Episode sensitivity

Episodes are contiguous positive labels for the same code, evaluated on the market-session calendar.  At merge gaps of 0 / 1 / 3 sessions, the global CA-admissible universe has 8,617 / 6,943 / 5,945 episodes.  M50-B uncapped recalls 34.18% / 36.30% / 38.10%; the capped reference recalls 3.73% / 4.06% / 4.36%.  The P90 hybrid recalls 10.73% / 11.95% / 12.83%, showing the expected density-versus-episode-coverage contraction rather than an episode-level dominance result.

## Rapid20 separation

Rapid20 is not merged into Monster50.  Its existing native D46-MAX-T40-20BD 10-day/+30% evaluation records 9,599 trades, 96 active months, 0.9741% mean return, 41.84% win rate, and 1.1342 profit factor.  Under the frozen Monster50 label it is only a cross-label diagnostic (the 9,364 / 824 / 8.7997% row above), not a selector substitute.

## Artifacts and limitations

- Machine configuration and candidate ledger: `DATA/derived/monster50_job1/job74r_m50_synthesis_20260915/hybrid_configurations_pre_outcome.csv`, `hybrid_candidates_2017_2025.csv.zip` (one CSV member; uncompressed SHA-256 `d2eecbcaf86d5ded44e4ec6de1611014babf5cb17d8bd6883c50e6a3562b0ec`).
- Selector, overlap, concentration, and frontier tables: `selector_comparison.csv`, `selector_positive_overlap.csv`, `selector_positive_concentration.csv`, `hybrid_multiobjective_frontier.csv` in the same directory.
- Episode tables: `global_positive_episodes.csv`, `episode_selector_metrics.csv`, and `episode_recalled_positive_members.csv` in the same directory.

This task resolves the bounded same-lineage research question but is **inconclusive** as to the original numerical legacy multiplier because its ledger is absent, and it does not change Monster50's formal source/release blocker or promote any configuration.

`JOB74R_M50_SAME_LINEAGE_SYNTHESIS_AND_SELECTOR_BENCHMARK_COMPLETE`
