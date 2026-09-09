# Monster50 Industry Source Pack

Status: `CENTRAL_RESEARCH_PACK__NOT_MODEL_AUTHORITY`

Purpose: provide Codex a pre-researched, official-source manifest for rebuilding 2017-2025 PIT industry intervals without requiring Codex to browse/search for sources. Codex should consume this pack mechanically, parse/normalize the specified sources, and fail closed on uncovered periods or conflicts.

## Target output schema

`code, market, industry_code, industry_name, valid_from, valid_to, announcement_date, effective_date, source_type, source_url, source_document_id, source_snapshot_date, available_at, pit_status, crosscheck_status, notes`

## Source manifest

| Priority | Scope | Market | Source / document | Coverage / effective date | Required fields / facts | Intended use | Source status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P0 | Baseline snapshot | TWSE listed | Government Open Data: 上市公司基本資料 | Current official snapshot; dataset listed since 2015 | 出表日期, 公司代號, 產業別, 上市日期 | Baseline/end-state source when a historical snapshot/export can be materialized; never backfill current classification into history | VERIFIED_OFFICIAL_DATASET |
| P0 | Baseline snapshot | TPEx listed | Government Open Data: 上櫃公司基本資料 | Current official snapshot; dataset listed since 2015 | 出表日期, 公司代號, 產業別, 上櫃日期 | Baseline/end-state source when a historical snapshot/export can be materialized; never backfill current classification into history | VERIFIED_OFFICIAL_DATASET |
| P0 | Historical cross-check candidate | TWSE listed | Government Open Data: 上市公司各產業EPS統計資訊 | Dataset includes 年度, 季別, 公司代號, 產業別 | 年度, 季別, 公司代號, 產業別 | If historical quarters are actually retrievable, use as additional PIT snapshot/cross-check. Do not assume archive availability until verified | VERIFIED_SCHEMA_ARCHIVE_UNCONFIRMED |
| P0 | Historical cross-check candidate | TPEx listed | Government Open Data: 上櫃公司各產業EPS統計資訊 | Dataset includes 年度, 季別, 公司代號, 產業別 | 年度, 季別, 公司代號, 產業別 | Same as TWSE EPS dataset | VERIFIED_SCHEMA_ARCHIVE_UNCONFIRMED |
| P0 | Listing entry | TWSE listed | Government Open Data: 最近上市公司 | Official listing records | 公司代號, 股票上市買賣日期 | Identify post-baseline entrants; initial industry must be taken from first official industry-bearing source observed on/after listing | VERIFIED_OFFICIAL_DATASET |
| P0 | Industry taxonomy rule | TWSE listed | TWSE 上市公司產業類別劃分暨調整要點 | Ongoing rule; annual review plus exceptional adjustments allowed | Rule 5 annual/exception adjustment semantics | Governance for event completeness: search annual and exceptional reclassification events | VERIFIED_OFFICIAL_RULE |
| P0 | Reclassification event | TPEx | 證櫃監字第10702005461號 | Effective 2018-07-01 | code, old industry, new industry, effective date | Apply exact interval transition for listed codes | VERIFIED_OFFICIAL_EVENT |
| P0 | Reclassification event | TPEx | 證櫃監字第10802006871號 | Effective 2019-07-01 | code, old industry, new industry, effective date | Apply exact interval transition | VERIFIED_OFFICIAL_EVENT |
| P0 | Reclassification event | TPEx | 證櫃監字第11002006321號 | Effective 2021-06-01 | code, old industry, new industry, effective date | Apply exact interval transition | VERIFIED_OFFICIAL_EVENT |
| P0 | Reclassification event | TPEx | 證櫃監字第11102010201號 | Effective 2022-06-01 | code, old industry, new industry, effective date | Apply exact interval transition | VERIFIED_OFFICIAL_EVENT |
| P0 | Taxonomy + mass reclassification | TPEx | 證櫃監字第11200554281號 + 證櫃監字第11202011201號 | Effective 2023-07-03 | taxonomy changes plus 56-company reclassification list | Apply taxonomy-version change and company transitions; electronic commerce -> digital/cloud, trading/department-store -> household, new green/sports categories, tourism rename | VERIFIED_OFFICIAL_EVENT |
| P0 | Reclassification event | TPEx | 證櫃監字第11302010341號 | Effective 2024-06-03 | code, old industry, new industry, effective date | Apply exact interval transition | VERIFIED_OFFICIAL_EVENT |
| P0 | Taxonomy + mass reclassification | TWSE | 臺證上一字第1121802250號 | Effective 2023-07-03 | 47 companies, old/new industry via attachment, taxonomy additions | Apply 2023 taxonomy-version transition and listed-company industry moves | VERIFIED_OFFICIAL_EVENT |
| P1 | Historical structure cross-check | TPEx | TPEx annual yearbooks (e.g. 106, 109) | Annual publications | 新上櫃公司彙總, 產業類別分布 | Use only as completeness/cross-check evidence; not a substitute for code-level event data unless tables provide code + industry | VERIFIED_OFFICIAL_PUBLICATION |
| P1 | Monthly industry-bearing snapshots | TWSE listed | Government Open Data: 上市公司每月營業收入彙總表 | Schema includes 資料年月, 公司代號, 產業別 | 資料年月, code, industry | Use only if historical monthly records can be retrieved; do not assume API is archival | VERIFIED_SCHEMA_ARCHIVE_UNCONFIRMED |
| P1 | Monthly industry-bearing snapshots | TPEx listed | Government Open Data: 上櫃公司每月營業收入彙總表 | Dataset available since 2017; schema includes 資料年月, 公司代號, 產業別 | 資料年月, code, industry | Same; useful as a cross-check if historical records can be materialized | VERIFIED_SCHEMA_ARCHIVE_UNCONFIRMED |

