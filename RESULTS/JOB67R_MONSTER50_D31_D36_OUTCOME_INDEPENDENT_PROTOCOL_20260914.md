# JOB67R Monster50 D31/D36 Outcome-Independent Protocol

Task: `JOB67R-MONSTER50-D31-D36-OUTCOME-INDEPENDENT-PROTOCOL-20260914`

Terminal status: `COMPLETE`

Recommendation: `MONSTER50_D31_D36_RESEARCH_PROTOCOL_READY`

## Problem Brief And Scope

Formal market/0050 and corporate-action foundations remain blocked and `PIT_CERTIFIED`-only. The user-authorized lane is free-only 2017-2025 research with CA censoring. Recovered D23 pool identities, D30 numeric choices, and D36 exclusions are outcome-selected archival evidence and were not active inputs.

This task froze one transparent research protocol before joining any label outcome, then materialized its deterministic candidate stream and a single post-freeze descriptive diagnostic. No protocol setting was changed after the diagnostic. Profit/Exit, G/F1, Rapid20, allocation/NAV/PnL, paid acquisition, Job 2+, and 2026 remained outside scope.

## Stage 0 Reuse And Leakage Audit

`CODE/monster50/outcome_safe_incumbent.py` already rejects `label_*`, MFE/MAE/PnL/NAV prefixes, requires decision-time attestation, rejects 2026, uses strictly-prior thresholds, and applies deterministic tier de-duplication. It was not reused as the active protocol because it preserves inherited D31-style Strong/Weak feature combinations, ranks capped candidates by `ret20`, accepts unlisted future/legacy/CA-censor columns that do not match the exact frozen boundary, and does not carry the required research/PIT/CA label. These gaps are audit findings, not a promotion or a claim that the archival incumbent is deployable.

The task therefore added the smallest separate research-only generator, `CODE/monster50/d31_d36_research_protocol.py`, without changing archival reconstruction, the formal dependency manifest, data catalog, or source manifest.

## Frozen Protocol And Candidate Evidence

The canonical protocol is [MONSTER50_D31_D36_RESEARCH_PROTOCOL.md](../MODEL/Monster50/MONSTER50_D31_D36_RESEARCH_PROTOCOL.md):

- ID: `M50-R2-D31D36-RESEARCH-PROTOCOL-V1`
- configuration SHA-256: `a1558bc14d73587958093d8c8e3c14e677b155c16867cd8f6e94ad1f35163b54`
- inputs: exactly the attested decision-time D31 technical schema; all labels, future fields, MFE/MAE, PnL/NAV, accepted-trade, D20, and CA-censor fields are rejected;
- thresholds: only strictly-prior distributional quantiles, with 252 prior rows and 252 prior sessions;
- assembly: Strong-before-Weak de-duplication, ascending-code deterministic tie-break, and a fixed five-candidate daily cap; no recovered D36 exclusion is reused.

The materialized candidate stream contains 9,410 2018-2025 candidates (the 2017 warmup produces none). Every row bears:

`RESEARCH_ONLY — PIT_PROXY_RESEARCH_ONLY — CA_CENSORED — OUTCOME_INDEPENDENT_CANDIDATE_STREAM`

The compact evidence is in `DATA/derived/monster50_job1/d31_d36_research_protocol_20260914/`: `candidates_2017_2025.csv`, `protocol_manifest.json`, `diagnostics.json`, and the explicit censored-path table.

## One-Shot Post-Freeze CA-Censored Diagnostic

After the protocol manifest and candidate stream were written, 9,299 candidates had complete 20-session label windows. The strict existing entitlement rule excluded 4 candidate-label paths that cross an event in the retained 111-row `CA_SOURCE_MISSING_FAIL_CLOSED` residual; 9,295 paths remained `CA_NO_EVENT_PATH` admissible for the descriptive label join. The global residual framework remains unchanged: 111 source-missing events, 70 strict trade paths, and 250 strict label paths.

On those 9,295 uncensored paths, the frozen research-label hit rate is `0.009467455621301775`. This is one-shot, proxy/censored descriptive evidence only. It is not a full-universe, unbiased, CA-safe, formal-PIT, production, freeze, release, or parameter-selection result.

## Preserved Formal Boundary

- `CURRENT_REBUILT_DEPENDENCY_MANIFEST.json` is unchanged. `raw_market_and_benchmark` and `corporate_action_price_convention` remain `CURRENT_REQUIRED`, gate-required, and `PIT_CERTIFIED`-only; `fresh_select_entry_generator` remains unresolved.
- No proxy/amber source, candidate, or diagnostic was relabelled `PIT_CERTIFIED`.
- Candidate generation has no CA-censor input; CA exclusion happens only after stream materialization and only for evaluation paths.
- User free-only policy remains in force. No paid route action, source closure, source promotion, or entitlement inference occurred.

## Verification

- New focused tests cover strictly-prior thresholds, forbidden outcome/future/legacy/CA-censor fields, 2026 rejection, deterministic protocol identity/replay, proxy status, and post-freeze strict CA censoring.
- Existing Monster50 prerequisite, CA-accounting, market-source, PIT-source, provenance, research-label, and replay checks were run with the new focused suite.
- Recomputed candidate/diagnostic artifacts carry the frozen protocol SHA and were checked against the 111-row source-missing event authority.
- Workspace hygiene found only the intended JOB67R protocol, research-only code/tests, compact derived evidence, result, and current-status changes before terminal checkpoint.
