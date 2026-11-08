# 002 治理適配

依 003 固定來源 `4925370d81b2a6f3b76d720f12fc0801a9aaa663` 的派工契約與
原生回執實作，沿用 002 的同一 INPUT、STATE、TASK 與單一 Writer。002 切換
試跑已於成果 `02bc4044cd38a83c0a938c3c982d1cd41bb52fc7` 通過治理
[CI 42432761025](https://github.com/WCDAI-0319/002_TW_Stock/actions/runs/42432761025)。

- Job 4.5 → Job 5 的專用交易核對前案終態、既有 Job 權威、使用者原生明示
  指令與新舊 Git 身分。一次發布兩份 Job 權威、固定 INPUT、STATE 與 TASK。
  隔離 Git 遠端驗證合法轉段、一般指令拒絕、跨段拒絕、2026 封印，以及
  舊 SHA 重送拒絕。主線仍為 Job 4.5 COMPLETE，Job 5 待獨立授權。
- Writer 證據核對原生 thread、checkout、turn、live tool 和固定交易參數。
  Windows adapter 使用作業系統取得的簽章、應用套件與程序祖先證據，能處理
  宿主不保存明文工具輸入的情境。真實 Windows 唯讀試跑已通過。
  非 Windows 的原生宿主尚未驗證，目前缺可驗證 adapter 時拒絕受理。
- AGENTS、派工契約、工作區政策、Planner 與工具指向 main-only 入口。
  舊控制流程透過固定 Git 版本供歷史查驗。CI 依變更範圍執行受影響的檢查，
  以各 validator 支援的參數呼叫。Job、GIM、G 防守、PIT、模型及資料權威
  仍由 002 原 owner 管理。

Windows probe 使用本 TASK 的遠端 RUNNING `c844c9acf75af55798b3a3138d73467b7ed69e20`、
原 INPUT `bac6716d293fbcc66277c9fab7c1433aaddc8cca`、STATE
`f49f775424887f7ddc10af6a44aae1e964cfeb78` 與原生 turn
`01a1b957-f89b-7bd2-97de-a28d23e4edb3`。宿主回傳 `NATIVE_PROBE_PASS`，
工具證據為 `call_1a252d69e2454258b8ee3d1118c1cfeb`。
最終成果 SHA、遠端治理 CI 與 Writer 停寫證據由同一 TASK 終態記錄。
