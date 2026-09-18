# Discussion Brief

Status: `DISCUSSION_AND_HISTORICAL_RECOVERY_AID`

This brief is not current authority. Read `CENTRAL/CURRENT_STATUS.md` for mutable state and the cited results for historical conclusions.

## Job37B user-directed stop and resume aid (2026-09-12)

The user explicitly directed Job37B to stop after checkpoint `aa770d4fe8604b270f355112ee4f510e1ce602ba`. This is an authorization stop, not a claim that the remaining source paths were exhaustively investigated or that their contracts are conceptually irreducible. The checkpoint has 39 `PIT_CERTIFIED_MATERIALIZED` sensors and 30 pending contracts. A future continuation requires a fresh explicit dispatch; it must start from the Job37B checkpoint and not reacquire this task's retired RUNNING lock.

### Windows Downloads inventory retained in place

All 11 Job37B-related files remain in `C:\Users\User\Downloads`; none were deleted or moved. Ten have byte-identical canonical raw copies whose SHA256 is preserved in the cited source manifests. The remaining ZIP is a duplicate wrapper rather than an unprocessed data payload.

| Downloads file | SHA256 | canonical raw/provenance status |
| --- | --- | --- |
| `PMI歷史資料.xlsx` | `a05d61fe6d3002bb4ad94979a8ce8a651194c9fe89981506b1086d8735dc1c44` | ingested: `DATA/raw/tw_g/job37b_20260912/ndc_pmi_release_xlsx/20180102_pmi_history_release.xlsx` |
| `PMI+歷史資料.xlsx` | `bf963ed31bf78e9b1776a612bca5cf525f476d544f2421e1a56deab26dc71e52` | ingested: `DATA/raw/tw_g/job37b_20260912/ndc_pmi_release_xlsx/20200102_pmi_history_release.xlsx` |
| `NMI歷史資料.xlsx` | `65eaa17e9040a013de92691cb10933b18bfc131ca584850ff06012c3656e4871` | ingested: `DATA/raw/tw_g/job37b_20260912/ndc_nmi_release_xlsx/20180102_nmi_history_release.xlsx` |
| `NMI+歷史資料.xlsx` | `a34d3609af96cf30731f13666fe5663dc2ee1d254a210591bec9178ab841a5e1` | ingested: `DATA/raw/tw_g/job37b_20260912/ndc_nmi_release_xlsx/20200102_nmi_history_release.xlsx` |
| `NFCI_4.zip` | `462baf13cdf4fa81538682a8830e60b556cf234afc23110c67f0c9c0c3a48fd8` | ingested: `DATA/raw/tw_g/job37b_20260912/alfred/NFCI_initial_release_2017_2025.zip` |
| `fsi.csv` | `fd0a15d832111994fb994cd39567b00bdf701cb7456193e15ab8244f70510dd7` | ingested: `DATA/raw/tw_g/job37b_20260912/ofr/fsi.csv` |
| `CPILFESL_4.zip` | `fd49ef4c833bdfe73458452697ad025c62ff2c30e1c4acab0a48ef8a00fe19ff` | ingested: `DATA/raw/tw_g/job37b_20260912/alfred/CPILFESL_initial_release_all_vintages.zip` |
| `PCEPILFE_4.zip` | `d1ae97f6eb1dbb0d68067a409f8723e479b1bf28508e9c823c120c7ca082a8f9` | ingested: `DATA/raw/tw_g/job37b_20260912/alfred/PCEPILFE_initial_release_all_vintages.zip` |
| `DRTSCIS_4.zip` | `f644e18233dc0540e99ab2339a541205459577c8e2906689902cfce08da369c6` | ingested: `DATA/raw/tw_g/job37_20260912/alfred/DRTSCIS_initial_release_2017_2025.zip` |
| `DRTSCILM_4 (1).zip` | `639af8cdfef88ccbdc762ab7e79a6aaba57481f4d118a7d0cbcc5c8c337178ed` | ingested: `DATA/raw/tw_g/job37_20260912/alfred/DRTSCILM_initial_release_2017_2025.zip` |
| `DRTSCILM_4.zip` | `387092a2fb9098d35ee8dec00eaccd7d06c3ad8420b7abbf26042cddb76a1fed` | not byte-ingested. Its `README.txt` and `obs.,_initial_release_only.csv` inner-entry SHA256 values exactly equal the ingested `DRTSCILM_4 (1).zip`; retain as an unconsumed duplicate ZIP wrapper until an explicit cleanup decision. |

Hashes for the 39-sensor checkpoint, including the ten canonical raw paths above, are in `DATA/derived/tw_g_job1/historical_daily_foundation_job37b_20260912/source_manifest.json`. The P2.4 SLOOS pair is additionally recorded in `RESULTS/JOB37_TWG_FREE_ONLY_SENSOR_RECOVERY_DEPENDENCY_MANIFEST_20260912.json`.

### Unresolved external work and exact resume pointers

- Current incomplete family: P3.8, which needs a PIT-consistent TWSE foreign-investor net-share (`T86`) numerator and market total-share (`MI_INDEX`, `MS`) denominator. The lawful partial response cache is retained at `DATA/raw/tw_g/job37b_20260912/twse_p38/`; it is not a certified panel. Resume from the earliest missing trading sessions, preserve only schema-valid official responses, and keep the Anti-DDoS boundary intact.
- Next official alternate route investigated: P6.1 MOEA industrial-production history. The official monthly-report index is `https://www.moea.gov.tw/Mns/dos/content/SubMenu.aspx?menu_id=15702`; a dated 2017 December attachment was identified as `https://www.moea.gov.tw/MNS/DOS/content/wHandMenuFile.ashx?file_id=17399`, but no raw artifact was accepted. Resume by obtaining dated official report attachments through a lawful route and establishing release-time availability before parsing.
- All other remaining contracts, their exact/replacement gates, shared-denominator constraints, and source-specific evidence are owned by `DATA/derived/tw_g_job1/historical_daily_foundation_job37b_20260912/sensor_source_certification_matrix.csv` and its adjacent `source_manifest.json`. Do not treat this brief as a replacement for those files.

## Historical Decision Surface (non-authoritative)

TW-G final all-pools source closure meets its historical source/coverage acceptance: 12 sensors are materialized, all other sensors have final explicit NAs, P3 reaches 65% coverage over 1,942 operational dates, P2 is operational on 333 dates after CBC call-loan warm-up, and formal G is no longer universally NA.

This is a GPT freeze-review gate, not self-approval for G-conditioned alpha work. The final matrix distinguishes unavailable/not-PIT-safe public sources from formula/denominator gaps; no current-history backfill or proxy substitute was accepted.

Monster50 censored research remains separately permitted on 3,028 CA-no-event trades and 9,047 CA-clean labels. The 70 crossing trades, 250 crossing labels, and 111 source-missing corporate-action events still block formal full-sample freeze.

## Boundaries

- 2026 remains sealed until Job 5.
- Run One remains read only.
- No Job 2 work is authorized.
- No automatic follow-on is authorized after this review package.
