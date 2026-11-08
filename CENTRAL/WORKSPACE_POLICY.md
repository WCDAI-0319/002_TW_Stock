# 工作、Git與資料保存

## 寫入範圍與身分

本工作副本僅屬 WCDAI-0319/002_TW_Stock。Run One（001_stock-strategy，原資料根 飆股）及其他 Repo 遞迴唯讀，只對002提交／push。修舊程式使用本工作副本。

運算輸出、快取、日誌、本機路徑、暫存及金鑰設定使用被Git忽略的DATA/local或程序環境。研究報告／交付物放RESULTS；不覆寫既有帳戶、原始資料、計算來源、FREEZE或歷史報告。新策略另存工作版本；2026 策略結果依 SPEC 封存。

## Git與保存

已授權單線研究／治理預設直接commit／正常non-force push main；只有真實修改衝突或獨立重構需要才用branch／PR，沒有任意merge／部署授權。push前核修改範圍、原HEAD及遠端；移動或衝突先查證，保留無關變更。ChatGPT GitHub Plugin寫入詢問是帳戶設定，與Codex獨立Git認證分開；本政策不改該設定。

Git保存文件／程式修訂；Git無法恢復的唯一資料才需實體備份。分類或過期標記不是刪除授權。結論與淘汰理由留原REPORT；既有 RESEARCH_KNOWLEDGE_REGISTRY 供 002 研究索引與復用；HISTORY只留既有冷封存，不每輪複製報告或另建knowledge registry。整理導航時保留原REPORT／TASK、來源版本及必要入口，不把歷史UNKNOWN改成當時PASS。

## 檢查與敏感資料

一般程式核受影響行為，治理文件做一次權責／連結／範圍一致性檢查；保留合理全測。研究或Champion變更才驗來源／PIT／帳務／KPI。未受影響且適用的PASS證據復用，文件不觸發研究重跑。reviewer可按需要使用，不是固定第二審批，也不設核對者硬上限。

沿既有Actions核成果source精確SHA；paths-ignore、cancel-in-progress、依賴cache與timeout保持。純敘事closure可[skip ci]引用source CI，不冒稱closure自身PASS；混合程式／模型／來源／帳戶證據仍走原CI。

API key只在真正Jev呼叫時按既有loader讀程序環境或gitignored本機設定所指既有.env，值只留Adapter私有記憶體／認證header。不改全域環境、不放程式、TASK、CI secrets或日誌；普通route／guard／狀態不讀憑證。Jev只接任務摘要及允許選項，不外傳raw行情或完整帳戶。不申請／購買新key。

任務生命週期、派工、路由、原生回執及故障接續由[DISPATCH_CONTRACT](DISPATCH_CONTRACT.md)管理；操作清單用[Planner](../SKILLS/execution-planner/SKILL.md)。本文件只管理寫入、Git、資料保存與檢查邊界。

## 研究治理的執行邊界

研究／新模型定版／紙上與 LIVE 的證據強度，以 [資料可信度與三級驗收](../DATA/PROJECT_DATA_TRUST_POLICY.md) 為單一判定入口；本文件不另造第二套 gate。**候選探索的資料缺口、公司行動或 CI 未完成只阻擋受到重大影響的宣稱與驗收**，其他獨立研究沿原合法 task 繼續；同時不准將錯誤／前視資料當合格正式績效。對歷史事件先核實際持股與可能影響額，再決定是否補完整原件，避免逐筆全資料補齊成為全域前置。

002 只處理本專案核准的台股資料與帳務。跨 Repo 可唯讀承接**治理程序**，不得帶入其他專案的策略、資料、任務、驗收與回執。治理修訂只適用新研究判定，不回寫舊 TASK、既有 FREEZE 或正在進行的原生 Executor。

## 002 研究權威

