# Job 1 Rapid20 Proxy Source And Capacity Audit

Status: `RESEARCH_PROXY_COMPLETE__NOT_FORMAL_FREEZE`

## Source Closure

The read-only Run One annual market packages provide 4,216,976 normalized daily OHLCV rows for 2017-2025. A daily 2017 official TWSE anchor previously reconciled 951 common OHLCV rows exactly. This audit additionally materialized annual official TWSE `TWT49U` ex-right/ex-dividend reference-price responses for 2017-2025: 9,002 events across 1,178 securities.

Each response is preserved under ignored `DATA/raw/monster50_pit/TWSE/ex_right/<year>/` with raw-byte SHA256 recorded in that year's manifest. The reproducible route is `https://www.twse.com.tw/rwd/en/exRight/TWT49U?response=json&startDate=YYYY0101&endDate=YYYY1231`.

Historical endpoint retrieval does not prove original response vintage. The resulting source class remains `PIT_PROXY_RESEARCH_ONLY`, never `PIT_CERTIFIED`.

## Raw-Price Convention

The replay uses raw OHLCV only. For every official event, the event date and the following 60 trading sessions for that security are marked `ca_quarantine60=true`; those rows cannot generate entries. Event information is treated as available only after the event-date close, with execution no earlier than the next session.

## Rapid20 Proxy Result

`R20-R2-D32STYLE-PRIOR-YEAR-PROXY-V1` fits the fixed D32-style quantiles only on the immediately preceding completed calendar year and applies them to the next year. It uses `ret60`, `ret10`, `vol20`, `vol5_20`, and `rs20`; no labels, PnL, MFE, MAE, or 2026 rows enter Select/Entry.

Without execution capacity, the proxy emitted 729,013 entries, which is not deployable. The existing workspace execution contract supplies a fixed non-outcome-derived maximum of five routine daily actions. Strong tier precedes Weak; each tier uses same-day observed technical values for a deterministic tie-break. With that constraint, the 2018-2025 research proxy emitted 9,705 entries across 96 active months, with a maximum of five entries per date. All selected entries were Strong; Weak was capacity-crowded out.

| Year | Entries | Strong | Weak |
| --- | ---: | ---: | ---: |
| 2018 | 1,235 | 1,235 | 0 |
| 2019 | 1,210 | 1,210 | 0 |
| 2020 | 1,225 | 1,225 | 0 |
| 2021 | 1,220 | 1,220 | 0 |
| 2022 | 1,230 | 1,230 | 0 |
| 2023 | 1,190 | 1,190 | 0 |
| 2024 | 1,210 | 1,210 | 0 |
| 2025 | 1,185 | 1,185 | 0 |

## Decision

This resolves the Rapid20 corporate-action unknown for quarantined research replay, but does not certify a formal source chain. The all-Strong result and high density mean this is not a selected or freeze-ready Rapid20 configuration. D46 Fast may be evaluated only as a downstream diagnostic; D56/D58 remains unresolved and excluded.
