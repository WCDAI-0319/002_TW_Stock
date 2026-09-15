# JOB77R Rapid20 Independent Select/Entry Research

Task: `JOB77R-RAPID20-INDEPENDENT-SELECT-ENTRY-RESEARCH-20260915`

Status: `COMPLETE`
Recommendation: `JOB77R_RAPID20_SELECT_ENTRY_RECOMMENDED`

## Scope and method

This is an independent Rapid20 Job1 Select/Entry research replay.  It preserves the D93-8 prior-year-threshold scanner as the uncapped upstream reference, uses only 2017-2025 raw-OHLCV proxy rows and the existing 60-session CA quarantine, and reads no 2026 price or outcome.  Its sole outcome is next-tradable-open to a future high of at least +30% in the next 10 market sessions.  That is an evaluation label, not an exit rule or a live forced-profit instruction.

The annual legacy packs were replayed in isolated yearly processes to keep the desktop-memory boundary from changing results.  Each yearly feature stage retains only a 130-session per-code history for the 60-session feature/CA boundary; label stages retain only the current year and ten next-year sessions.  This is an implementation resource boundary, not an additional model filter.  All 36 bounded configurations were persisted in `configuration_grid_pre_outcome.csv` before their native labels were evaluated.

The global diagnostic universe contains 65,105 CA-clean, label-eligible +30%/10-session date-code labels over 2017-2025.  D93-8 has recovered frozen thresholds only for 2018-2025, so its parent and all Select/Entry streams correctly begin in 2018; date-code recall therefore uses the stated full 2017-2025 universe and is deliberately reported as a low absolute coverage metric.

## Phase 1 references

| Selector | CA-admissible | Positives | Precision | Date-code recall | Positive codes | Gap-0 episode recall | Median lead sessions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| D93-8 uncapped parent | 1,634 | 283 | 17.3195% | 0.4347% | 119 | 0.9593% | 5 |
| Archived D32/D36 clause replay | 475 | 94 | 19.7895% | 0.1444% | 63 | 0.4433% | 5 |
| Current `R20-R2-D32STYLE-V1` exact rebuild | 319 | 58 | 18.1818% | 0.0891% | 38 | 0.2646% | 4 |

The archived replay applies the two preserved D32 clauses and the five preserved Rapid20 D35/D36 exclusion clauses to the recovered D93-8 parent.  The clause values are exact preserved authority, but the original archived candidate stream and its complete archived tier/execution provenance are not present as a reproducible artifact.  Accordingly this is labelled a **clause replay**, not a claim that the archived output stream itself was recovered.  The exact missing artifact is the archived D32/D36 candidate stream with its per-row selection/exclusion provenance.

The current outcome-safe rebuild invokes the existing `generate_d32_style_entries` implementation unchanged on the recovered D93-8 candidate event panel, without a daily capacity cap.  Its 58 positive labels overlap the archived replay by 40; the archived replay has 54 positives not in the current rebuild.  All reference positives are subsets of the D93-8 parent, as expected for the fixed upstream boundary.

## Phase 2 bounded refinement

The full 36-row grid and its parameters are retained in `refinement_configuration_results.csv`.  The useful plateau is a modest Strong-clause relaxation with the preserved D36 exclusion layer retained:

| Configuration | CA-admissible | Positives | Precision | Positive codes | Positive years | Gap-0 episode recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Archived-equivalent `S_R0.543_V3.034_D36_ON` | 475 | 94 | 19.7895% | 63 | 8 | 0.4433% |
| `S_R0.450_V3.034_D36_ON` | 506 | 102 | 20.1581% | 70 | 8 | 0.4763% |
| **`S_R0.450_V2.500_D36_ON`** | **808** | **163** | **20.1733%** | **87** | **8** | **0.6616%** |
| `S_R0.543_V2.500_D36_ON` | 730 | 147 | 20.1370% | 84 | 8 | 0.6219% |
| High-precision weak `W_V2.100_R0.750_D36_ON` | 133 | 39 | 29.3233% | 30 | 6 | 0.1985% |

