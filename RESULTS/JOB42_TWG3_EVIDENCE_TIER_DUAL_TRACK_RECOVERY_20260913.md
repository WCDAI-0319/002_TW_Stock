# JOB42 TW-G3 evidence-tier dual-track recovery

Task: `JOB42-TWG3-EVIDENCE-TIER-DUAL-TRACK-RECOVERY-20260913`
Dispatch input: `bcf5350d276dc3d9bb1f263bbd1a0656427f72a0`
Period: 2017-01-01 through 2025-12-31. Spend: `NT$0`.

## Terminal decision

`JOB42_TWG3_EVIDENCE_TIER_DUAL_TRACK_RECOVERY_COMPLETE`: the approved evidence-tier policy is now canonical, every required Track A family and Track B semantic slot has a durable certification/recoverability decision, and no candidate met all promotion gates. No raw panel was acquired, no manifest row was promoted, no G-engine behavior changed, and all unrecovered observations remain `NA`.

This is a completed, bounded certification pass rather than an assertion that no future source can qualify. The machine-readable registry, all 25 Track A rows, all 11 Track B rows, and exact reopen conditions are in `RESULTS/JOB42_TWG3_EVIDENCE_TIER_DUAL_TRACK_REGISTRY_20260913.json`.

## Policy and coordinator controls

`MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md` implements `OFFICIAL_PREFERRED + VERIFIED_NON_OFFICIAL_FALLBACK`. Tier A remains preferred; Tier B needs independently auditable lineage/PIT/versioning; Tier C needs two genuinely independent chains; Tier D is research-only. Promotion also requires exact original semantics, valid intervals, hashes, available-at/vintage evidence, and deterministic normalization/replay. The policy does not alter weights, thresholds, formulas, pool budgets, sidecar status, or engine behavior.

The three isolated research domains returned candidate evidence only. Coordinator integration independently rejected all candidates because each lacked at least one mandatory promotion proof. No common-upstream sources were counted as independent evidence.

## Source-family certification registry

