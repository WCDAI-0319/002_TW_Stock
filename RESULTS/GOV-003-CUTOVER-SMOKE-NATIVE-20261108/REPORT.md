# 002 正式新入口試跑

Task: GOV-003-CUTOVER-SMOKE-NATIVE-20261108

舊流程成果 fd0d0ca790970e19971db59a5d4cb40acc7ba952 經精確治理 CI、匹配 ACK 5e393f519ef4f199d28303d2fca0c609ca5df3bb 和退役 b5f49ce4afbb98ae11fb0164952ae3fe58c77bc9 後，本任務以新主線流程發布及原生受理。正式受理提交 db3f6785a787d2d01c14081ad9f91fb7e4d0c7f6，INPUT 8d07983e6419877968592b4ffec27e5e7f8bdc2b，STATE 6b656442328ab5622496937986d3da3c4a5a537f。

Writer 原生配置 gpt-6.1-sol／xhigh。唯讀子任務觀察配置 gpt-6-luna／medium，實際完成事件 9213d35b0b4b80563115b86ee16f0879050d2ce78587d23400db8776361f127c。同回合保存的精確派工參數、真實宿主回傳與完成事件已綁定。同事件的重複採納已拒絕。正式成果 SHA 的 CI 與 COMPLETE 另由同 TASK 終態提交保存。

第一次唯讀指令將 STATE 當成 Git 路徑，回傳路徑不存在及 state=UNKNOWN。保留該次觀察，由同一原生子任務以 CENTRAL/CODEX_JOB_STATE.md 的實際路徑完成讀回。

