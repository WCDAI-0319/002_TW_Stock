# Job 1 Rapid20 Final

Status: `RESEARCH_PROXY_CANDIDATE__NOT_FREEZE_READY`

## Recovered Lineage

| Layer | Run One lineage | Run Two disposition |
| --- | --- | --- |
| BASE_SELECT_ENTRY | D32/D36, D56 R7/R8 sensitivity | Prior-calendar-year, quarantined `R20-R2-D32STYLE-PRIOR-YEAR-PROXY-V1`; D56 exclusions are outcome-selected and excluded. |
| EARLY_NG_FILTER | D58/D63 Filler composite | Historical-only: it depends on result-derived cross-lane replacement. No safe entry filter was recovered. |
| FAILURE_EXIT | D62 F1/F2/F3 follow-through | Rebuilt as next-open D62 overlays. All three reduce the D46 Max average return. |
| WINNER_HOLD | D46 Fast, Max, Balanced | Fixed downstream replays are recovered. Max is the strongest research-proxy branch. |

## Outcome-Safe Proxy Result

All rows use 2018-2025 read-only legacy OHLCV with the official 60-session corporate-action quarantine. Prior-year calibration precedes each signal; exit inputs are observed only after entry. The source remains `PIT_PROXY_RESEARCH_ONLY`, so this is not a formal scanner or freeze claim.

| Candidate | Trades | Active months | Average | Median | Loss rate | Avg winner | Avg loser | PF | Positive years | Result |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| D46 Fast | 9,651 | 96 | 0.32% | -1.73% | 56.12% | 13.06% | -9.45% | 1.06 | 5/8 | Baseline |
| D46 Max | 9,599 | 96 | 0.97% | -3.00% | 57.56% | 19.68% | -12.61% | 1.13 | 5/8 | Research candidate |
| D46 Balanced | 9,625 | 96 | 0.32% | -2.32% | 60.97% | 13.70% | -7.93% | 1.07 | 5/8 | Not selected |

`D46-MAX-T40-20BD` is the provisional research candidate because it captures an additional 247.40 equal-unit positive-return points over Fast, outweighing 185.01 additional negative-return points. Its tradeoff is a longer 18.95-session mean holding period and a worse 5th-percentile loss (-26.02% versus Fast -20.35%).

## Failure-Exit Result

Against Max, D62 F1/F2/F3 average returns are 0.57%, 0.40%, and 0.33%, respectively, versus 0.97% for Max alone. F3 releases 6,196 trades: it reduces aggregate negative returns by 282.59 points but sacrifices 344.87 positive-return points. The next-open reconstruction therefore fails the incremental acceptance test and is not part of the candidate.

The separate D58 proof-fast policy concept was also rebuilt without historical negative-trade replacement: every proxy entry receives the fixed check, with execution at the next open. `D58-QE-05BD-NOIGNITE-NEXTOPEN` yields 9,646 trades and 0.01% average return; `D58-QE-10BD-MFE-LT10-NEXTOPEN` yields 9,646 trades and 0.33%. Neither beats Max, so D58 is retained as recovered evidence rather than selected policy.

No result-derived D58/D63/D64 capital-release rule, company-memory rule, or static-entry exclusion was promoted.

## Evidence

- `RESULTS/JOB_1_RUN1_RAPID20_ADDON_RECOVERY_MAP.md`
- `DATA/derived/JOB_1_RAPID20_RECOVERY/candidate_metrics.csv`
- `CODE/rapid20/d46_proxy_replay.py`
- `CODE/rapid20/d62_proxy_failure_exit.py`