The three adjacent Strong configurations form a stable local plateau rather than an isolated tiny-sample optimum.  The selected `S_R0.450_V2.500_D36_ON` improves both archived-replay precision (20.1733% versus 19.7895%) and gap-0 Rapid-episode recall (0.6616% versus 0.4433%), while adding 69 positives and retaining support across all eight selectable years.  The 29.3233% weak-rule result is disclosed on the frontier but is not the retained candidate: it has only 133 CA-admissible observations and materially less episode coverage.

No refinement dominates the uncapped D93-8 parent: the parent remains the broader-coverage reference (0.9593% gap-0 episode recall), with lower precision.  This is the intended Select/Entry precision-versus-coverage trade-off, not a reason to replace the scanner.

## Rapid episode diagnostic

Episodes are same-code contiguous runs of native positive signal dates on the market-session calendar; they do not change the canonical Rapid20 label.

| Selector | Merge gap | Global episodes | Episodes hit | Episode recall | Duplicate-hit multiplier |
| --- | ---: | ---: | ---: | ---: | ---: |
| D93-8 parent | 0 | 15,115 | 145 | 0.9593% | 1.9517 |
| D93-8 parent | 1 | 12,914 | 142 | 1.0996% | 1.9930 |
| D93-8 parent | 3 | 11,694 | 136 | 1.1629% | 2.0809 |
| Archived clause replay | 0 | 15,115 | 67 | 0.4433% | 1.4030 |
| Archived clause replay | 1 | 12,914 | 66 | 0.5111% | 1.4242 |
| Archived clause replay | 3 | 11,694 | 65 | 0.5558% | 1.4462 |
| Recommended Strong plateau | 0 | 15,115 | 100 | 0.6616% | 1.6300 |
| Recommended Strong plateau | 1 | 12,914 | 97 | 0.7511% | 1.6804 |
| Recommended Strong plateau | 3 | 11,694 | 96 | 0.8209% | 1.6979 |

## Independent-lineage decision

1. The strongest reproducible archived evidence is the exact-clause D32/D36 replay above; its archived stream itself is unavailable, so it remains historical fine-tuned evidence rather than a fully reproduced artifact.
2. The current outcome-safe rebuild is lower than the archived replay on precision (18.1818% versus 19.7895%), date-code recall (0.0891% versus 0.1444%), and gap-0 episode recall (0.2646% versus 0.4433%).
3. The bounded Rapid20-only round materially extends the selective reference frontier: `S_R0.450_V2.500_D36_ON` improves both precision and episode recall over archived-equivalent clauses with non-trivial volume, broad code support, and eight-year support.  It does not supersede the broader D93-8 parent.
4. Retain two explicit Rapid20 research candidates: the uncapped `D93_8_PARENT_UNCAPPED` for coverage reference, and `REFINE_S_R0.450_V2.500_D36_ON` for selective-entry research.  Keep the archived clause replay as comparison evidence.  None is promoted, source-certified, or released.
5. Rapid20 remains meaningfully distinct from Monster50: its native label is next-open/+30% within ten sessions and its permitted fields are only Rapid20 technical inputs.  Monster50's separately frozen leading research candidate remains `B_SOFT_W0.5_S3.50` under its own next-open/+50% within 20-code-session objective.  No formula, feature, candidate stream, or optimization was merged across the two lanes.

## Artifacts and limits

`DATA/derived/rapid20_job1/job77r_select_entry_20260915/` contains the reproducible configuration grid, selector comparison, full selector candidate/labeled streams, uncapped parent, positive-label universe, year density, concentration, overlap, episode sensitivity, and multi-objective frontier.  The isolated per-year inputs are retained under its `yearly/` subdirectory.

This is `PIT_PROXY_RESEARCH_ONLY`.  It does not resolve Rapid20's formal raw-OHLCV source certification blockers, add a capacity cap, modify D93-8, create Profit/Exit/Hold logic, consume any 2026 data, or promote a production model.

`JOB77R_RAPID20_INDEPENDENT_SELECT_ENTRY_RESEARCH_COMPLETE`
