# TW Stock 台股策略研究

先讀本檔 → [目前狀態](CENTRAL/CURRENT_STATUS.md) → 有派工時讀固定 [CODEX_INPUT](CENTRAL/CODEX_INPUT.md)／[CODEX_JOB_STATE](CENTRAL/CODEX_JOB_STATE.md) → 同一 task_id 的 TASK；策略工作再讀[模型架構與目前版本](MODEL/LATEST_MODEL.md)。過去研究從[單一索引](CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json)找指定報告，不整樹重讀。

現行研究基線為 Job 4 V5，Job 4.5 held250 研究已驗收。研究目標、35 bps 比較規格及下一階段見 [SPEC](CENTRAL/SPEC.md) 與 [Roadmap](CENTRAL/ROADMAP.md)。Job 5 原工單的行政取消和未結案研究留在原紀錄。2026 策略結果封存。

## Authority Map

- `CENTRAL/SPEC.md` owns the project objective, success criteria, and global hard constraints.
- `CENTRAL/ROADMAP.md` owns the approved mainline sequence.
- `CENTRAL/CURRENT_STATUS.md` owns current mainline state and blockers.
- `CENTRAL/OPEN_PROBLEMS.md` owns non-mainline backlog.
- `CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json` owns durable research conclusions, exact evidence and allowed conditions for reopening them; task batons inherit applicable conclusions.
- `CENTRAL/WORKSPACE_POLICY.md` owns workflow, Git, backup, audit, cleanup, and operational rules.
- `CENTRAL/DISPATCH_CONTRACT.md` owns main-only publication, admission, continuation and closure; read it for dispatch creation, modification, repair, resume or readiness validation.
- `CENTRAL/AI_RUNTIME_LEVELS.json` owns concrete runtime mappings for stable capability levels; `CENTRAL/SKILL_ROUTING_POLICY.json` is a checked machine projection of the workflow policy for deterministic skill/runtime/Jev routing; `CENTRAL/ARCHITECTURE_REVIEW_STATE.json` owns deferred review cadence; `CENTRAL/ACTIVE_JOB_CONTRACT.json` owns only the thin active Job pointer/runtime; the effective Decision Envelope composes SPEC, active ROADMAP Job, MAINLINE_AUTHORIZATION, the thin pointer and task delta.
- `MODEL/ARCHITECTURE.md` owns active model architecture, functional Module boundaries, interactions, and Architecture Version.
- `MODEL/LATEST_MODEL.md` is the sole current Module Version composition owner.
- `DATA/DATA_CATALOG.md` and `DATA/SOURCE_MANIFEST.md` own data provenance and source inventory.
- `DATA/PROJECT_DATA_TRUST_POLICY.md` owns which source evidence is admissible for exploratory, formal and paper or LIVE use.
- Managed Module Version snapshots declare their data requirements through `MODULE_VERSION.json` `reference_dependencies`; DATA catalog, source manifest, and trust policy own the underlying facts.

## Folder Map

- `CENTRAL/` contains active authority and concise current recovery aids only; current INPUT and STATE live on main.
- `DATA/` contains data catalogs, source manifests, canonical raw/derived data, and local-only bootstrap archives; derived audit matrices are evidence, not parallel policy.
- `MODEL/` contains `ARCHITECTURE.md`, the active `LATEST_MODEL.md` composition, complete functional Module Version snapshots under `modules/`, and legacy detail/pins that are non-authoritative for current Version selection.
- `RESULTS/` contains compact reports, completed audit evidence, and job outputs.
- Ordinary research Candidates have one lightweight definition/evidence/disposition record in their task evidence. Promoted/material model events retain complete Module Version transactions; `MODEL/LATEST_MODEL.md` alone owns current composition.
- `CODE/` contains implementation.
- `tests/` contains verification.
- `SKILLS/` contains repo-local skills after explicit inheritance audit.
- `tools/` contains repository-operational tooling only, including PGT/Codex communication and ownership-audit helpers. Model/research runners live with their modules under `CODE/`.
- `HISTORY/` contains archived decisions, execution streams, legacy ingress records, and backups. `HISTORY/backup/` contains checkpoint and rollback snapshots.
- `docs/` contains non-authoritative implementation planning notes and project documentation; a dated plan may preserve superseded context but cannot direct current work.

## 派工與驗證

使用 [工具入口](tools/README.md) 查遠端、同步、受理與結案。歷史 gpt-dispatch 規則依當時 Git 版本查閱。

```powershell
python tools/dispatch.py --kind research --work-class L3
python tools/dispatch.py --kind validate --work-class L4 --deep --reason '一般核對不足，深入定位交割時序互動'
python tools/dispatch.py --kind research --work-class L3 --jev
```

這些命令只準備選路／同TASK packet，實際原生派出與回收由主Agent完成。既有主Agent設定不隨子任務改變；模型／effort以AI_RUNTIME_LEVELS為唯一來源。發布／接受／OR外派／完成事件／Jev條件見[派工規範](CENTRAL/DISPATCH_CONTRACT.md)，操作清單見[Planner](SKILLS/execution-planner/SKILL.md)。本檔只提供入口，不另維護第二套流程或模型階梯。

Jev本機路徑設定範例見[jev.example.json](DATA/jev.example.json)；憑證及輸出邊界由[WORKSPACE_POLICY](CENTRAL/WORKSPACE_POLICY.md)管理，單一合法選項直接略過。正常route不為展示API載入key。
