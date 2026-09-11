# Job 1 Core Trade Model Comparison

Status: `FINAL_TRADEOFF__RAPID20_REJECTED__MONSTER50_SOURCE_DECISION_REQUIRED`

| Lane | Historical current lineage | Outcome-safe rebuild | Validation result | Selection |
| --- | --- | --- | --- | --- |
| Monster50 | D31/D36, outcome-selected | `M50-R2-D31STYLE-V1` | Not run: dated industry intervals are required by deployed inputs and unavailable. | None |
| Rapid20 | D93-8 -> D32/D36 -> D46, D32 thresholds outcome-selected | `R20-R2-D32STYLE-PRIOR-YEAR-PROXY-V1` + `D46-FAST-T30-10BD` | 9,296 research-proxy trades; average +0.35%, median -1.65%, loss rate 55.9%; rejected. | Rejected |

Rapid20 uses a read-only OHLCV proxy and official 60-session corporate-action quarantine, therefore results are diagnostic rather than formal. Monster50 cannot be compared until the user resolves its required dated-industry source versus an explicitly approved industry-free challenger.