SPEC、ROADMAP、MAINLINE_AUTHORIZATION 及 ACTIVE_JOB_CONTRACT 組成研究授權。GIM、模組定版與來源認證沿 MODEL 和 DATA 權威。跨 Job、Freeze、production、2026 開封和重大研究取捨由使用者決定。舊 READY／ACK 工具、已驗收紀錄及其完整規範以 [歷史 Git 版本](https://github.com/WCDAI-0319/002_TW_Stock/blob/46f81bb6ceacd566afe91df58afd41fbdc1c38f5/CENTRAL/WORKSPACE_POLICY.md) 查閱。

Internal `COMPLETE` and `BLOCKED_PATH` are checkpoints inside the authorized Job envelope. Keep working on independent in-scope units until the Roadmap completion or reserved-decision conditions apply. No daemon, watcher, background service or second controller is required.

## 舊工具的機器相容投影

下方保留既有投影，使 002 Job 權限、驗收與歷史讀取器保持可解析。現行主派工與子任務的權責由 DISPATCH_CONTRACT 管理。

```workflow-routing-projection
{
  "skill_bundles": {
    "governance_audit": [
      "workspace-hygiene",
      "rule_audit"
    ],
    "governance_repair": [
      "workspace-hygiene",
      "rule_audit",
      "rule_audit",
      "workspace-hygiene"
    ],
    "repository_cleanup": [
      "workspace-hygiene",
      "rule_audit",
      "cleanup",
      "workspace-hygiene"
    ],
    "architecture_cleanup": [
      "workspace-hygiene",
      "rule_audit",
      "cleanup",
      "rule_audit",
      "workspace-hygiene"
    ]
  },
  "jev_delegation": [
    "DECIDE",
    "DECIDE_WITH_GUARDS",
    "ADVISE_ONLY"
  ],
  "reserved_gates": [
    "freeze_or_production",
    "job_transition",
    "2026_outcomes",
    "hard_guard_relaxation",
    "new_paid_access_or_credential",
    "unique_evidence_deletion",
    "irreversible_action",
    "unresolved_material_strategy_choice",
    "primary_kpi_change",
    "g_material_defense_tradeoff",
    "job_floor_after_exhaustion",
    "annual_deficit_after_exhaustion",
    "jackpot_material_tradeoff",
    "nonautomatic_runtime_activation"
  ],
  "continuation": {
    "authority": "COMPOSED_CANONICAL",
    "task_complete_is_job_complete": false,
    "next_task_jev_checkpoint": "NEXT_TASK_REVIEW",
    "next_task_jev_required": true,
    "jev_dispositions": [
      "DO_NOW",
      "DEFER",
      "NO_ACTIONABLE_VALUE",
      "CLOSED_BY_EVIDENCE"
    ],
    "supervisor_actions": [
      "START_READY",
      "MONITOR_RUNNING",
      "RESUME_INTERRUPTED",
      "WAIT_EXTERNAL_OR_CI",
      "PUBLISH_NEXT_SAME_JOB_READY",
      "USER_GATE",
      "JOB_COMPLETE",
      "BLOCKED_EXHAUSTED",
      "REJECT_CONFLICT"
    ],
    "superseded_task_ids": [
      "GOV-AUTONOMOUS-JOB-EXECUTION-CONTRACT-20260930"
    ],
    "supervisor_role": "SUPERVISOR",
    "current_actor": "DOT",
    "canonical_executor": "CODEX_SINGLE_WRITER",
    "permission_layer": "VENDOR_INDEPENDENT_DETERMINISTIC",
    "governance_terminal_requires_new_user_command": true,
    "governance_next_ready_auto_publish": false,
    "capability_gap_blocks_research": false
  },
  "manual_authorization_scope": [
    "parent_task_id",
    "work_unit_id",
    "profile",
    "EXPLICIT_USER_COMMAND"
  ],
  "task_levels": {
    "mechanical": "LEVEL_1",
    "fixed_replay": "LEVEL_2",
    "bounded_semantic": "LEVEL_3",
    "ordinary_research": "LEVEL_3",
    "implementation": "LEVEL_3",
    "bug_fix": "LEVEL_3",
    "causal_reconciliation": "LEVEL_3",
    "hard_causal": "LEVEL_4",
    "pit_semantics": "LEVEL_4",
    "cross_module_transfer": "LEVEL_4",
    "governance_repair": "LEVEL_4",
    "architecture": "LEVEL_4",
    "architecture_ceiling": "LEVEL_4",
    "terminal_integration": "LEVEL_4"
  },
  "runtime_mapping_owner": "CENTRAL/AI_RUNTIME_LEVELS.json",
  "automatic_levels": [
    "LEVEL_1",
    "LEVEL_2",
    "LEVEL_3",
    "LEVEL_4",
    "LEVEL_5"
  ],
  "automatic_ceiling_level": "LEVEL_5",
  "escalation_level": "LEVEL_4",
  "retry_accounting": {
    "automatic_retries": 2,
    "identity": [
      "work_unit",
      "normalized_root_cause",
      "retry_path"
    ],
    "owner": "origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md",
    "exhausted_action": "AUTHORIZED_ALTERNATIVE_ELSE_EVIDENCE_BLOCKER"
  },
  "project_primary_skills": {
    "research_data": [
      "SKILLS/research/SKILL.md",
      "SKILLS/data/SKILL.md"
    ],
    "governance_audit": [
      "SKILLS/workspace-hygiene/SKILL.md",
      "SKILLS/rule_audit/SKILL.md"
    ],
    "governance_repair": [
      "SKILLS/workspace-hygiene/SKILL.md",
      "SKILLS/rule_audit/SKILL.md"
    ],
    "repository_cleanup": [
      "SKILLS/workspace-hygiene/SKILL.md",
      "SKILLS/rule_audit/SKILL.md",
      "SKILLS/cleanup/SKILL.md"
    ],
    "architecture_cleanup": [
      "SKILLS/workspace-hygiene/SKILL.md",
      "SKILLS/rule_audit/SKILL.md",
      "SKILLS/cleanup/SKILL.md"
    ],
    "research": [
      "SKILLS/research/SKILL.md"
    ],
    "data": [
      "SKILLS/data/SKILL.md"
    ],
    "validation": [
      "SKILLS/validation/SKILL.md"
    ],
    "freeze_validation": [
      "SKILLS/validation/SKILL.md"
    ],
    "optimize": [
      "SKILLS/research/SKILL.md",
      "SKILLS/optimize/SKILL.md",
      "SKILLS/validation/SKILL.md"
    ],
    "performance": [
      "SKILLS/performance/SKILL.md"
    ],
    "profit_sum": [
      "SKILLS/profit_sum/SKILL.md"
    ],
    "release": [
      "SKILLS/workspace-hygiene/SKILL.md",
      "SKILLS/backup/SKILL.md",
      "SKILLS/data/SKILL.md",
      "SKILLS/validation/SKILL.md",
      "SKILLS/performance/SKILL.md",
      "SKILLS/release/SKILL.md"
    ]
  },
  "task_classes": {
    "bug": [
      "global:diagnosing-bugs",
      "global:tdd",
      "global:implement",
      "global:code-review"
    ],
    "code_workflow": [
      "global:implement",
      "global:tdd",
      "global:code-review"
    ],
    "architecture_decision": [
      "global:improve-codebase-architecture"
    ],
    "large_feature": [
      "global:implement",
      "global:tdd",
      "global:code-review"
    ],
    "research_data": [],
    "documentation": [],
    "architecture_review": [
      "global:improve-codebase-architecture"
    ],
    "governance_audit": [],
    "governance_repair": [],
    "repository_cleanup": [],
    "architecture_cleanup": [],
    "research": [],
    "data": [],
    "validation": [],
    "freeze_validation": [],
    "optimize": [],
    "performance": [],
    "profit_sum": [],
    "release": []
  },
  "major_task_classes": [
    "optimize",
    "governance_repair",
    "architecture_cleanup",
    "repository_cleanup",
    "validation",
    "freeze_validation",
    "release"
  ],
  "path_skill_requirements": [],
  "skill_responsibility": {
    "when_owner": "CENTRAL/WORKSPACE_POLICY.md",
    "how_owner": "selected SKILLS/*/SKILL.md",
    "generic_lifecycle": "identity, lock, scope, status, token, SHA, CI, ACK and selected-skill completion integrity only"
  },
  "universal_ci_tests": [
    "tests.test_gpt_dispatch_write_scope",
    "tests.test_dispatch_payload_limits",
    "tests.test_dispatch_running_lock",
    "tests.test_remote_governance_verification",
    "tests.test_terminal_workflow_reliability"
  ],
  "action_owner_routing": {
    "schema_version": 2,
    "mutation_field": "scope_paths",
    "read_field": "read_paths",
    "action_field": "task_actions",
    "implicit_lifecycle_paths": [
      "CENTRAL/CURRENT_STATUS.md",
      "CENTRAL/ACTIVE_JOB_CONTRACT.json",
      "CENTRAL/MAINLINE_AUTHORIZATION.json",
      "CENTRAL/ARCHITECTURE_REVIEW_STATE.json"
    ],
    "generated_task_suffixes": [
      ".md",
      ".json",
      ".rollback.json",
      ".jev.json"
    ],
    "actions": {
      "MODEL_VALIDATE": [
        "SKILLS/validation/SKILL.md"
      ],
      "MODEL_SEMANTIC_CHANGE": [
        "SKILLS/validation/SKILL.md"
      ],
      "DATA_READINESS": [
        "SKILLS/data/SKILL.md"
      ],
      "DATA_CERTIFY": [
        "SKILLS/data/SKILL.md"
      ],
      "DATA_SEMANTIC_CHANGE": [
        "SKILLS/data/SKILL.md"
      ],
      "GOVERNANCE_SEMANTICS": [
        "SKILLS/workspace-hygiene/SKILL.md",
        "SKILLS/rule_audit/SKILL.md"
      ],
      "HISTORY_REWRITE": [
        "SKILLS/workspace-hygiene/SKILL.md",
        "SKILLS/rule_audit/SKILL.md",
        "SKILLS/backup/SKILL.md"
      ],
      "UNIQUE_LOCAL_MUTATION": [
        "SKILLS/backup/SKILL.md"
      ],
      "EXTERNAL_MUTATION": [
        "SKILLS/backup/SKILL.md"
      ],
      "RAW_REPRESENTATION_MUTATION": [
        "SKILLS/backup/SKILL.md"
      ],
      "UNIQUE_EVIDENCE_DELETE": [
        "SKILLS/workspace-hygiene/SKILL.md",
        "SKILLS/rule_audit/SKILL.md",
        "SKILLS/backup/SKILL.md"
      ],
      "FREEZE": [
        "SKILLS/validation/SKILL.md"
      ],
      "PRODUCTION": [
        "SKILLS/validation/SKILL.md",
        "SKILLS/data/SKILL.md"
      ]
    },
    "owners": [
      {
        "owner": "LIFECYCLE_STATE",
        "patterns": [
          "CENTRAL/CURRENT_STATUS.md",
          "CENTRAL/ACTIVE_JOB_CONTRACT.json",
          "CENTRAL/MAINLINE_AUTHORIZATION.json",
          "CENTRAL/ARCHITECTURE_REVIEW_STATE.json"
        ],
        "skills": []
      },
      {
        "owner": "NAVIGATION",
        "patterns": [
          "README.md",
          "AGENTS.md"
        ],
        "skills": [
          "SKILLS/workspace-hygiene/SKILL.md"
        ]
      },
      {
        "owner": "MODEL_AUTHORITY",
        "patterns": [
          "MODEL/**",
          "CODE/research/**",
          "tools/model_*.py",
          "tools/migrate_model*.py"
        ],
        "skills": [
          "SKILLS/validation/SKILL.md"
        ]
      },
      {
        "owner": "DATA_AUTHORITY",
        "patterns": [
          "DATA/*.md",
          "DATA/*.csv",
          "DATA/*.json",
          "DATA/raw/**",
          "DATA/source/**",
          "DATA/sources/**",
          "tools/data_*.py"
        ],
        "skills": [
          "SKILLS/data/SKILL.md"
        ]
      },
      {
        "owner": "RESEARCH_AUTHORITY",
        "patterns": [
          "CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json"
        ],
        "skills": [
          "SKILLS/research/SKILL.md"
        ]
      },
      {
        "owner": "GOVERNANCE_POLICY_ENFORCEMENT",
        "patterns": [
          "CENTRAL/WORKSPACE_POLICY.md",
          "CENTRAL/DISPATCH_CONTRACT.md",
          "CENTRAL/SKILL_ROUTING_POLICY.json",
          "CENTRAL/AI_RUNTIME_LEVELS.json",
          "SKILLS/**",
          ".github/**",
          "tools/execution_planner.py",
          "tools/skill_router.py",
          "tools/workflow_policy_projection.py",
          "tools/execution_readiness.py",
          "tools/do_job_preflight.ps1",
          "tools/finalize_dispatch.ps1",
          "tools/ack_dispatch.ps1",
          "tools/validate_*",
          "tools/job_controller.py",
          "tools/set_executor_status.ps1",
          "tools/gpt_dispatch*",
          "tools/remote_governance_verification.py",
          "CENTRAL/**"
        ],
        "skills": [
          "SKILLS/workspace-hygiene/SKILL.md",
          "SKILLS/rule_audit/SKILL.md"
        ]
      },
      {
        "owner": "EVIDENCE",
        "patterns": [
          "RESULTS/**",
          "DATA/derived/**"
        ],
        "skills": []
      },
      {
        "owner": "IMPLEMENTATION",
        "patterns": [
          "CODE/**",
          "tools/**",
          "tests/**"
        ],
        "skills": []
      }
    ],
    "reuse": "Exact task/input/base/status, Skill semantics, check/command/source and relevant input fingerprint; unknown inputs require fresh execution."
  },
  "execution_planner": {
    "intent_schema": "EXECUTION_INTENT_V1",
    "orchestration_how_owner": "SKILLS/execution-planner/SKILL.md",
    "compiler": "tools/execution_planner.py",
    "required_scope": "ROADMAP_JOB",
    "activation_task_id": "GOV-CODEX-EXECUTION-PLANNER-20261002",
    "activation_gate": "TERMINAL_PRODUCT_PASS_EXACT_CI_ACK",
    "active_plan": "gpt-dispatch:TEMPORARY/<task_id>/execution-plan.json",
    "legacy_lock": "EXACT_ACQUIRED_BASE_ONLY"
  },
  "sealed_levels": [
    "LEVEL_6"
  ]
}
```
