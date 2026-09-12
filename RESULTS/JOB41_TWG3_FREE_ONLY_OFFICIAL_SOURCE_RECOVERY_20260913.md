# JOB41 TW-G3 free-only official-source recovery

Task: `JOB41-TWG3-FREE-ONLY-OFFICIAL-SOURCE-RECOVERY-20260913`
Dispatch input: `fc410cb0b2dd529baa90fcabf781da460aa0b844`
Scope: 2017–2025 TW-G3 source/PIT recovery only; spend `NT$0`; no purchase, quote, inquiry, trial, checkout, or change to formulas, weights, engines, semantics, or 2026/Job 2 work.

## Decision

`EXHAUSTED_NO_NEW_FREE_ROUTE` for every actually reopened, unresolved official family. No new source met every required condition: official/free, previously untried, full required historical interval, original contract semantics, and certifiable decision-time release mapping. Consequently, this task acquired no raw data, made no manifest or engine change, and did not fan out any feature value.

This is a bounded source-family closure, not a claim that no other data exists on the internet. The evaluated paths and precise reopen conditions are recorded in [`JOB41_TWG3_FREE_ONLY_OFFICIAL_SOURCE_CLOSURE_20260913.json`](JOB41_TWG3_FREE_ONLY_OFFICIAL_SOURCE_CLOSURE_20260913.json).

## New-route checks and rejection evidence

| Family | New official free path considered | Result against the frozen contract |
| --- | --- | --- |
| TWSE/TPEx | [TWSE open-data daily market transactions](https://data.gov.tw/dataset/11672), [daily closing data](https://data.gov.tw/en/datasets/11555), and the public OAS metadata | The catalog describes daily/current datasets, not a reproducible 2017–2025 original bulk archive or newly versioned historical endpoint. It does not resolve the JOB39 MI_INDEX/T86 Anti-DDoS/incomplete-cache blocker. |
| TAIFEX | [TAIFEX OAS](https://openapi.taifex.com.tw/) and [major-institution weekly data](https://www.taifex.com.tw/enl/eng3/futContractsWeekView?menuid1=03) | The official history note retains only the past three years for the relevant disclosure and directs older history to application; the [official FAQ](https://www.taifex.com.tw/enl/eng9/tradersQAIS) says historical-data API access is unavailable and historical data requires application. The open endpoints therefore cannot provide the 2017–2025 original foreign-TX positioning panel. |
| MOPS/XBRL | [MOPS IFRS/XBRL entrypoint](https://mops.twse.com.tw/mops/web/t05st10_ifrs), retrieved 2026-09-13 | Direct retrieval resolved to MOPS's official error page, not a dated bulk filing archive. The checked route therefore supplies neither a new 2017–2025 filing-universe bundle nor contemporaneous timestamps/taxonomy/fact provenance; it cannot recover the frozen PIT universe. |
| MOEA/MOF | [MOEA statistical-release query](https://www.moea.gov.tw/MNS/dos_e/bulletin/BulletinQuery_En.aspx?menu_id=33157) and dated export-order release pages | The query describes the visible release set as the last six months. The identified pages did not supply a complete 2017–2025 dated attachment series with original release timestamps; no accepted panel is created. |
| FSC | [FSC financial-industry disclosure/statistics index](https://www.fsc.gov.tw/ch/home.jsp?id=924&parentpath=0%2C4) and [FSC financial-market indicators](https://stat.fsc.gov.tw/), retrieved 2026-09-13 | The official index publishes financial/banking/market indicators; the indicator panel exposes current competitiveness measures (including card statistics) but no original consumer-confidence component or dated 2017–2025 release archive. It therefore cannot cure that semantic gap or certify the release clock. |
| CBC | [CBC selected-interest-rate historical-data route](https://www.cbc.gov.tw/en/cp-511-1876-0EF53-2.html), [interest-rate SDDS specification](https://www.cbc.gov.tw/en/cp-515-29985-C1D35-2.html), and [release calendar](https://www.cbc.gov.tw/en/cp-515-102276-849a0-2.html) | CBC documents a daily weighted-average 10-year yield and provides a current historical table, but no dated vintage/release-attachment chain establishing the required 2017–2025 aligned PIT panel was found. It also does not provide the original P6.8 bankruptcy/business-closure semantics. |
| DGBAS | [DGBAS SDDS/release-calendar specification](https://eng.stat.gov.tw/SDDS/cp.aspx?n=4180&s=1798) and [advance release calendar](https://eng.stat.gov.tw/News_NoticeCalendar_EN.aspx?n=4011&sms=0) | These document current release timing and revisions, not a complete archived attachment/vintage series. They cannot establish every original decision-time value of the frozen DGBAS consumers. |
| US public macro | [FOMC historical-materials archive](https://www.federalreserve.gov/monetarypolicy/fomc_historical.htm), including [2017 SEP material](https://www.federalreserve.gov/monetarypolicy/fomchistorical2017.htm) | The archive is official and free, but it confirms that individual SEP projections are released only after five years. It therefore cannot provide the original individual dot trajectory for 2021–2025 at this task date. A current-table or median substitution would weaken the frozen contract, so no extraction was accepted. |

The existing `COMMERCIAL_STRUCTURED_ORIGINAL_SEMANTICS` closure was not reopened: its remaining original-semantic requirements are explicitly commercial-required and this task forbids generic free substitutions.

## PIT and safety outcome

- No candidate had a complete source row, availability timestamp, decision-time eligibility proof, coverage proof, hash, and deterministic replay evidence. No `PIT_CERTIFIED` claim is made.
- No source artifact was downloaded or promoted; no external data is used in a result.
- No paid-data action or non-binding inquiry was created or sent.
- The prior JOB39 closure remains authoritative except that its eligible future reopen condition is now explicitly narrowed to a genuinely new qualifying free official route (or a separately authorized commercial route where recorded).

## Scoped backup and checks

Before writing task-owned results, JOB41 created `HISTORY/backup/JOB41_20260913_PREMUTATION/` with byte-for-byte copies and SHA-256 records for `CENTRAL/CURRENT_STATUS.md` and `MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv`. The manifest is unchanged because no route qualified.

Focused verification passed: the closure JSON parses with nine family records and zero accepted routes; the frozen sensor-integrity manifest remains byte-identical to its backup; `tools/repository_ownership_audit.py` returned `PASS` with zero violations; and `git diff --check`/working-tree scope were clean for whitespace and limited to JOB41 evidence/status/backup paths. No replay is applicable because there was no accepted acquisition or materialization.
