# Job4 V3 2024/2025 strong-market capture decision

task_id: JOB4-V3-STRONG-MARKET-CAPTURE-2024-2025-20260928
status: COMPLETE
mainline_job: JOB4
terminal_state: JOB4_V3_STRONG_MARKET_CAPTURE_COMPLETE__AWAITING_USER_DECISION_FOR_JOB4_5
terminal_status_sync_token: JOB4SMC2425
jev_checkpoint_manifest: DATA/derived/job4_v3_strong_market_capture_20260928/jev_lifecycle_checkpoints.json

## Decision

`SALVAGE_COMPOSITE_RET20_GREEN_MIDDLE130_YELLOW75_G` remains the canonical `JOB4_RESEARCH_BASELINE_V3` at `PRE_EXECUTION_RESEARCH_BASELINE / PIT_PROXY_RESEARCH_ONLY / NOT_FROZEN`. The bounded exact-carrier work identifies `V3_SELECT075_REPLACEMENT` as a provisional, noncanonical research variant: it replaces the V3 selector floor of .70 with the inherited .75, without adding another YELLOW/ORANGE cap or duplicating GREEN Ret20 or Middle1.3. It improves both requested diagnostic target years and long-horizon geometry, but does not close the 0050 gaps or establish a deployable strong-state action. No automatic Job4.5, production or Freeze decision follows. The separate user gate remains open.

| Candidate | Geometric 2018–25 | Δ vs V3 (pp) | 2024 Δ (pp) | 2025 Δ (pp) | Closure guard |
| --- | ---: | ---: | ---: | ---: | --- |
| V3 baseline | 27.8795% | 0 | 0 | 0 | reference |
| V3 + 1.25% Y/O ceiling, all sessions | 27.9082% | +0.0287 | −0.0452 | −0.0841 | fails both targets |
| V3 + 1.25% Y/O ceiling, strong state | 27.8703% | −0.0092 | +0.1126 | −0.1720 | fails 2025 |
| V3 + GREEN 1% ceiling, strong state | 25.7659% | −2.1136 | +0.4782 | −0.9537 | fails 2025/geometry |
| V3 + non-GREEN Ret20 1.5 tilt | 27.5303% | −0.3492 | −0.4857 | −0.7179 | dominated |
| V3 selector .75 replacement | 28.3304% | +0.4509 | +1.4198 | +1.1186 | provisional research survivor |

All rows use the same corrected shared-cash, next-open target-weight engine, 2017–2025 YEARLY_RESET runs (2018–2025 geometric calculation), Yellow75 G, zero leverage, no transaction-cost claim, and matched 0050 total-return reference. All open cap invariants pass. RED has zero new tradable allocation; any RED residual is locked exposure, not a new target. No 2026 outcomes, year/date live branch, future benchmark return or old-engine gain addition were used.

## Semantic and causal accounting

The [component map](../DATA/derived/job4_v3_strong_market_capture_20260928/v3_component_overlap_map.csv) shows GREEN Ret20 tilt, Middle1.3 and Yellow75 G already in V3. The old `ROBUST_SELECT110_CAP0125` combines selector .75, 1.25% Y/O cap and Current G, so only its independent selector/cap actions were projected onto V3. Global `SIZING001` is overlapping and historically poor; the authorized strong-state-only independent GREEN ceiling was tested, not globally adopted. Existing fixed-ten lifecycle was lower-ranked by the live pre-selection Jev call and would replace rather than add to V3 timing; bounded slots went to compatible CAP/Sizing and two nonduplicative quality/selector probes. The prior residual 0050 beta sleeve and old-engine Allocation gains remained outside this replay.

The two-predicate observable signature is lagged split-adjusted 0050 ret20 positive AND previous-session revenue-confirmed candidate share at least 0.40. The 0.40 definition was inherited, not grid-optimized here. It uses no target-year label as a feature. There were 110 strong-state sessions in 2024 and 63 in 2025. The two directly state-gated CAP/Sizing actions did not jointly improve both years. The selector variant is global and year-agnostic. Reconciled close-to-close daily matched log attribution places +0.009226 of its 2024 gain inside the fixed strong state versus +0.002495 outside, but only +0.000463 of its 2025 gain inside versus +0.009212 outside. Thus the evidence supports candidate-quality selection more than a consistent, certified strong-market switch. The 2024/2025 target-year selection itself is historical research selection, not independent out-of-sample proof.

## Matched gaps and robustness

V3 returns 20.4289% and 15.0646% in 2024/2025, versus 0050 49.2776% and 38.0523%, leaving −28.8488 and −22.9877 pp excess. Selector .75 returns 21.8486% and 16.1832%, leaving −27.4290 and −21.8691 pp excess. Thus the common-direction improvement is measurable but small relative to the benchmark shortfall.

The selector variant's arithmetic 2018–2025 mean is 29.9715% versus V3 29.5267%. Excluding V3's strongest year (2020), geometric annual equivalent is 23.6375% versus 23.1143%; matched LOYO geometric deltas remain positive for all eight omissions, minimum +0.2390 pp (omit 2023). No single exceptional year explains the positive long-horizon delta. The 2019 non-target holdout falls 0.5043 pp; it was not selected or optimized. The only negative annual-return regime remains 2022: selector return −3.6741% versus V3 −3.6135%, and its 2022 MDD −11.5251% versus −11.1905%. Worst annual MDD remains in 2021 and shifts from −22.0921% to −22.3392% (−0.2471 pp). These modest downside tradeoffs do not show a new negative-return year or a new worst-year regime, but they remain real and unapproved for production.

Mean utilization is 69.4255% versus V3 69.9675%; idle cash is 30.5745% versus 30.0325%. Top-decile leader capital-day share rises from 36.8328% to 39.0315%; mean effective holdings fall from 156.75 to 136.84. Mean annual turnover notional changes from NTD 36.004m to 36.106m. This is concentration/selection gain, not evidence that more budget is needed. Transaction costs, lots, formal PIT source certification and independent validation remain open.

## Jev, evidence and next gate

Before projection selection, live Jev ranked the sizing hypothesis first but at only 0.18 confidence and with explicit abstention probability. Exact matched replay rejected that sizing path. After replay, live Jev ranked only lawful survivor `V3_SELECT075_REPLACEMENT` against KEEP_V3 and NEED_MORE_EVIDENCE and chose the survivor at 0.89 confidence. Both calls are advisory; the overlap map, replay guards and user authorization govern the result. [Pre-selection Jev](../DATA/derived/job4_v3_strong_market_capture_20260928/jev_strong_market_hypothesis_ranking.json), [final Jev](../DATA/derived/job4_v3_strong_market_capture_20260928/jev_strong_market_final_ranking.json), [candidate comparison](../DATA/derived/job4_v3_strong_market_capture_20260928/strong_market_candidate_comparison.csv), [target/holdout matrix](../DATA/derived/job4_v3_strong_market_capture_20260928/strong_market_2024_2025_resolution_matrix.csv), [state attribution](../DATA/derived/job4_v3_strong_market_capture_20260928/state_contribution_attribution.csv), and the exact lineage manifest remain the durable evidence.

The next step is a user decision at `JOB4_V3_STRONG_MARKET_CAPTURE_COMPLETE__AWAITING_USER_DECISION_FOR_JOB4_5`; this report does not publish a READY pair. 2019-specific repair is explicitly deferred. Job4.5, Freeze, production promotion, Job5/6, quarantine/archive deletion, and 2026 outcome access remain unauthorized.
