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
| `GAP-M50-001` | Monster50 | Historical broad industry membership is contaminated/incomplete. | High | Forward Monster50 scanner | Job 1 prerequisite repair: source dated historical membership or fail closed. |
| `GAP-M50-002` | Monster50 | Semiconductor Type1 dated membership source is missing. | High | Forward Monster50 scanner | Job 1 prerequisite repair: source dated Type1 taxonomy or fail closed. |
| `GAP-M50-003` | Monster50 | Industry multiplier ledger is missing. | High | Forward Monster50 scanner | Job 1 prerequisite repair: source ledger or later explicit user-approved replacement definition; do not infer from outcomes. |
| `GAP-M50-004` | Monster50 | Monthly revenue filing timestamps and revision vintages absent. | High | PIT-certified fundamental features | Job 1 prerequisite repair: establish publication/vintage timing; conservative convention only where defensible. |
| `GAP-M50-005` | Monster50/raw price | Corporate-action truth and adjusted-price methodology are not fully certified. | High | Price-derived features | Job 1 prerequisite repair: certify adjusted-price convention before formal use. |
| `GAP-BENCH-001` | Benchmark | `0050 Total Return` source/dividend/corporate-action convention not yet certified in Run Two. | Medium | Formal benchmark outperformance claim | Define and certify benchmark source before Job 2/3 formal comparisons. |
| `GAP-TEST-001` | Guard tests | Run Two has no implementation guard tests yet for future-label contamination, 2026 holdout, or Run One mutation. | Medium | Safe model implementation | Add tests when CODE begins. |
| `GAP-SKILL-001` | Repo-local skills | Run One skills need patching before inheritance. | Low | Local workflow ergonomics | Recommend patched skill import order; do not copy as-is. |

## Main Read

The most material Job 0 architecture implication is:

- Monster50 is now the user-approved primary/core lane for Run Two.
- Job 1 must begin with Monster50 source/PIT/taxonomy prerequisites before formal forward scanner use.
- Rapid20 is preserved as the clearest repaired generated source challenger and later combine candidate.
- M10 is repaired as generated crash-state contract but still needs PIT convention certification.
- G is a major source/PIT/freeze blocker.
- TW-G source/PIT/freeze closure is scheduled after Job 1 core freeze and before Job 2.

## Next Gate

Prepare `JOB_1_MONSTER50_FIRST_READY` without starting Job 1 implementation.