```native-smoke
{
  "packet": {
    "task_id": "GOV-003-CUTOVER-SMOKE-NATIVE-20261108",
    "subtask_id": "native_1108_smoke_readback",
    "role": "read_only_reviewer",
    "objective": "In C:/Users/User/Desktop/OPEN_AI/TW_Stock_002_Gov, use a read-only shell command to read only CENTRAL/CODEX_JOB_STATE.md and the local Git HEAD and HEAD:STATE blob metadata. No network or writes. Return exactly one plain line: status=<observed status> task_id=<observed task_id> head=<observed HEAD SHA> state=<observed STATE Git blob>.",
    "read_scopes": [
      "CENTRAL/CODEX_JOB_STATE.md"
    ],
    "write_scopes": [],
    "dependencies": [],
    "completed_dependencies": [],
    "parallel_independent": false,
    "current_main_configuration": {
      "profile": "SOL_XHIGH",
      "model": "gpt-6.1-sol",
      "reasoning": "xhigh"
    },
    "deliverable": "One line with literal state headers and observed Git HEAD/STATE identities.",
    "completion_criteria": [
      "Read the bound exact RUNNING control and return all four observed values."
    ],
    "decomposition_reason": "Exercise the new governance dispatcher with a different required L1 profile on a bounded literal read.",
    "reuse": "Fresh task lineage. No same-task saved L1 agent.",
    "expected_wall_seconds": "UNKNOWN",
    "expected_tokens": "UNKNOWN",
    "admitted_control": {
      "main": "db3f6785a787d2d01c14081ad9f91fb7e4d0c7f6",
      "input_blob": "8d07983e6419877968592b4ffec27e5e7f8bdc2b",
      "state_blob": "6b656442328ab5622496937986d3da3c4a5a537f"
    },
    "route": {
      "kind": "governance",
      "profile": "LUNA_MEDIUM",
      "requested_model": "gpt-6-luna",
      "requested_reasoning": "medium",
      "reason": null,
      "skills": [
        "execution-planner",
        "workspace-hygiene",
        "rule_audit"
      ],
      "automatic": true,
      "work_class": "L1",
      "eligible_profiles": [
        "LUNA_MEDIUM"
      ],
      "recommended_main_work_class": "L4",
      "recommended_main_profile": "SOL_XHIGH",
      "recommended_main_model": "gpt-6.1-sol",
      "recommended_main_effort": "xhigh",
      "main_recommendation_reason": "The original governed Writer keeps its native Sol XHigh configuration.",
      "fix_priority": null,
      "fix_reason": null,
      "governance_impact": null,
      "requires_user_decision": false,
      "execution_allowed": true,
      "authorization_changed": false,
      "task_id": "GOV-003-CUTOVER-SMOKE-NATIVE-20261108",
      "mapping_digest": "73020ed44cbd8bba73edb72e6633d6407bf209cb77cd2eb4742cdf5004e7ef8d",
      "runtime_plan_digest": null,
      "configuration_source": "current_mapping",
      "resolution_reused": false,
      "native_work_started": false,
      "observed_runtime": null,
      "jev": {
        "status": "not_requested"
      },
      "jev_triggers": [],
      "note": "Runtime request only; task scope and actual host admission remain separate."
    },
    "dispatch_required": true,
    "ready_to_dispatch": true,
    "schedule": "sequential",
    "reuse_decision": "new_agent_required",
    "runtime_configuration_certification": "UNKNOWN",
    "delegation_triggers": {
      "parallel_independent": false,
      "different_requested_configuration": true
    },
    "native_work_started": false,
    "observed_model": "UNKNOWN",
    "observed_effort": "UNKNOWN",
    "native_agent_id": null,
    "host_scope_enforcement": "read/write contract; host sandbox not certified",
    "packet_sha256": "bd354380d7eb27a6d2138c11033ce7eb1ff304c879155f9a21fa27b639600bb8"
  },
  "call": {
    "task_id": "GOV-003-CUTOVER-SMOKE-NATIVE-20261108",
    "subtask_id": "native_1108_smoke_readback",
    "packet_sha256": "bd354380d7eb27a6d2138c11033ce7eb1ff304c879155f9a21fa27b639600bb8",
    "native_tool": "collaboration.spawn_agent",
    "arguments": {
      "task_name": "native_1108_smoke_readback",
      "message": "Execute only this existing TASK subtask contract. Do not expand scope. Return findings and native runtime evidence separately; UNKNOWN stays UNKNOWN.\n{\"admitted_control\": {\"input_blob\": \"8d07983e6419877968592b4ffec27e5e7f8bdc2b\", \"main\": \"db3f6785a787d2d01c14081ad9f91fb7e4d0c7f6\", \"state_blob\": \"6b656442328ab5622496937986d3da3c4a5a537f\"}, \"completed_dependencies\": [], \"completion_criteria\": [\"Read the bound exact RUNNING control and return all four observed values.\"], \"current_main_configuration\": {\"model\": \"gpt-6.1-sol\", \"profile\": \"SOL_XHIGH\", \"reasoning\": \"xhigh\"}, \"decomposition_reason\": \"Exercise the new governance dispatcher with a different required L1 profile on a bounded literal read.\", \"delegation_triggers\": {\"different_requested_configuration\": true, \"parallel_independent\": false}, \"deliverable\": \"One line with literal state headers and observed Git HEAD/STATE identities.\", \"dependencies\": [], \"dispatch_required\": true, \"expected_tokens\": \"UNKNOWN\", \"expected_wall_seconds\": \"UNKNOWN\", \"host_scope_enforcement\": \"read/write contract; host sandbox not certified\", \"native_agent_id\": null, \"native_work_started\": false, \"objective\": \"In C:/Users/User/Desktop/OPEN_AI/TW_Stock_002_Gov, use a read-only shell command to read only CENTRAL/CODEX_JOB_STATE.md and the local Git HEAD and HEAD:STATE blob metadata. No network or writes. Return exactly one plain line: status=<observed status> task_id=<observed task_id> head=<observed HEAD SHA> state=<observed STATE Git blob>.\", \"observed_effort\": \"UNKNOWN\", \"observed_model\": \"UNKNOWN\", \"packet_sha256\": \"bd354380d7eb27a6d2138c11033ce7eb1ff304c879155f9a21fa27b639600bb8\", \"parallel_independent\": false, \"read_scopes\": [\"CENTRAL/CODEX_JOB_STATE.md\"], \"ready_to_dispatch\": true, \"reuse\": \"Fresh task lineage. No same-task saved L1 agent.\", \"reuse_decision\": \"new_agent_required\", \"role\": \"read_only_reviewer\", \"route\": {\"authorization_changed\": false, \"automatic\": true, \"configuration_source\": \"current_mapping\", \"eligible_profiles\": [\"LUNA_MEDIUM\"], \"execution_allowed\": true, \"fix_priority\": null, \"fix_reason\": null, \"governance_impact\": null, \"jev\": {\"status\": \"not_requested\"}, \"jev_triggers\": [], \"kind\": \"governance\", \"main_recommendation_reason\": \"The original governed Writer keeps its native Sol XHigh configuration.\", \"mapping_digest\": \"73020ed44cbd8bba73edb72e6633d6407bf209cb77cd2eb4742cdf5004e7ef8d\", \"native_work_started\": false, \"note\": \"Runtime request only; task scope and actual host admission remain separate.\", \"observed_runtime\": null, \"profile\": \"LUNA_MEDIUM\", \"reason\": null, \"recommended_main_effort\": \"xhigh\", \"recommended_main_model\": \"gpt-6.1-sol\", \"recommended_main_profile\": \"SOL_XHIGH\", \"recommended_main_work_class\": \"L4\", \"requested_model\": \"gpt-6-luna\", \"requested_reasoning\": \"medium\", \"requires_user_decision\": false, \"resolution_reused\": false, \"runtime_plan_digest\": null, \"skills\": [\"execution-planner\", \"workspace-hygiene\", \"rule_audit\"], \"task_id\": \"GOV-003-CUTOVER-SMOKE-NATIVE-20261108\", \"work_class\": \"L1\"}, \"runtime_configuration_certification\": \"UNKNOWN\", \"schedule\": \"sequential\", \"subtask_id\": \"native_1108_smoke_readback\", \"task_id\": \"GOV-003-CUTOVER-SMOKE-NATIVE-20261108\", \"write_scopes\": []}",
      "fork_turns": "none",
      "model": "gpt-6-luna",
      "reasoning_effort": "medium"
    },
    "requested_configuration": {
      "profile": "LUNA_MEDIUM",
      "model": "gpt-6-luna",
      "reasoning": "medium"
    },
    "host_schema_digest": "874c00910215dae35c0c0712012b9923c7ce1867cfb7fd283f86c3307c53daa1",
    "host_schema_evidence_ref": "Actual current native harness tool declaration collaboration.spawn_agent",
    "native_work_started": false,
    "observed_model": "UNKNOWN",
    "observed_effort": "UNKNOWN",
    "native_call_sha256": "cc926e0f702adfbe0fd048d6c7dc8073c7f396b98afa1a167a6b3148717395e7"
  },
  "host_schema": {
    "native_tool": "collaboration.spawn_agent",
    "evidence_ref": "Actual current native harness tool declaration collaboration.spawn_agent",
    "parameters": {
      "type": "object",
      "required": [
        "task_name",
        "message"
      ],
      "properties": {
        "task_name": {
          "type": "string",
          "pattern": "^[a-z0-9_]+$"
        },
        "message": {
          "type": "string"
        },
        "fork_turns": {
          "type": "string",
          "enum": [
            "none",
            "all"
          ]
        },
        "model": {
          "type": "string"
        },
        "reasoning_effort": {
          "type": "string",
          "enum": [
            "low",
            "medium",
            "high",
            "xhigh",
            "max",
            "ultra"
          ]
        }
      }
    }
  },
  "receipt": {
    "task_id": "GOV-003-CUTOVER-SMOKE-NATIVE-20261108",
    "subtask_id": "native_1108_smoke_readback",
    "packet_sha256": "bd354380d7eb27a6d2138c11033ce7eb1ff304c879155f9a21fa27b639600bb8",
    "native_tool": "collaboration.spawn_agent",
    "native_call_sha256": "cc926e0f702adfbe0fd048d6c7dc8073c7f396b98afa1a167a6b3148717395e7",
    "agent_id": "/root/native_1108_smoke_readback",
    "native_response": {
      "task_name": "/root/native_1108_smoke_readback"
    },
    "status": "completed",
    "native_work_started": true,
    "completion_event": {
      "type": "FINAL_ANSWER",
      "sender": "/root/native_1108_smoke_readback",
      "payload": "status=RUNNING task_id=GOV-003-CUTOVER-SMOKE-NATIVE-20261108 head=db3f6785a787d2d01c14081ad9f91fb7e4d0c7f6 state=6b656442328ab5622496937986d3da3c4a5a537f",
      "turn_id": "01a1b8b0-3f90-78f3-a30b-656ba89f2287"
    },
    "completion_evidence_ref": "native-turn/01a1b8af-bea6-7eb0-a5ee-f294a4d3c398/01a1b8b0-3f90-78f3-a30b-656ba89f2287/task_complete",
    "report": "status=RUNNING task_id=GOV-003-CUTOVER-SMOKE-NATIVE-20261108 head=db3f6785a787d2d01c14081ad9f91fb7e4d0c7f6 state=6b656442328ab5622496937986d3da3c4a5a537f",
    "runtime_observation": {
      "source": "host_tool_result",
      "model": "gpt-6-luna",
      "effort": "medium",
      "evidence_ref": "native-turn/01a1b8af-bea6-7eb0-a5ee-f294a4d3c398/01a1b8b0-3f90-78f3-a30b-656ba89f2287"
    }
  },
  "child_thread_id": "01a1b8af-bea6-7eb0-a5ee-f294a4d3c398",
  "child_turn_id": "01a1b8b0-3f90-78f3-a30b-656ba89f2287",
  "host_call_id": "call_3680e77fdb784e5fb7ebce444ba5898b",
  "preparation_call_id": "call_e20b361c9b47416c90fb1a25666cc197",
  "initial_child_read": {
    "turn": "01a1b8af-bf98-73b3-aaba-26d5a5043e9c",
    "call_id": "call_819b842d3a5c46959e4d9bd023acfa43",
    "state": "UNKNOWN",
    "reason": "fatal: path 'STATE' does not exist in 'HEAD'",
    "resolution": "same child read the exact physical STATE path"
  },
  "completion_event_sha256": "9213d35b0b4b80563115b86ee16f0879050d2ce78587d23400db8776361f127c",
  "duplicate_rejection": "NATIVE_COMPLETION_DUPLICATE"
}
```
