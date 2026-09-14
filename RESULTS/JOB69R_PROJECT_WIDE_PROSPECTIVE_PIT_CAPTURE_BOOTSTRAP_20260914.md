# Project-wide Prospective PIT Capture Bootstrap

Task ID: `JOB69R-PROJECT-WIDE-PROSPECTIVE-PIT-CAPTURE-BOOTSTRAP-20260914`

Status: COMPLETE

Recommendation: `PROJECT_WIDE_PIT_CAPTURE_BOOTSTRAP_PARTIAL`

## Scope and outcome

The 68 distinct free-source records underpinning the 86 current dependencies, including all 69 TW-G sensors, were resolved against current authority and processed without reading strategy outcomes. Two authority-supported official TWSE routes were live-captured once. The remaining 66 routes have an explicit `NOT_ATTEMPTED_AUTHORITY_ENDPOINT_UNRESOLVED` blocker because their current authority pointers identify only a source family or series name, not a source-specific free provider/product/endpoint. No route was guessed or substituted with a paid vendor.

| First-capture outcome | Sources |
| --- | ---: |
| `CAPTURED_FIRST_OBSERVATION_PENDING_REPEAT` | 2 |
| `NOT_ATTEMPTED_AUTHORITY_ENDPOINT_UNRESOLVED` | 66 |
| `FORWARD_PIT_CERTIFIABLE` promotions | 0 |

The two retained observations are:

| Source | Official route | Retrieved at (UTC) | SHA-256 | Local immutable metadata |
| --- | --- | --- | --- | --- |
| `SRC_TWSE_LIVE_MARKET` | `https://openapi.twse.com.tw/v1/exchangeReport/STOCK_DAY_ALL` | `2026-09-14T08:29:03+00:00` | `0b1aff71084982ae31d719b47fff2c975205c6173ccb6d083232b4f5eeb23cbe` | `DATA/raw/forward_pit/SRC_TWSE_LIVE_MARKET/20260914T082903_0000/metadata.json` |
| `SRC_TWSE_CA_TERMS` | `https://www.twse.com.tw/exchangeReport/TWT49U?response=json` | `2026-09-14T08:29:03+00:00` | `1cf9c3f602b8d0121976bbd95a7202c4ed5b64340eb324312c50b22b759a0148` | `DATA/raw/forward_pit/SRC_TWSE_CA_TERMS/20260914T082903_0000/metadata.json` |

Raw evidence is append-only local `DATA/raw/` material under the repository data policy; the tracked bootstrap table preserves its identity, paths, hashes, and outcomes.

## Gate discipline

- A single observation is evidence only, so both successful routes remain `FORWARD_PIT_CAPABLE_PENDING_EVIDENCE`.
- No source is historically relaxed, `PIT_CERTIFIED`, or used for 2026 strategy outcome analysis.
- The existing Monster50, Rapid20, and TW-G formal gates remain stricter and unchanged.
- `DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv` continues to map every one of the 86 dependencies through the source registry, and the project validator confirms the exact 69-sensor TW-G set.

## Repeatable next observation

Run the following command on later distinct publication/trading sessions. It creates new source/timestamp directories and cannot overwrite an earlier retained observation:

```powershell
& 'C:\Users\User\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m CODE.research.forward_pit_capture --registry DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv --capture-root DATA/raw/forward_pit --output DATA/derived/project_data_audit/forward_capture_bootstrap_20260914.csv --update-registry --schedule-output DATA/derived/project_data_audit/prospective_capture_schedule.csv
```

`DATA/derived/project_data_audit/prospective_capture_schedule.csv` specifies the frequency-appropriate evidence still required per source. Before retrying any unresolved source, record its source-specific free endpoint and publication/available-at contract in the registry; do not infer it from a sensor name.

## Evidence

- Source registry: `DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv`
- Bootstrap result matrix: `DATA/derived/project_data_audit/forward_capture_bootstrap_20260914.csv`
- Next-observation matrix: `DATA/derived/project_data_audit/prospective_capture_schedule.csv`
- Capture implementation: `CODE/research/forward_pit_capture.py`

## Workspace hygiene

Focused capture/data/contract tests passed, `tools/repository_ownership_audit.py` returned `PASS`, and `DATA/raw/forward_pit/` remains ignored local raw evidence rather than an untracked canonical artifact.
