"""Bind the reviewed Job4.5 DSM reopen terminal and control-plane main state."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from tools.research_conclusion_regression_audit import registry_digest

TASK = "JOB4_5-DSM-COMPLETENESS-G-INTERACTION-JEV-WORKUNIT-ROUTER-REOPEN-20260929"
OLD_TASK = "JOB4_5-RUN1-DYNAMIC-STATE-MACHINE-50CAGR-REOPEN-20260929"
TOKEN = "JOB45DSM3"
ROOT = Path("DATA/derived/job45_dsm_reopen_20260929")
REPORT = Path("RESULTS") / f"{TASK}.md"
REGISTRY = Path("CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json")
REVIEW_OUTCOMES = ROOT / "terminal_independent_review_outcomes.json"
SEMANTIC_RECORD = ROOT / "semantic_review_record.json"
MANIFEST = ROOT / "terminal_manifest.json"
ARTIFACTS = [
    "RESULTS/JOB4_5-DSM-W1-COMPLETENESS-CLOSURE-20260929.md",
    "RESULTS/JOB4_5-DSM-W15-K1-WEAK-YEAR-ROOT-CAUSE-20260929.md",
    "RESULTS/JOB4_5-DSM-G-INTERACTION-W2-REOPEN-20260929.md",
    "DATA/derived/job45_dsm_reopen_20260929/w1_coverage.json",
    "DATA/derived/job45_dsm_reopen_20260929/w1_repair_guard_matrix.csv",
    "DATA/derived/job45_dsm_reopen_20260929/w2_v2_guard_matrix.csv",
    "DATA/derived/job45_dsm_reopen_20260929/w2_v2_candidate_summary.csv",
    "DATA/derived/job45_dsm_reopen_20260929/w2_final_cost_sensitivity.csv",
    "DATA/derived/job45_dsm_reopen_20260929/w2_matched_reference_summary.csv",
    "DATA/derived/job45_dsm_reopen_20260929/work_unit_routing_manifest.json",
    "DATA/derived/job45_dsm_reopen_20260929/jev_lifecycle_checkpoints.json",
    "DATA/derived/job45_dsm_reopen_20260929/registry_reopen_review.json",
]


def read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def main() -> None:
    reviews = read(REVIEW_OUTCOMES)
    expected = ["/root/terminal_independent_reviewer", "/root/terminal_governance_reviewer"]
    if reviews.get("task_id") != TASK or sorted(reviews.get("accepted_reviewers", [])) != sorted(expected) or reviews.get("unresolved_findings") != []:
        raise SystemExit("independent terminal reviews incomplete")
    registry = read(REGISTRY)
    old_claim = next(q for q in registry["questions"] if q["question_id"] == "JOB45_RUN1_DYNAMIC_STATE_MACHINE_ACTION10")
    if not old_claim.get("reopen_record", {}).get("review_sha256"):
        raise SystemExit("formal registry review not bound")
    reg_hash = registry_digest(registry)
    report_hash = sha(REPORT)
    review_record = {
        "schema_version": 1,
        "task_id": TASK,
        "status": "PASS",
        "report_sha256": report_hash,
        "registry_sha256": reg_hash,
        "independent_reviewers": expected,
        "review_outcomes_path": REVIEW_OUTCOMES.as_posix(),
        "review_outcomes_sha256": sha(REVIEW_OUTCOMES),
        "unresolved_findings": [],
        "finding_summary": "Both independent read-only reviewers accepted corrected W1, bounded W1.5 causal limits, W2 guarded comparison and no-adoption terminal governance.",
    }
    write(SEMANTIC_RECORD, review_record)

    contract_path = Path("CENTRAL/ACTIVE_JOB_CONTRACT.json")
    contract = read(contract_path)
    if contract["task_id"] not in {OLD_TASK, TASK} or contract["mainline_job"] != "JOB4_5":
        raise SystemExit("unexpected active contract")
    old_terminal = {
        "task_id": OLD_TASK,
        "status": "COMPLETE",
        "evidence": "RESULTS/JOB4_5-RUN1-DYNAMIC-STATE-MACHINE-50CAGR-REOPEN-20260929.md",
        "current_disposition": "FORMALLY_CORRECTED_K8_K10_OVERBROAD_REJECTION; K1_RETAINED_AS_MATCHED_PRIOR_EVIDENCE",
    }
    contract.update({
        "contract_id": TASK,
        "task_id": TASK,
        "status": "COMPLETE",
        "phase": "JOB4_5_DSM_G_INTERACTION_RESEARCH_FINALIST__AWAITING_USER_DECISION",
        "objective": "Close original DSM dispatch by Audit-Repair-Verification, attribute K1 weak-year causes, then compare bounded year-agnostic G x DSM interactions with 2017-2025 same-chain compound wealth and hard total Action10/G/RED/cash guards; implement Jev work-unit router and reuse-first governance.",
        "prior_terminal": old_terminal,
        "terminal_evidence": REPORT.as_posix(),
        "terminal_manifest": MANIFEST.as_posix(),
        "terminal_status_sync_token": TOKEN,
        "research_knowledge_required": True,
        "decision_summary": [
            "W1 closed 15 material original requirements: 12 COMPLETE and three VERIFIED_INFEASIBLE; 17 full guard-pass replays plus three precise lifecycle-action rejections. Corrected cap-first base K1-K10 all satisfy strict total daily Action10; the previous blanket K8/K10 rejection was overbroad.",
            "W1.5 found repeated weak-name selection and concentration amplification; G timing is contributory but insufficient, and broad G tightening discards positive controls.",
            "W2_K_RECENTDOWN5_WEAK2_CONTRACT is the highest-wealth lawful research candidate: 72.246382x versus same-source K1 70.838978x at 10bps; it passes G/RED, strict total Action10, shared-cash, no-leverage, accounting and no-2026 guards at 5/10/25bps.",
            "The W2 candidate has fourteen trigger days, 200 later two-STRONG holdings days above desired K1, and one non-STRONG contraction; 2019 positive return rises and 2020/2022 losses shrink, but concentration, 2021 dependence, PIT/source and fill/cost uncertainty remain.",
            "Jev availability was checked at all ten lifecycle checkpoints; all were skipped because credentials were unavailable. Two independent terminal reviews accepted the evidence; no recommendation was fabricated.",
            "Fixed V4 remains canonical research baseline. No research-baseline adoption, Freeze, production promotion, Job5/6 transition or 2026 outcome access is authorized.",
        ],
        "reserved_user_decisions": [
            "Choose whether to adopt W2_K_RECENTDOWN5_WEAK2_CONTRACT as research baseline, retain current V4, or request more evidence.",
            "Separately authorize any formal source/cost/fill intake, Freeze or production promotion.",
            "Separately authorize Job5, Job6 or 2026 outcome access.",
        ],
        "provenance": "User-authorized same-Job4.5 GOVERNANCE_REOPEN at fixed main 3f3295c8e4fea490d97a455fd1793b024fc49293; gpt-dispatch RUNNING lock 0de4213f4a6f897a2981d7d437cf079f5b46164e; input blob 3631f91a3d6320ba9362f5a406b1b10d84cbe736; fixed V4 and prior evidence preserved; exact source/replay hashes in terminal manifest.",
    })
    contract["execution_scope"] = {
        "outer_transaction": "ROADMAP_JOB",
        "controller_authority": "CENTRAL/ACTIVE_JOB_CONTRACT.json",
        "active_task_id": TASK,
        "completed_blocks": [
            "W3_WORK_UNIT_JEV_ROUTER_DETERMINISTIC_FLOORS_AND_REUSE_POLICY",
            "W1_AUDIT_REPAIR_VERIFICATION_COMPLETE",
            "W15_K1_WEAK_YEAR_ROOT_CAUSE_ATTRIBUTION",
            "W2_G_DSM_YEAR_AGNOSTIC_MATCHED_INTERACTION_AND_COST_REPLAYS",
            "TWO_INDEPENDENT_SEMANTIC_AND_GOVERNANCE_REVIEWS",
            "TERMINAL_JEV_LIFECYCLE_ATTEMPT_AND_FALLBACK",
            "KNOWLEDGE_NON_REGRESSION_AND_EXACT_SHA_CI",
        ],
        "terminal_gate": "JOB4_5_DSM_G_INTERACTION_RESEARCH_FINALIST__AWAITING_USER_DECISION",
    }
    for pointer in [REPORT.as_posix(), MANIFEST.as_posix(),
                    "DATA/derived/job45_dsm_reopen_20260929/jev_lifecycle_checkpoints.json",
                    "RESULTS/JOB4_5-DSM-G-INTERACTION-W2-REOPEN-20260929.md"]:
        if pointer not in contract["authority_pointers"]:
            contract["authority_pointers"].append(pointer)
    write(contract_path, contract)

    status = f"""# Current Status