## Official URLs

| Source key | Official URL |
| --- | --- |
| GOV_TWSE_COMPANY_MASTER | https://data.gov.tw/dataset/18419 |
| GOV_TPEX_COMPANY_MASTER | https://data.gov.tw/dataset/25036 |
| GOV_TWSE_EPS_INDUSTRY | https://data.gov.tw/dataset/20756 |
| GOV_TPEX_EPS_INDUSTRY | https://data.gov.tw/dataset/20757 |
| GOV_TWSE_RECENT_LISTINGS | https://data.gov.tw/dataset/11542 |
| GOV_TWSE_MONTHLY_REVENUE | https://data.gov.tw/dataset/18420 |
| GOV_TPEX_MONTHLY_REVENUE | https://data.gov.tw/dataset/56510 |
| TWSE_INDUSTRY_RULE | https://twse-regulation.twse.com.tw/TW/law/DAT08.aspx?FLCODE=FL007104 |
| TPEX_2018_RECLASS | https://www.tpex.org.tw/storage/eb_data/10705/10702005461.htm |
| TPEX_2019_RECLASS | https://www.tpex.org.tw/storage/eb_data/10805/10802006871.html |
| TPEX_2021_RECLASS | https://www.tpex.org.tw/storage/eb_data/11005/11002006321.html |
| TPEX_2022_RECLASS | https://www.tpex.org.tw/storage/eb_data/11105/11102010201.html |
| TPEX_2023_TAXONOMY | https://www.tpex.org.tw/storage/eb_data/11203/11200554281.html |
| TPEX_2023_RECLASS | https://dsp.tpex.org.tw/web/announcement/announcement_detail.php?content_file=MTEyMDIwMTEyMDEuaHRtbA%3D%3D&content_number=MTEyMDIwMTEyMDE%3D |
| TPEX_2024_RECLASS | https://www.tpex.org.tw/storage/eb_data/11305/11302010341.html |
| TWSE_2023_RECLASS | https://www.twse.com.tw/rwd/zh/announcement/announcement_detail?id=346FAB95F87B11EDB2DA005056BE380E&response=html |

## Known gaps that Codex must NOT browse to solve

Central research still needs to supply/confirm before reconstruction begins:

1. TWSE annual/exception reclassification documents for 2017, 2018, 2019, 2020, 2021, 2022, 2024, 2025.
2. TPEx annual/exception reclassification documents for 2017, 2020, 2025; also any exceptional non-annual events outside the listed set.
3. A historical 2017 baseline snapshot for every TWSE/TPEx code in the Monster50 relevant universe, or an official historical snapshot source that can establish it.
4. 2025 end snapshot materialization for reconciliation.
5. Post-baseline TPEx listing-entry source equivalent to the TWSE recent-listing source, if not derivable from an official company master snapshot with listing date.

Until those gaps are filled, this pack is `SOURCE_MANIFEST_PARTIAL` and MUST NOT be handed to Codex as a complete reconstruction input.

## PIT reconstruction rules for eventual Codex job

- Use announcement/effective dates exactly as published. `valid_from = effective_date` for reclassification events unless the official source states another operational date.
- For a newly listed code, do not assign an industry before the first official classification available at or after listing.
- Never backfill a current classification into an earlier period.
- Taxonomy renames/merges/splits must be versioned as taxonomy events, not silently normalized across history.
- If old-industry in an event does not match the currently reconstructed interval, mark `SOURCE_CONFLICT` and stop that code; do not auto-correct.
- Missing evidence remains `SOURCE_MISSING`; do not infer from business description or modern portals.
- 2026 remains sealed and outside this source pack.

