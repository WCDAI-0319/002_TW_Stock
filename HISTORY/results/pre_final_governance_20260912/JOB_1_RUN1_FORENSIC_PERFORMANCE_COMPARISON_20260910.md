# Job 1 Run One Forensic Performance Comparison

Status: `JOB_1_RUN1_FORENSIC_READY_FOR_USER_DECISION`

## Verified Evidence

Run One was read only. The reviewed D31/D50/D51/D53 artifacts are archived at
`C:\Users\User\Desktop\OPEN_AI\飆股\HISTORY\backup\2026-09-03-d78-current-state-cleanup\`.
Their SHA-256 values match that backup's `BACKUP_MANIFEST.csv`. The replay
ledgers contain 2018 and 2020-2025 only; no 2026 rows were read or used.

The remembered high Monster50 numbers are real research outputs, but are not
the same population or reporting contract as the current Run Two executable
baseline. Run One labels these results `NON_PIT_DIAGNOSTIC_ONLY` and
`PIT_UNVERIFIED_DIAGNOSTIC_ONLY`.

## Best Verified Run One Numbers

| Run One candidate and exit | Trades | Mean realized return | Median realized return | Win rate | PF | What the large aggregate number means |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| D47 + D44/D42 | 59 | 17.76% | 11.11% | 59.32% | 3.60 | 1,047.75% is the sum of one unit per sparse entry, not portfolio NAV or per-trade return. |
| D50-BALANCED + D44/D42 | 83 | 15.32% | 8.33% | 54.22% | 3.39 | 1,271.37% is the same equal-unit sum. |
| D50-QUALITY + D44/D42 | 67 | 15.98% | 8.33% | 55.22% | 3.23 | Same diagnostic contract. |
| D47 + D44 + D53 late-profit | 59 | 17.65% | 8.75% | 52.54% | 3.09 | 1,041.06% equal-unit sum; D53 can hold after +50% for up to 80 business days. |

The first two rows are backed by the D50 replay ledger and D51 overall table.
The D53 row is backed by the late-profit ledger. All are realized replay-return
fields, not MFE fields, but their entry cohorts were chosen/evaluated using
future +50%/40-business-day labels and outcome-selected upstream pools.

## Apples-to-Apples Bridge

| Metric / semantic | Run One D47 + D44/D42 | Run Two baseline | Run Two RET60_Q20 | Run Two RET60_Q40 | Comparable? Why / why not |
| --- | --- | ---: | ---: | ---: | --- |
| Evaluated entries | 59 | 3,073 | 2,585 | 2,046 | No. D47 is a very sparse D23/D31/D36 research cohort; Run Two is a broad generated proxy stream. |
| Mean realized return / trade | 17.76% | 1.51% | 1.97% | 2.50% | Partly. Each is a replay exit return, but Select/Entry, source, price/execution convention, and cohort differ. |
| Median realized return / trade | 11.11% | -2.08% | -1.91% | -1.72% | Partly, with the same qualification. |
| Win rate / PF | 59.32% / 3.60 | 41.72% / 1.27 | 42.71% / 1.36 | 43.60% / 1.46 | Partly. D47's high values are conditional on its selected cohort. |
| Trade overlap | No duplicate code/date; peak same-code overlap 1 | One active position per code | Same | Same | Yes for the archived D47/D50 ledger. Overlap does not explain this gap. |
| Aggregate return | 1,047.75% equal-unit sum | Not used | Not used | Not used | No. It is neither NAV nor average return and adds returns across 59 entries. |

The archived D47/D50 ledgers have zero duplicate `code + entry_date` rows and
maximum per-code concurrent positions of one. Therefore a one-active-position
re-evaluation would not change their row count. A translated Run Two ledger was
not created because it would preserve an outcome-selected cohort and would not
make the price/source contracts comparable.

## Why the Results Differ

1. **Cohort and selection:** D31 starts from D23 high-precision/core and broad
   pools, then D36 exclusions. The D47 cohort has only 59 entries across 26 of
   96 months and no 2019 entries. Run Two evaluates 3,073 executable trades
   across every 2018-2025 year.
2. **Future-label selection:** D31 reports +50%/40-business-day hit rates and
   median 40-day entry-after returns. Its own artifact states future MFE/first50
   fields are labels and that the resulting rule is non-deployable. Exact D31
   thresholds are therefore not valid upstream inputs for Run Two.
3. **Exit convention:** Run One D44 exits at the D10 close after its observed
   failure state; D42 returns an exact +30% or +50% threshold price, and D53
   adds an 80-business-day post-target trailing path. Run Two's D44/D42 proxy
   uses its documented next-open replay convention. This can materially change
   realized return even for the same signal.
4. **Metric confusion:** The conspicuous 1,047.75% / 1,271.37% values are sums
   of one unit per entry. They are not annual portfolio return, NAV, or a
   single-trade statistic. The real D47 mean is 17.76%, still high but based on
   only 59 selected rows.
5. **Price/source status:** Run One reads legacy raw-market packs and labels the
   results PIT-unverified. Run Two uses a separately reconstructed dated-industry
   chain, legacy-market proxy data, and corporate-action quarantine. Neither
   evidence set certifies an adjusted-price equivalence, so price-convention
   effects are unresolved rather than assumed away.

MFE is not the main metric confusion in the final D47/D50 replay tables: their
reported high figures are realized return fields. It is nevertheless a decisive
upstream contamination risk because D31/D50 selection diagnostics use
`label_mfe_*`, `first50_day`, and +50% hit labels to assess candidate quality.

## Actionable Recovery

| Rank | Classification | Concept | Run One evidence | Run Two requirement and expected signal |
| ---: | --- | --- | --- | --- |
| 1 | `SAFE_TO_RETEST` | Coarse decision-time `ret60` quality gating with yearly stability checks. | D31 weak/core paths use `ret60`; current Q20/Q40 already show ordered tradeoffs. | Select; use strict prior data, Q20/Q40/Q60 neighborhood, and retain >=+20/+50 opportunity checks. |
| 2 | `SAFE_TO_RETEST` | D10 observed-path failure state: inadequate MFE or deep drawdown. | D44 `D10-MFE15-DD15` is path-observable after entry. | Exit; execute next open, test a coarse neighborhood, and report false exits on future large winners. |
| 3 | `SAFE_TO_RETEST` | Post-activation hold versus warning exit after a material move. | D42/D43 uses a +30% activation and warning state. | Profit/Exit; reconstruct only observable warning features with explicit same-bar ordering, then compare capture/giveback. |
| 4 | `SAFE_TO_RETEST` | Quality-versus-coverage frontier rather than a single daily rank cap. | D47/D50 shows density increases dilute median quality. | Select/Entry; compare small, predeclared quality gates against Q20/Q40 without copying old thresholds. |
| 5 | `SAFE_TO_RETEST` | Early-proof diagnostics by entry tier and holding age. | D44/D42 separate early failure from post-activation management. | Exit; analyze D3/D5/D10 proof paths without applying outcome labels as decisions. |

`DIAGNOSTIC_ONLY`: D31/D36 exact thresholds, D23/D30 accepted pools, D47/D50
candidate membership, first50/MFE labels, and D53 performance claims. `REJECT`:
using equal-unit return sums as portfolio return; importing any outcome-selected
membership or 2026 evidence; reintroducing same-code add/reduce logic before Job 2.

## Recommendation

The next approved Job 1 experiment should be a **single isolated D10
failure-state replay** using next-open execution and a small D10 MFE/drawdown
neighborhood on the current 3,073-trade baseline. Compare it with the existing
D3/D5 early-exit candidates, require yearly/LOO stability and >=+20%/>=+50%
retention, and leave Select/Entry unchanged. Do not execute that experiment
under this forensic dispatch.

Final finding: the best verified Run One per-trade number is D47's **17.76%
mean realized return** (11.11% median, 59 trades), but it is not apples-to-apples
with Run Two because it is a sparse, future-label-evaluated, PIT-unverified
research cohort under different exit and price conventions. The gap is chiefly
cohort/selection construction and metric presentation, not same-code overlap.
