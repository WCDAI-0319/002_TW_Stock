# Official FREE T86 documentation findings

Research date: 2026-09-25. Scope: publication, availability, and revision semantics only. This note does not certify the task's gate, approve a historical backfill, or inspect strategy outcomes.

## Evidence and limits

1. The public TWSE T86 page exposes a date query and HTML / CSV export. It states coverage begins 2012-05-02. The rendered documentation contains no explicit publication hour, delivery SLA, version identifier, correction timetable, or immutable-history promise. Coverage start is not an availability timestamp. [Official T86 page](https://www.twse.com.tw/zh/trading/foreign/t86.html)

2. The official T86 report's explanatory note says its statistics use the original day's transactions, excluding adjustments from brokerage error-account and account-correction reporting. This defines which transaction basis the report uses; it does **not** establish that TWSE can never fix its own calculation, classification, transmission, or website errors, nor that a dated URL can never change. The source exposes multiple institution categories; category / scope selection must be retained in provenance. [Official T86 report and explanatory notes](https://www.twse.com.tw/fund/T86?response=html)

3. General TWSE website terms describe possible interruptions and erroneous data, reserve service changes, and disclaim complete accuracy. These terms provide no T86-specific revision ledger or finality guarantee. They also distinguish public website access from permission for automated downloading: approved methods / consent and permitted reuse need consideration separately. Public visibility must not be relabeled as an unrestricted open-data license. [TWSE terms, sections 4–9](https://www.twse.com.tw/zh/terms/use.html)

4. The official OpenAPI landing page was reachable but produced no parseable text in this bounded browser retrieval. A search scoped to its domain did not establish a T86 publication/version contract. This is an access/search limitation, not proof that no relevant API documentation exists. [TWSE OpenAPI](https://openapi.twse.com.tw/)

5. Government open-data results included an **OTC / TPEx** institution-detail dataset with daily update frequency and a free license, plus a suggestion requesting a corresponding listed-company dataset. Neither proves the listed TWSE T86 release hour, revision behavior, or license. Do not transfer TPEx metadata to TWSE. [OTC dataset](https://data.gov.tw/dataset/11856), [listed-company data request](https://data.gov.tw/suggests/136987)

## Conservative prospective interpretation (engineering inference)

A fixed exchange publication schedule is not logically required to demonstrate that a particular captured version was observable **after** a successful capture. An immutable byte capture, validated response identity, trusted local request/completion times, and a content hash can support an observation-based `available_at`. Use no earlier than completion of the complete valid response and any required ingestion validation. This is an inference from observation mechanics, not a claim made by TWSE's documentation.

For a first-valid-version policy, preserve the first accepted payload and its capture manifest. A later different payload must become a separate revision with its own observed timestamp, or be quarantined; it must never silently replace bytes in an earlier decision's input. A decision must reference a concrete version whose accepted availability precedes its cutoff. A same-date repeat with an identical hash supports stability only between those two observations; it cannot prove that there were no earlier or future revisions.

Missing or late captures require fail-closed behavior, not a fabricated release time. A source trade date, HTTP response Date, or current historical download alone is insufficient to assign the payload a historical first-publication time. Capture-derived availability supports prospective provenance; it cannot backdate newly downloaded history to the original trading day. The specific pipeline must still verify timestamps, durable storage, selection rules, and audit linkage before any gate determination.

The parent executor separately owns raw capture and repeat-hash evidence. Its reported repeat is not independently re-downloaded or certified by this documentation note.

## Bounded search record

Queries were restricted to documentation questions, principally official TWSE domains:

- `site.twse.com.tw 三大法人 買賣超 日報 更新 時間 更正`
- `site.twse.com.tw T86 更新 更正 資料`
- `site.data.gov.tw 三大法人 買賣超 日報`
- `site:twse.com.tw "三大法人" "更正" "資料"`
- `site:twse.com.tw "T86" "時間"` / `"修正"`
- `site:twse.com.tw "三大法人買賣超日報" "更新"` / `"提供" "時間"`
- `site:twse.com.tw "三大法人買賣超日報" "更正"`
- `"T86" site:openapi.twse.com.tw`

Directly opened the public T86 documentation page, official terms, OpenAPI landing page, and government suggestion. Search results incidentally returned dated report snippets; no historical dataset was downloaded, parsed, joined, or used for outcome analysis. No paid e-shop delivery schedule or third-party release-hour assertion was accepted as a free T86 contract. No comprehensive absence claim is warranted by this bounded search.

## Research disposition

This initial bounded-search disposition predates the separately authorized single-date schema probe below.

There is direct primary-source support for original-transaction statistics, but not a universal no-overwrite guarantee or fixed free-publication SLA in the examined documentation. Prospective observed-version availability is a defensible conservative design if the executor verifies its immutable capture chain. Historical first-publication timing and arbitrary retrospective versions remain unproven by these sources. Final gate certification belongs to the main executor's combined documentation, capture, and implementation evidence.

## Authorized historical schema probe: 2017-01-03

A later bounded assignment authorized one historical date, schema only. The Chinese `/rwd/zh/fund/T86` request failed with HTTP 307; the official `/fund/T86` JSON route returned HTTP 200. Capture completed at `2026-09-25T04:55:53.405967+00:00`. Raw/provenance directory: `DATA/raw/job3_t86_rebuild_20260925/schema_probe/9edd1462b50444b2ae6b1caad3c75922/`; raw SHA256 `ea83ef3d4ca34b2bdcfadfb7bc749825f80bd09d8738ea5dd5af7ee17eca7604`, 621,622 bytes, 5,354 rows. No per-security values were emitted or used in this research. [Exact official Chinese source](https://www.twse.com.tw/fund/T86?date=20170103&selectType=ALL&response=json)

The Chinese response has 16 fields including code and name; `groups` is null. Zero-based fields 2–4 identify foreign buy/sell/net; 5–7 investment trust buy/sell/net; 8 dealer net; 9–11 proprietary-dealer buy/sell/net; 12–14 hedge-dealer buy/sell/net; 15 institution total. There is no separate foreign-dealer column. Native notes identify the institution types and original-transactions basis, but do not explain a split transition. This supports a distinct `LEGACY_UNSPLIT` schema interpretation, not automatic equivalence to the modern foreign-net field explicitly excluding foreign dealers. Do not infer absent foreign dealers are zero, silently translate misleading legacy English labels, or treat an arithmetically matching total as semantic-continuity proof. [Retained official response](https://www.twse.com.tw/fund/T86?date=20170103&selectType=ALL&response=json)

Supplementary official-domain searches for `2017 外資自營商 統計` and `106 外資自營商 增` did not establish a free T86 transition notice or a safe reconstruction of the missing split. Paid-product results were not adopted as this route's contract. The one-date probe establishes explicit legacy labels and missing split; modern-equivalent foreign exposure remains fail-closed absent stronger same-source mapping evidence. Trust/dealer components have individually explicit labels, but their formal acceptance still needs executor validation and continuity scope rather than this note's certification.

### Same-date EN / ZH source-normalization correspondence

A separately authorized retained-payload comparison joined only by stripped security code, normalized comma-separated integer shares, and emitted counts only. EN raw: `DATA/raw/job3_t86_rebuild_20260925/historical/2017-01-03/9250e372630e4b3fbb12e149e0bae4f4/payload.json.gz`, decompressed SHA256 `1665cb034755e503529c3e2467a087f4e5397da79b150403a1be933f9e1e27c6`. ZH raw/provenance is the probe above. Both responses contain 5,354 rows and 5,354 unique keys; intersection 5,354; EN-only 0; ZH-only 0; duplicate-key counts 0 in both.

| Source field correspondence (zero-based) | Mismatches among 5,354 matched keys |
| --- | ---: |
| EN 3 vs ZH 4: legacy foreign net | 0 |
| EN 6 vs ZH 7: trust net | 0 |
| EN 7 vs ZH 8: dealer net | 0 |
| EN 14 vs ZH 15: institution total | 0 |

This full-row correspondence, together with explicit Chinese labels, supports mapping the observed English positions to `LEGACY_UNSPLIT` semantics despite misleading English labels / stale groups. It does not prove that every historical date shares this schema or that legacy foreign net is equivalent to modern ex-foreign-dealer net. Any broader decoder must explicitly recognize the legacy schema and preserve that continuity caveat. This was source normalization only: no strategy joins, outcome labels, performance calculations, or per-security values were emitted.

## Follow-up: transition notice and low-revision exception assessment

Bounded official-domain searches combined `外資自營商` with `106年`, `2017`, `新增`, `調整`, `公告`, `修正`, and `統計`, plus `三大法人買賣超日報 公布時間` and `12月18日 外資 統計`. No directly applicable free T86 schema-transition announcement or fixed next-session publication guarantee was established. This follow-up did not download additional panels or retry around access limits. Incidental non-official results and paid-product metadata were not adopted.

Official report notes do establish that foreign-dealer flows are **already included in dealer flows**, so the separate foreign-dealer column is not added again to institution totals. This is a no-double-counting rule, not exclusion of all foreign-dealer activity from the combined total. The same note appears in official related institution reports, while the legacy T86 page presents foreign/trust/dealer categories without the separate split. [TWSE institutional report explanation](https://www.twse.com.tw/fund/TWT54U?date=20190715&response=html&selectType=01), [legacy T86 explanation](https://www.twse.com.tw/fund/T86?date=20171006&response=html&selectType=01)

The project policy's low-revision exception merits an affirmative assessment rather than an automatic rejection for missing exact old timestamps. T86 is a daily transaction-flow aggregation, and its native exclusion of subsequent brokerage error/account adjustments is positive evidence that the intended values do not await those later filings. A conservative next-trading-session rule can therefore be a **reconstruction assumption** considered under that exception; it must not be presented as exact historical observation or source-guaranteed release timing. [Native original-transactions basis](https://www.twse.com.tw/fund/T86?response=html)

The remaining substantive questions are narrower: (a) whether a complete report using these semantics was ordinarily available before the chosen next-session cutoff, rather than a partial intraday edition; (b) whether identified historical schema regimes preserve the required field meanings, with legacy unsplit foreign values segregated; and (c) whether known defects/revisions, actual failed dates, and missing security rows are explicitly censored. Unknown theoretical publisher error is not itself proof of high revision risk; conversely, the original-transactions note does not prove a bounded publication deadline. A final historical verdict should identify which concrete condition fails or document the supported conservative assumption and residual risk. Missing historic live captures alone must not decide it. No new evidence here proves legacy foreign is modern ex-foreign-dealer foreign, and unrelated corporate-action / entitlement risks should not be imported into this daily-flow assessment.

## Official calendar context: next-session witness

The official 2026 TWSE market holiday table lists **2026-09-25** as Mid-Autumn Festival closure and **2026-09-28** as Teachers Day closure. September 26 and 27 are Saturday and Sunday. Consequently, the next **scheduled** trading session after 2026-09-24 is **2026-09-29**, subject to any extraordinary subsequent closure. As of this research on September 25, September 29 has not happened and is not an observed actual session. [Official TWSE market calendar](https://www.twse.com.tw/holidaySchedule/holidaySchedule?response=html)

Therefore the immutable 2026-09-24 report captures completed on 2026-09-25 precede the next scheduled trading session. This supplies a concrete capture-before-next-session witness; treating September 25 as a missed next trading day would be incorrect. The multi-day holiday interval cannot establish a normal overnight publication deadline or prove the same timing for every historic date. It strengthens, but does not by itself certify, the conservative next-session reconstruction case under the low-revision policy. No market values or outcome labels were used for this calendar check.

For the historical range's terminal boundary, the same official table explicitly identifies **2026-01-02** as the first trading day of the new calendar year and **2026-01-01** as closed. Thus the next trading session following **2025-12-31** is **2026-01-02**; this is calendar metadata only, not permission to inspect 2026 prices or outcomes. [Official calendar, January entries](https://www.twse.com.tw/holidaySchedule/holidaySchedule?response=html)
