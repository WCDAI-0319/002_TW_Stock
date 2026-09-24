# Job3 Rescue — TWSE T86 institutional-flow data request

Purpose: test whether an official, free, decision-time institutional-flow input
can improve the authorized Job3 Rescue ranking/routing architecture after the
existing OHLCV-only ret20 and complementary price/volume ablations failed to
produce a target-year rescue witness.

Required fields: trading date; security code; foreign-investor buy, sell, and
net volume; investment-trust buy, sell, and net volume; dealer buy, sell, and
net volume; total institutional net volume where published; source schema and
field labels; source retrieval timestamp; source publication/available-at
semantics; raw payload hash; and endpoint/version identity.

Frequency and period: Taiwan trading daily, 2017-01-01 through 2025-12-31
only. No 2026 strategy outcomes, trades, labels, PnL, NAV, or performance data
may be retrieved or read.

Consumers: Job3 Rescue decision-time conviction/ranking ablation, then only if
the source passes the project data gate, capital-priority and routing replay.
Required decision-time standard: use data for trading day T no earlier than the
next observable Taiwan market open after T's official publication/availability
cutoff; missing, malformed, revised, or unavailable observations must fail
closed and be recorded rather than inferred.

Allowed source: the free official TWSE T86 daily foreign/institutional
investment detail route and its documented download/API payloads. The paid
TWSE e-shop TWT86 product is expressly excluded under the project free-only
policy. Historical retrieval is `HISTORICAL_VERIFIED_RECONSTRUCTION` research
only unless and until a separate deterministic forward capture chain, retained
immutable raw artifact, timing evidence, revision treatment, and replay prove
the forward-PIT standard.

Expected outputs: ignored raw captures below
`DATA/raw/job3_rescue_twse_t86/`; a hash/provenance and availability table under
`DATA/derived/job3_rescue_20260924/`; an update to the project source registry
and dependency manifest if a source gate is actually passed; and a formal gate
result before any source-fed model candidate is evaluated.

Excluded: paid sources or accounts; future returns/outcomes; year or date
identity; benchmark leader labels; MFE/MAE; post-exit outcomes; unversioned bulk
files without lineage; and any use of 2026 outcomes.
