# TW-G Historical Daily Foundation — Acceptance Matrix

Task ID: `JOB1-TWG-HISTORICAL-DAILY-FOUNDATION-20260910-19`

| Gate | PASS condition | Fail-closed behavior |
|---|---|---|
| Download consolidation | Only this consolidated handoff remains at dispatch; Codex consumes it in Phase 0 and `DATA/Download` is empty before substantive implementation | BLOCKED if ingress conflict cannot be resolved |
| CA research gate | User-approved censored-research decision is canonicalized without changing its semantics | BLOCKED if authority conflict exists |
| TW-G authority | Current 0.70/0.30 aggregation, current coverage rules/caps, and recovered compatible Orange/Pressure/Red/Persistence rules are canonicalized without resurrecting superseded parameters | BLOCKED on unresolved authority conflict |
| Source lineage | Every contributing sensor has source/path/series id, raw/extract hash, units/schema, valid interval and PIT timing note | Sensor remains NA if incomplete |
| PIT timing | No observation is used before its defensible Taiwan decision-time availability | Sensor/date remains NA on failure |
| Revision/vintage | Slow/revised series use defensible release vintage; no today's revised history silently backfilled | Sensor/date remains NA on failure |
| P1 MVP | Attempt locked 21/25 target using survivorship-safe Taiwan market inputs | Missing sensors stay NA; report actual coverage |
| P2 MVP | Attempt locked 12/15 public target; SLOOS optional | Missing/splice-uncertain sensors stay NA |
| P3 MVP | Attempt locked 16.5/20 target; TAIFEX old OI not required | Missing optional sensors stay NA |
| P4 MVP | Attempt prospective 11.1/12 only where release/vintage proof validates | Any failed slow series stays NA |
| P5 | 4/12 public hard floor; may rise to 7.5/12 only with validated PIT filings | Never claim 62.5% without filing proof |
| P6 MVP | Attempt locked 6/8 official macro target | Missing optional sensors stay NA |
| P7 | 4.5/8 candidate floor only if denominators/timing validate; 6/8 only if Top10/sector PIT reconstruction passes | Old irreducible gaps remain fail-closed where reconstruction fails |
| Missing data | Missing/unverified is NA, not 0 and not Healthy | Test must prove behavior |
| State engine | Yellow, Orange A/B/C, Pressure, three Red families, persistence, coupling and Recovery replay deterministically | BLOCKED on state-machine ambiguity |
| No leakage | G inputs exclude alpha outcomes, realized PnL, MFE/MAE, future labels, accepted-trade results and year identity | Hard test failure |
| Daily ledger | 2017-2025 daily decision ledger emitted with required states, coverage, route flags and PIT/source status | BLOCKED if ledger cannot be deterministically reproduced |
| Coverage audit | Actual date-level and pool/year coverage reported; planning estimates never substituted for formal coverage | BLOCKED if coverage accounting is not reproducible |
| Verification | Focused TW-G tests + full repo suite pass; deterministic rerun/hash check passes; `git diff --check` clean | Repair/rerun or BLOCKED |
| Final governance | If canonical authority changes, final Rule Audit is run after all reconciliation and must PASS with `Total Unresolved = 0` | BLOCKED if unresolved user judgment remains |
| Boundaries | No D23/Monster50 tuning, Rapid20, Job 2 or 2026 outcomes; Run One untouched | Hard failure |
| Completion | Push then STOP as `TW_G_HISTORICAL_DAILY_FOUNDATION_READY_FOR_GPT_REVIEW` or `..._BLOCKED` | No automatic follow-on |
