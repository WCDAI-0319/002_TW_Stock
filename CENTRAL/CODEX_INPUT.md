task_id: JOB5-NOVEMBER-G-EVENT-SOURCES-20261122
mainline_job: JOB5
task_kind: data_check
uses_2026_outcomes: false
work_class: L3
user_authority: direct-user-20261122-dispatch-00234
scope_paths: RESULTS/JOB5-NOVEMBER-G-EVENT-SOURCES-20261122/REPORT.md, RESULTS/JOB5-NOVEMBER-G-EVENT-SOURCES-20261122/EVIDENCE
expected_deliverable: 重建 2026/11/02–11/20 七池原 G 與早警版逐日訊號、各池當時可用時間與覆蓋率、首次警報及首個可執行開盤。當時原件不齊交逐池缺口及可確定的局部判定，供協調端計費後避跌及回補。
roadmap_alignment: Job 5／J5.2 倉位控制的獨立事件診斷。前單已凍結規則並結束歷史研究，完成報告留下 11 月事件當時可見來源與可交易時序缺口。此單交該事件的可執行時間線及判定，歷史 KPI 不取 2026。

# 002｜11 月七池訊號補件與回放

原 C_TWStock_13 沿同一執行緒接手。歷史基準與門檻固定在前案 `JOB5-G-WARNING-REENTRY-20261122` 的成果 `c11d75862fa23f925a03ba7ca56b5ce6b307418c`，復用 `EVIDENCE/event-input.md`、`EVIDENCE/infer_g.py` 與已凍結來源指紋。使用者授權區間為 2026/11/02–11/20，暖機只讀所需歷史發布資料。這是獨立事件診斷，正式 Job 5 歷史績效與 2026 正式樣本外階段維持封存。

1. 先用原權重和事件契約列七池原件覆蓋率。優先補 P1 官方加權指數 OHLC／量，以及 P2 信用資金壓力、P3 跨市場的足額原件，再補會影響燈號的缺口。核對公布時點、可用時點與版本，下載時間不等於公布時間。保留原來源、凍結替代及代理的身份，代理只作旁證，從 2026 年起補連續暖機。以既有合法快照及免費公開來源為限，私有原始檔留合規本機。
2. 以原入口重播 11/02–11/20 的原 G 015、現行 Yellow75 與候選逐日燈號及目標部位，列警報可知時點、次一可執行開盤、能否在主跌前降低曝險、未回補狀態及原因。若足以定論就寫明判定，無法區分則標 UNKNOWN，附確切系列與日期。將同日 0050 及候選成交用價格與來源交協調端合併，費後事件對照沿原 002／原 G／候選的單邊 35 bps、T+2 口徑；協調端負責跨帳對照與結論。
3. 交來源指紋、能重現的命令、測試及原生回執，前案無須重跑。保留固定 INPUT、正式帳戶、排程及封存區。無付費、下單或正式升版。