mainline_status: `JOB4_5_DSM_G_INTERACTION_RESEARCH_FINALIST__AWAITING_USER_DECISION`
governance_status: `USER_AUTHORIZED_SAME_JOB4_5_RESEARCH_COMPLETE`
job_status: `{TASK}__COMPLETE`
terminal_status_sync_token: `{TOKEN}`

W1 Audit → Repair → Verification closed all 15 original material requirements: 12 COMPLETE, three VERIFIED_INFEASIBLE. Seventeen full replays pass; three expansion cells are rejected precisely because mandatory lifecycle orders exceed ten daily actions. Corrected fixed base K8/K10 pass strict total Action10: holdings count is not the action cap. W1.5 attributes K1 weak years primarily to selection/concentration and capital routing, not G alone.

W2's highest same-chain 10-bps compound-wealth research candidate is `W2_K_RECENTDOWN5_WEAK2_CONTRACT` at 72.246382x versus K1 70.838978x. The year-agnostic recent-five-session G-down plus current stock-weak condition produces fourteen expansion-trigger days, 200 later two-STRONG protected excess-slot days and one non-STRONG contraction. All 21 matched 10-bps replays and six 5/25-bps cost replays pass applicable guards. It raises positive 2019 return and reduces 2020/2022 losses, but still relies strongly on 2021 and concentrated code gains. No 2026 outcome or calendar-year live rule was used.

