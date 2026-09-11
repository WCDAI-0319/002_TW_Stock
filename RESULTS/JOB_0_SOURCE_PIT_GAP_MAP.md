# Job 0 Source/PIT Gap Map

Status: UPDATED_FOR_MONSTER50_FIRST

## Scope

This map consolidates source and point-in-time gaps discovered during Job 0 intake.

No data values were regenerated or used for model fitting. No 2026 outcome data was used.

## Gap Map

| Gap ID | Area | Description | Severity | Blocks | Recommended Job 0 disposition |
| --- | --- | --- | --- | --- | --- |
| `GAP-G-001` | G / Market Safety | G1 requires official TAIEX/TPEx breadth history with corporate-action-clean constituent and price conventions. | High | Certified generated G | Open G source/PIT/freeze workstream before G can be formal. |
| `GAP-G-002` | G / Market Safety | G2 requires Taiwan downside realized-volatility source and timestamp proof. | High | Certified generated G | Source contract required. |
| `GAP-G-003` | G / Market Safety | G4 requires credit, USD/TWD, JPY carry, broad USD velocity source lineage and cutoff timestamps. | High | Certified generated G | Source contract and availability rules required. |
| `GAP-G-004` | G / Market Safety | G5 requires vintage-certified Initial Claims and CPI release-history inputs, or explicit neutral/replacement decision. | High | Certified generated G | User/coordinator decision needed if sources cannot be acquired. |
| `GAP-G-005` | G / Market Safety | Final pillar weights, action bands, and positive relief policy are not fully frozen/certified. | High | Certified generated G | Freeze decision and validation plan required. |
| `GAP-M10-001` | Crash State / M10 | M10 is generated and repaired but remains `PIT_AMBER` pending official corporate-action adjusted price conventions. | Medium | Formal M10 promotion | Keep as strong-prior rebuild; certify price convention before formal use. |
| `GAP-R20-001` | Rapid20 | D93-8 scanner is repaired generated source, but raw OHLCV and prior-year threshold source/provenance must be re-certified in Run Two. | Medium | Formal Rapid20 use | Rebuild source manifest and guard tests in Run Two. |
| `GAP-R20-002` | Rapid20 Profit/Exit | D56/D58 quick-exit ownership remains unresolved. | Medium | Rapid20 Profit/Exit freeze | Prepare decision package; keep D46 Fast incumbent until resolved. |
| `GAP-M50-001` | Monster50 | Raw OHLCV and 0050 source provenance is not certified in Run Two. | High | Forward Monster50 scanner | Certify the direct current raw market/benchmark input contract. |
| `GAP-M50-002` | Monster50 | Dated industry membership is incomplete; the available TWSE seed is only `PIT_AMBER`. | High | Forward Monster50 scanner | Materialize/certify current D31/D36 industry-feature membership without static backfill. |
| `GAP-M50-003` | Monster50 radar/research | Monthly revenue as-of publication and revision-vintage source is not certified. It is blocked from current D31 Entry filters. | Medium | Optional radar/research use | Certify only before an approved future radar use; it is not a current formal scanner blocker. |
| `GAP-M50-004` | Monster50/raw price | Corporate-action truth and adjusted-price methodology are not certified. | High | Price-derived features | Certify the current price convention before formal use. |
| `GAP-M50-005` | Monster50 | Fresh transparent D31/D36 source-generated candidate/entry attachment is unresolved; diagnostic and accepted-path rows are forbidden. | High | Forward Monster50 scanner | Reconcile formula/source ownership under a separately approved implementation plan. |
| `GAP-BENCH-001` | Benchmark | `0050 Total Return` source/dividend/corporate-action convention not yet certified in Run Two. | Medium | Formal benchmark outperformance claim | Define and certify benchmark source before Job 2/3 formal comparisons. |
| `GAP-TEST-001` | Guard tests | Run Two has no implementation guard tests yet for future-label contamination, 2026 holdout, or Run One mutation. | Medium | Safe model implementation | Add tests when CODE begins. |
| `GAP-SKILL-001` | Repo-local skills | Run One skills need patching before inheritance. | Low | Local workflow ergonomics | Recommend patched skill import order; do not copy as-is. |

## Main Read

The most material Job 0 architecture implication is:

- Monster50 is now the user-approved primary/core lane for Run Two.
- Job 1 must use the versioned current Monster50 direct-dependency manifest before formal forward scanner use.
- Rapid20 is preserved as the clearest repaired generated source challenger and later combine candidate.
- M10 is repaired as generated crash-state contract but still needs PIT convention certification.
- G is a major source/PIT/freeze blocker.
- TW-G source/PIT/freeze closure is scheduled after Job 1 core freeze and before Job 2.

## Next Gate

Prepare `JOB_1_MONSTER50_FIRST_READY` without starting Job 1 implementation.
