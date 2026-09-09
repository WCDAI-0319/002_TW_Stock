# Job 1 Core Trade Model Comparison

Status: `FINAL_TRADEOFF__MONSTER50_SOURCE_DECISION_REQUIRED__RAPID20_PROXY_CANDIDATE_ONLY`

| Lane | Original-definition result | Outcome-safe reconstruction | Current validation | Selection |
| --- | --- | --- | --- | --- |
| Monster50 | D47/D31-D36 primary plus D50-QUALITY/BALANCED coverage alternatives require dated industry intervals that remain unavailable. | `M50-R2-D31STYLE-V1` is preserved but cannot be tested without its controlling inputs. | Blocked before formal Stage A/B/C; no static mapping used. D69/D72 scope is recorded but not isolated. | None |
| Rapid20 | D46 Fast/Max/Balanced, D58 proof-fast, and D62 lineage recovered; D63 composite remains historical-only. | `R20-R2-D32STYLE-PRIOR-YEAR-PROXY-V1` + `D46-MAX-T40-20BD`. | 9,599 2018-2025 research-proxy trades, 0.97% average, -3.00% median, 1.13 PF, 5/8 positive years. D58 and D62 next-open challengers fail incrementally. | Research candidate only |

Rapid20 is no longer rejected on the raw Fast baseline. It is not freeze-ready because its OHLCV and threshold source chain is `PIT_PROXY_RESEARCH_ONLY`, and Max improves winner capture at the cost of deeper loss tails. Monster50 remains the primary lane but cannot be validated until its original source gap is resolved.