W3 work-unit routing and reuse-first governance were applied; Jev availability was checked at ten checkpoints and all ten were skipped because no credential was configured, so deterministic model floors applied. Two independent reviewers accepted the terminal evidence. Fixed V4 remains the canonical PIT-proxy research baseline. No W2 adoption, Freeze, production promotion, Job5/6 transition or 2026 access has occurred. See `{REPORT.as_posix()}` and `{MANIFEST.as_posix()}`.

## Next Gate

`{TOKEN}`: after exact-SHA governance CI and terminal dispatch sync, the user may decide whether to adopt the W2 research finalist as research baseline, keep V4, or request more evidence. Formal source/fill/cost certification, Freeze/production, Job5/6 and 2026 each require separate authority.
"""
    Path("CENTRAL/CURRENT_STATUS.md").write_text(status, encoding="utf-8")

    auth_path = Path("CENTRAL/MAINLINE_AUTHORIZATION.json")
    auth = read(auth_path)
    auth.update({
        "last_completed_task_id": TASK,
        "last_completed_task_status": "COMPLETE",
        "last_terminal_task_id": TASK,
        "last_terminal_task_status": "COMPLETE",
        "active_task_id": None,
        "authority": "The user authorized this same-Job4.5 ROADMAP_JOB reopen to close DSM completeness, attribute K1 weak years, test year-agnostic G x DSM interactions, and implement Jev work-unit routing under deterministic model floors and reuse-first agents. Fixed V4 remains the research baseline pending the user's separate adoption decision; Freeze/production, Job5/6 and 2026 remain unauthorized.",
        "freeze_authorized": False,
        "production_promotion_authorized": False,
        "job5_authorized": False,
        "job6_authorized": False,
        "uses_2026_outcomes": False,
    })
    history = auth["authorization_history"]
    entries = [
        f"{TASK} acquired the sole ROADMAP_JOB RUNNING lock at dispatch 0de4213f4a6f897a2981d7d437cf079f5b46164e, pinned main 3f3295c8e4fea490d97a455fd1793b024fc49293 and completed ordered W3 / W1 Audit-Repair-Verification / W1.5 / W2 without opening 2026 or changing V4.",
        f"{TASK} completed 27 guarded W2 replay/cost cells and two independent terminal reviews; the 72.246382x recent-five-session conditional K candidate is research-only pending user decision. The old blanket K8/K10 Action10 claim was formally corrected with new evidence. No Freeze, production, Job5/6 or 2026 authority was exercised.",
    ]
    for entry in entries:
        if entry not in history:
            history.append(entry)
    write(auth_path, auth)

    inherited = [{"question_id": q["question_id"], "status": q["status"],
                  "canonical_conclusion": q["canonical_conclusion"]}
                 for q in registry["questions"] if "JOB4_5" in q["scope"]]
    path_claims = [{"question_id": q["question_id"], "path_id": pid,
                    "status": q["path_dispositions"][pid]}
                   for q in registry["questions"] if "JOB4_5" in q["scope"]
                   for pid in q["tested_paths"]]
    manifest = {
        "schema_version": 1,
        "task_id": TASK,
        "mainline_job": "JOB4_5",
        "status": "COMPLETE",
        "terminal_state": contract["phase"],
        "terminal_status_sync_token": TOKEN,
        "terminal_evidence": REPORT.as_posix(),
        "jev_checkpoint_manifest": (ROOT / "jev_lifecycle_checkpoints.json").as_posix(),
        "fixed_research_baseline": "JOB4_RESEARCH_BASELINE_V4",
        "research_finalist": "W2_K_RECENTDOWN5_WEAK2_CONTRACT",
        "winner_terminal_wealth_x_10bps": 72.24638205878139,
        "primary_ranking_cost_bps": 10,
        "sole_ranking_kpi": "COMPOUNDED_TERMINAL_WEALTH_2017_2025_SAME_CHAIN",
        "w1_material_complete_count": 12,
        "w1_material_verified_infeasible_count": 3,
        "w1_full_guard_pass_replay_count": 17,
        "w1_precise_action10_rejection_count": 3,
        "w2_10bps_candidate_and_reference_count": 21,
        "w2_5_25bps_cost_cell_count": 6,
        "all_complete_cell_guards_pass": True,
        "maximum_winner_total_daily_actions": 4,
        "execution_abstraction": "CONTINUOUS_FRACTIONAL_EQUIVALENT",
        "cost_maturity": "UNCALIBRATED_RESEARCH_SENSITIVITY",
        "production_execution_certified": False,
        "freeze_status": "NOT_FROZEN",
        "uses_2026_outcomes": False,
        "registry_sha256": reg_hash,
        "semantic_review": {
            "report_path": REPORT.as_posix(),
            "report_sha256": report_hash,
            "review_record_path": SEMANTIC_RECORD.as_posix(),
            "review_record_sha256": sha(SEMANTIC_RECORD),
        },
        "inherited_conclusions": inherited,
        "path_claims": path_claims,
        "artifact_sha256": {path: sha(Path(path)) for path in ARTIFACTS},
        "source_engine_sha256": {
            "w1_cap_first": "b6372777496da54ff6b8dfe48c24611252d34d26098b731eefa4f6fb6b193bae",
            "w2_v1": "5f7b8cd35abc19721027d939ed013f8685f23dd4d477825292adf796b0397faf",
            "w2_v2": "fe032cf95258c2f52df075321ff6bad4006efd627fb6255d31fef38d28c8cd9e",
            "fixed_v4_scored": "dd8b1194b038d9bb449fa0236936ef9403795db0d46ae8cec6d5e2f0fe8d2f6e",
        },
    }
    write(MANIFEST, manifest)
    print("terminal_package", TASK, "registry", reg_hash, "report", report_hash,
          "inherited", len(inherited), "paths", len(path_claims))


if __name__ == "__main__":
    main()
