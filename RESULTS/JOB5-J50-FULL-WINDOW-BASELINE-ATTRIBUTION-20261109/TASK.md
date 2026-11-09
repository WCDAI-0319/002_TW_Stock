task_id: JOB5-J50-FULL-WINDOW-BASELINE-ATTRIBUTION-20261109
input_blob_sha: b5b146dfffbb49ab7a01926b53f0e4a2aa5bd968
writer_thread_id: 01a1b917-f969-71b0-b767-72d2cc294418
base_commit: a77bc7bb970ab8e5e2d486da3fe72afd60d3bc93
status: COMPLETE
writer_stopped: true
native_codex_started: true
accepted_at: 2026-11-09T07:39:24+00:00
stop_evidence: native-writer-turn/01a1bf3e-cba0-7221-8d65-7a360ab31b48
completion_sha: d70046b221f35d07e1a15a33c44014d5b1e946a3
source_ci_run: 42581701266


## 執行紀錄

- 原 Writer 01a1b917-f969-71b0-b767-72d2cc294418 於 2026-11-09T07:39:24Z 受理唯一 INPUT b5b146dfffbb49ab7a01926b53f0e4a2aa5bd968。受理 invocation b6adf4a8020b4ffda4a6bbd07d982f68；遠端 main 5907ad6193098f6070a783500cd7ba972b079f56、STATE 5b810d3e23b9f8dd99bfdeadcb67c40e169cb544、TASK e8b1edd11d3a078a8e37edee008183ea5c8c8cb4 讀回 RUNNING 後開始。本原生回合 01a1bf3e-cba0-7221-8d65-7a360ab31b48。
- 接受配置 L3／SOL_HIGH，mapping digest 73020ed44cbd8bba73edb72e6633d6407bf209cb77cd2eb4742cdf5004e7ef8d，plan digest 759090387eed0b4a899f69e602217777cd2379e0121c42d73f11e5302e1e79b7。單 Writer 維護同一歸因資料集。資料拼接、歸因及決策判讀依前項輸出串接，無獨立子包。 [接受快照](EVIDENCE/accepted-runtime-plan.json)
- 事前固定歸因口徑；重用 1,808 日與 140 日兩組封存帳，逐日勾稽交易、費用、收付、權益、部位及 NAV，再核同日與年度配對。1,943 個可評估收盤，1,942 個窗內可評估盤前，另有五個只執行風控的盤前及一個期初起算日。 [研究報告](REPORT.md) · [證據索引](EVIDENCE/attribution-summary.json)
