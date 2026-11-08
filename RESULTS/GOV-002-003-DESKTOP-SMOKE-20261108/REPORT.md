# 002 桌面 do job 正式驗收

從乾淨的 002 checkout 同步 GitHub main `60d0ae4b3f9aa891f78e5c4f89d3aab14239ffde`，
正式受理固定 INPUT `01d831e7623e82cebfcc9b530dbde5ad5421ccb2`，遠端讀回
`76770fa40c25663b810a5e31c6b1c8945113a562` 上的 RUNNING。

主 Writer 的本回合原生日誌顯示 `gpt-6.1-sol / high`，與工單 L3 映射相符。
受理和整合維持同一回合及配置，未切換主模型。本次受理實測涵蓋配置相符的
情境。配置不同的情境由前案治理提交的隔離回歸覆蓋。

Planner 因 L1 需要不同配置，依目前宿主 schema 送出一次
`collaboration.spawn_agent`，唯讀範圍是 `CENTRAL/AI_RUNTIME_LEVELS.json`。
宿主回傳 `/root/l1_desktop_readback`，子工作回報 `LUNA_MEDIUM gpt-6-luna medium`。
Writer 核對同回合的宿主回傳、FINAL_ANSWER、子回合完成及正確欄位後採納。
整合工具接受此完成事件，並驗證重複整合會被拒絕。

| 證據 | 觀測值 |
| --- | --- |
| 主 Writer / turn | `01a1b917-f969-71b0-b767-72d2cc294418` / `01a1b990-e931-70b3-9d4a-c5cfbf5e9efa` |
| 子工作 / 子回合 | `01a1b992-9a33-7773-ad68-8a070ed033d1` / `01a1b992-9afe-78f2-8a26-7ed1cc234536` |
| Packet SHA-256 | `c4f2b3be2584442d2daa8373d435186bee1182c8db92ae2a8c9988b28ad5116b` |
| Native call SHA-256 | `c6ba0a5207d458e7bc23e9e14f1ba9c359845ac1df72a2f6fafff031835598f4` |
| 宿主呼叫 / FINAL_ANSWER | `call_8fd235fee03d40e491d80da09f1f31a1` / `amsg_01a1b992-d6c8-7723-871f-35c9a3608726` |
| 已整合完成事件 SHA-256 | `8422054071ca0b18efd8ca1b570cc13cb4519bb00d43d25c78c34c431b4496b9` |

工具回傳及子 Agent 自報的 runtime 證據為 UNKNOWN。父 Writer 另核原生子回合日誌，
觀測到實際配置為 `gpt-6-luna / medium`，與請求相符。驗收範圍為桌面入口。
成果 SHA、遠端治理 CI 與 Writer 停寫位置由同一 TASK 的終態記錄。
