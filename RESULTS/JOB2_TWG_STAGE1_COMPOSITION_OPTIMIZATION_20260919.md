# Job2 TW-G Stage 1 composition optimization

Task: `JOB2-ROADMAP-CONTINUATION-TRUST-DOCTRINE-RECONCILE-THROUGH-G-20260919`

Status: `STAGE1_COMPOSITION_LOCKED__STAGE2_PARAMETER_DEFINITION_REQUIRED`

## Scope and fixed boundaries

This comparison uses the frozen 2017--2025 Job1 retained-policy ledger and
the deterministic formal G candidate replay.  It changes only the authorized
P5.1/P7.5 replacement weights inside their fixed P5=12 and P7=8 pool
budgets.  P1--P4/P6, sensor direction and formulas, PoolRisk, CoverageFactor,
state rules, thresholds, caps, Recovery, Job1 selectors, entries, exits, and
all 2026 outcomes remain fixed.

The measure is **not a portfolio result**: each frozen independent trade's
unchanged realized return is multiplied by the same-day frozen G maximum cap.
There is no allocation, sizing, cash, overlap/netting, compounding, NAV, or
G-conditioned alpha change.  `profit_sum` is therefore explicitly
`NON_PORTFOLIO_INDEPENDENT_TRADE_SUM__G_CAP_EQUIVALENT`.

## Candidates

| Candidate | P5.1 / 12 | P7.5 / 8 | Interpretation |
| --- | ---: | ---: | --- |
| `BASELINE_DEGRADED` | 4.8 | 3.2 | Each reconstructed source is an auditable 40% degraded-information contributor. |
| `P5_FULL_OBJECTIVE` | 12.0 | 3.2 | Treat the one P5 breadth source as the whole P5 objective. |
| `P7_FULL_OBJECTIVE` | 4.8 | 8.0 | Treat the one P7 margin-level source as the whole P7 objective. |
| `BOTH_FULL_OBJECTIVES` | 12.0 | 8.0 | Treat both one-source reconstructions as whole-pool coverage. |

All candidates preserve Candidate-B's required P5/P7 annual breadth minimum;
none changes source trust or manufactures a missing observation.

## Frozen-ledger comparison

| Candidate | Cap-equivalent Profit Sum | Positive return retained | Negative return avoided | Zero-cap trades |
| --- | ---: | ---: | ---: | ---: |
| `BASELINE_DEGRADED` | 10,262.571 | 78.991% | 6,450.117 | 13,692 |
| `P5_FULL_OBJECTIVE` | 10,183.905 | 78.623% | 6,536.591 | 14,070 |
| `P7_FULL_OBJECTIVE` | 10,223.524 | 76.495% | 7,533.538 | 24,168 |
| `BOTH_FULL_OBJECTIVES` | 10,144.858 | 76.128% | 7,620.012 | 24,546 |

The complete 2018--2025 signal-year table is
`DATA/derived/job2_g_gate/job2_stage1_composition_20260919/stage1_candidate_yearly_reset.csv`.
The 2017 frozen Job1 ledger has no retained-policy trades; its absence is not
filled or inferred.

## Archive boundary

The active path retains the compact candidate and yearly-reset comparison
tables above, the selected-decision report, reproducible code, frozen inputs,
and tests.  The four full candidate G replays and cap-equivalent trade ledgers
are backup-only evidence at
`HISTORY/backup/2026-09-19T15-00-00+08-00-job2-stage1-comparison-replays/`.
Its `MANIFEST.csv` records 36 relative paths, sizes, and SHA-256 hashes.  Open
that archive only to reproduce or audit a particular candidate row; it is not
a current-model authority.

## Selection and internal lock

`BASELINE_DEGRADED` is locked as the Stage 1 composition Candidate:

- Performance alone has no unambiguous winner: higher one-source coverage
  avoids more negative return, but reduces both positive-retention and total
  independent-trade profit sum.
- More importantly, 100% coverage would assert that a *single* reconstructed
  indicator completely represents P5 and/or P7.  The evidence establishes an
  exact eligible contributor, not a multi-sensor claim of complete economic
  coverage.  That assertion would erase the explicit degraded-information
  signal and pre-judge the authorized future stacking of additional P5/P7
  evidence.
- The 4.8/12 and 3.2/8 weights are precisely Candidate-B's 40% annual-breadth
  minimum.  They retain formal P5/P7 participation without falsely promoting
  either one-source reconstruction to full-pool confidence.

The three full-objective variants remain retained sensitivity evidence.  They
are not selected and do not alter current G authority.

## Stage 2 boundary

The active contract and current G authorities fix the G state engine,
thresholds, and caps.  They do not define a tunable quantity named
"light-switch sensitivity" or state whether it is a G-state action mapping,
an exposure implementation fraction, or a prohibited Job4
G-conditioned-alpha interaction.  Stage 2 cannot safely invent that parameter
space.  The Stage 1 composition lock is complete; the exact Stage 2 parameter
definition and permitted range are required before any sensitivity optimization
or downstream Block B--G work.