| Family | Candidate / tier | Coordinator status | Decisive certification gap |
| --- | --- | --- | --- |
| Taiwan exchange historical query/export | [TWSE valuation](https://www.twse.com.tw/en/trading/historical/bwibbu.html), [TWSE holdings](https://www.twse.com.tw/en/trading/foreign/mi-qfiis.html), TPEx historical query/export family — A | `PROVISIONAL_RESEARCH_ONLY` | The first-party pages declare long date availability and CSV export, but no completed date-grid/raw-hash acquisition, combined TWSE+TPEx survivorship-safe universe, immutable publication/vintage evidence, or decision-time rule exists. TWSE valuation itself says it uses the most-recent MOPS filings and does not back-calculate, confirming that a current page is not a historical-vintage proof. |
| Taiwan foreign/margin and derivatives | TWSE/TPEx historic query pages — A; TAIFEX public/OAS — A | `REJECTED` | The earlier TWSE MI_INDEX/T86 route is not a new independent panel; TAIFEX's free relevant history remains shorter than 2017–2025. Cross-market numerator/denominator and release timing are not certified. |
| Corporate filing/revenue | [MOPS](https://mops.twse.com.tw/), [TWSE OpenAPI](https://openapi.twse.com.tw/), [monthly revenue catalogue](https://data.gov.tw/dataset/18420) — A | `PROVISIONAL_RESEARCH_ONLY` | Current/on-demand outputs do not prove the complete as-filed 2017–2025 universe, first-publication time, amendment lineage, or taxonomy/fact mapping. |
| Taiwan macro releases | [MOEA release query](https://www.moea.gov.tw/MNS/dos_e/bulletin/BulletinQuery_En.aspx?menu_id=33157) — A | `PROVISIONAL_RESEARCH_ONLY` | Semantics and visible 16:00 releases are plausible, but a complete immutable 2017–2025 attachment/revision chain with timestamp evidence was not established. |
| Taiwan 10-year yield / ERP component | [CBC selected interest rates](https://www.cbc.gov.tw/en/cp-511-1876-0EF53-2.html) — A | `REJECTED` | The current historical table and current schedule do not prove the dated 2017–2025 release/vintage chain required for the Taiwan 10-year component. It cannot supply P7.2 until that chain and the matched market-cap weighted earnings-yield panel are certified. |
| Consumer confidence | [NCU RCTED CCI archive](https://rcted.ncu.edu.tw/cci.asp) — B, original survey publisher | `PROVISIONAL_RESEARCH_ONLY` | It is an independent, exact consumer-confidence candidate, but the complete monthly report manifest, publication availability time, methodology continuity, revision history, and the companion consumption-series PIT chain were not established. |
| Bankruptcy/SME stress | [Judicial Yuan monthly bulletins](https://www.judicial.gov.tw/en/lp-2396-2-9-60.html) and [MOEA business closures](https://data.gcis.nat.gov.tw/od/detail?oid=445E4D6F-7D2D-4752-A172-3970B2385C47) — A | `REJECTED` | The two series have different constructs (court bankruptcy versus registration closure) and neither supplies the original SME definition; combining them would invent a proxy. |
| Commercial structured constructs | LSEG/FactSet/TrendForce classes — C | `REJECTED` / `COMMERCIAL_REQUIRED` | The correct semantic class is licensed; no zero-cost, PIT-safe, original-semantic substitute is permitted. |

## Track A — 25 original-source gaps

All 25 are assessed in the registry. Result: zero `CERTIFIED`, zero raw artifacts, zero valid-interval expansion. Families remain separated to avoid per-sensor duplicate discovery:

- Exchange/universe: P1.7–P1.15, P7.3, P7.4, P7.7 — provisional first-party route; full cross-market PIT universe is unproven.
- Foreign/margin/crowding: P3.8, P7.5, P7.9 — no certified matched-scope historical numerator/denominator or release chain.
- Corporate filings: P5.1, P5.3, P5.8, P7.8 — no as-filed universe/vintage/taxonomy proof.
- Taiwan macro: P5.5, P6.1, P6.3 — no complete dated immutable attachment chain.
- Valuation/derivatives: P7.1, P7.2, P7.6 — valuation query is promising but unverified; CBC/TAIFEX gaps remain unresolved.

## Track B — 11 exact-semantic audits

Zero slots were recovered. `P1.6`, `P5.7`, `P5.9`, and `P7.10` have a frozen formula/construct specification gap; source acquisition cannot resolve them. P3.9, P4.4b, P5.2, P5.4, P5.6, P6.6, and P6.8 have recognizable original contracts but lack an accepted full PIT source chain. Their existing sidecars remain sidecars and retain no original-slot identity or weight.

## Coverage and replay

The baseline and after state are identical because there was no promotion:

| State | Before | After | Delta |
| --- | ---: | ---: | ---: |
| PIT-certified materialized slots | 33 | 33 | 0 |
| Track A pending original-source slots | 25 | 25 | 0 |
| Track B semantic-fail-closed slots | 11 | 11 | 0 |
| Decision dates | 2,194 | 2,194 | 0 |

The frozen date-level coverage remains: P1 1,942/2,194 positive-weight dates; P2 2,194/2,194; P3 2,194/2,194; P4 2,194/2,194; P5 0/2,194; P6 1,718/2,194; P7 0/2,194. Baseline hashes and the unchanged deterministic replay are recorded in the registry. No new replay artifact is required because no new source was normalized or materialized.

## Boundaries and verification

- No purchase, quote, subscription, trial, checkout, anti-bot bypass, 2026 outcome, Job 2, allocation, sizing, NAV, optimization, release, or performance work occurred.
- The integrity manifest is intentionally unchanged; the task backup proves its byte identity.
- The scoped pre-mutation backup is `HISTORY/backup/JOB42_20260913_PREMUTATION/`.
- Focused JSON/hash verification, baseline replay-hash comparison, ownership/rule audit, and workspace hygiene are recorded with the terminal checkpoint.
