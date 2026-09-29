"""Prepare the formal W1 contradiction and W2 durable research claim.

The old claim is loaded from the immutable task-base Git commit; the review
artifact is supplied by an independent reviewer after inspecting the draft.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path


REGISTRY = Path("CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json")
ROOT = Path("DATA/derived/job45_dsm_reopen_20260929")
TASK = "JOB4_5-DSM-COMPLETENESS-G-INTERACTION-JEV-WORKUNIT-ROUTER-REOPEN-20260929"
OLD_ID = "JOB45_RUN1_DYNAMIC_STATE_MACHINE_ACTION10"
NEW_ID = "JOB45_G_DSM_RECENT5_INTERACTION_ACTION10"
REVIEW = ROOT / "registry_reopen_review.json"
BASE_MAIN_SHA = "3f3295c8e4fea490d97a455fd1793b024fc49293"
PROTECTED = (
    "status", "canonical_conclusion", "rejected_repairs", "scope",
    "allowed_reopen_conditions", "tested_paths", "path_dispositions",
    "evidence_pointers", "evidence_hashes", "established_by_tasks",
)


def digest(value: object) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False).encode()).hexdigest()


def claim_digest(question: dict) -> str:
    return digest({field: question.get(field) for field in PROTECTED})


def evidence_hash(path: str) -> str:
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def bind_evidence(question: dict, pointers: list[str]) -> None:
    question["evidence_pointers"] = pointers
    question["evidence_hashes"] = {path: evidence_hash(path) for path in pointers}
    question["hash_mode"] = "UTF8_LF"


def main() -> None:
    old_registry = json.loads(subprocess.check_output([
        "git", "show", f"{BASE_MAIN_SHA}:{REGISTRY.as_posix()}"
    ]).decode("utf-8-sig"))
    old = next(q for q in old_registry["questions"] if q["question_id"] == OLD_ID)
    registry = json.loads(REGISTRY.read_text(encoding="utf-8-sig"))
    if any(q["question_id"] == NEW_ID for q in registry["questions"]):
        registry["questions"] = [q for q in registry["questions"] if q["question_id"] != NEW_ID]
    current = next(q for q in registry["questions"] if q["question_id"] == OLD_ID)
    if claim_digest(current) != claim_digest(old) and not current.get("reopen_record"):
        raise SystemExit("old claim changed without formal reopen")

    current["canonical_conclusion"] = (
        "On the fixed-V4 2017-2025 yearly-reset research carrier at 10 bps, "
        "the corrected cap-first strict-total-Action10 replay verifies fixed base K1 through K10, "
        "rather than rejecting K8/K10 as a holdings-count violation. K1 remains the highest-wealth "
        "fixed-base DSM cell at 70.838978x (60.5409% nine-year geometric annual equivalent). "
        "Only the three tested K5/K8/K10 breadth-expansion cells are invalid because inherited "
        "mandatory lifecycle reductions require more than ten total daily actions. The prior "
        "blanket K8/K10 rejection and 2022-only activation statement were overbroad. "
        "Run1 exact D72 D5/tightened-D3, BALANCED_ADDON and identity-lot exits remain unavailable; "
        "K1 has no funded WEAK exit and remains concentrated in 2021/2024/2025. All findings are "
        "PIT-proxy research only, with no baseline replacement, Freeze or production authority."
    )
    w1_new = [
        "RESULTS/JOB4_5-DSM-W1-COMPLETENESS-CLOSURE-20260929.md",
        "DATA/derived/job45_dsm_reopen_20260929/w1_coverage.json",
        "DATA/derived/job45_dsm_reopen_20260929/w1_repair_guard_matrix.csv",
        "DATA/derived/job45_dsm_reopen_20260929/activation_prior.csv",
    ]
    bind_evidence(current, list(dict.fromkeys([*old["evidence_pointers"], *w1_new])))
    added_paths = [
        "DSM_K8_CAPFIRST_V2", "DSM_K10_CAPFIRST_V2",
        "DSM_K5_EXP12_CAPFIRST_V2", "DSM_K8_EXP15_CAPFIRST_V2",
        "DSM_K10_EXP15_CAPFIRST_V2",
    ]
    current["tested_paths"] = list(dict.fromkeys([*old["tested_paths"], *added_paths]))
    current["path_dispositions"] = {**old["path_dispositions"],
        "DSM_K8_CAPFIRST_V2": "TESTED_SUPPORTED",
        "DSM_K10_CAPFIRST_V2": "TESTED_SUPPORTED",
        "DSM_K5_EXP12_CAPFIRST_V2": "REJECTED",
        "DSM_K8_EXP15_CAPFIRST_V2": "REJECTED",
        "DSM_K10_EXP15_CAPFIRST_V2": "REJECTED",
    }
    rejected = added_paths[2:]
    current["rejected_repairs"] = list(dict.fromkeys([*old["rejected_repairs"], *rejected]))
    current["rejection_taxonomy"] = {**old.get("rejection_taxonomy", {}),
                                     **{name: "REJECTED_INVALID" for name in rejected}}
    current["established_by_tasks"] = list(dict.fromkeys([*old["established_by_tasks"], TASK]))
    current["still_unknown"] = list(dict.fromkeys([*old["still_unknown"],
        "Exact D72 timing, BALANCED_ADDON mapping and identity-lot execution require a separate source/architecture scope."]))
    current["last_verified_main_sha"] = BASE_MAIN_SHA
    old_hash = claim_digest(old)
    new_hash = claim_digest(current)
    new_evidence_hashes = {path: current["evidence_hashes"][path] for path in w1_new}
    current["reopen_record"] = {
        "condition": "NEW_CONTRARY_EVIDENCE",
        "previous_claim_sha256": old_hash,
        "replacement_claim_sha256": new_hash,
        "contrary_observation": "Cap-first fixed K8 and K10 each pass strict total Action10, inherited G/RED and accounting over all 2017-2025 years; only three expansion cells fail mandatory lifecycle action capacity.",
        "reason": "The previous conclusion conflated desired holdings K with daily human order actions and generalized rejected expansion cells to all K8/K10 base cells. W1 repaired the engine order selector and reran the complete corrected envelope.",
        "evidence_pointers": w1_new,
        "evidence_hashes": new_evidence_hashes,
        "hash_mode": "UTF8_LF",
        "review_artifact": REVIEW.as_posix(),
    }
    if REVIEW.exists():
        current["reopen_record"]["review_sha256"] = evidence_hash(REVIEW.as_posix())

    new_question = {
        "question_id": NEW_ID,
        "scope": ["JOB4_5"],
        "status": "SUPPORTED",
        "canonical_conclusion": (
            "Among the bounded year-agnostic G x DSM interactions on corrected fixed-V4 strict-total-Action10 "
            "research replays, the preregistered recent-five-trading-session G-downgrade plus current "
            "stock-specific loss-and-score-deterioration conditional K2 rule with non-STRONG excess-slot "
            "contraction has the highest 2017-2025 same-chain 10-bps wealth, 72.246382x "
            "(60.8922% nine-year geometric annual equivalent), versus K1 70.838978x. "
            "It passes G/RED, total Action10, shared-cash and accounting guards at 5/10/25 bps, "
            "improves 2019 positive return, reduces 2020/2022 losses, and improves worst annual MDD. Its fourteen expansion-trigger "
            "days create 200 later days with two PIT-STRONG protected holdings above desired K1; "
            "there is one non-STRONG excess-slot contraction. It still loses in 2020/2022 and depends heavily "
            "on 2021 plus concentrated 2024/2025 names. The integrated tighter-hold rule is lower-wealth. "
            "This is a PIT-proxy research finalist, not a replacement of canonical V4, Freeze, or production validation."
        ),
        "established_by_tasks": [TASK],
        "supersedes": [],
        "still_unknown": [
            "Independent forward durability without accessing sealed 2026 outcomes.",
            "Formal PIT/source certification, calibrated costs, exchange-valid lots, broker fills and capacity.",
            "Whether the user authorizes a research-baseline adoption or further evidence; no Freeze or production authority exists."
        ],
        "tested_paths": [
            "W2_K1_CONTROL", "W2_EXPOSURE_DOWN_WEAK90", "W2_K_ORANGE2",
            "W2_K_DOWN_WEAK2", "W2_K_ORANGE2_CONTRACT", "W2_K_DOWN_WEAK2_CONTRACT",
            "W2_K_RECENTDOWN5_WEAK2_CONTRACT", "W2_HOLD_RECENTDOWN5_05",
            "W2_INTEGRATED_RECENTDOWN5",
        ],
        "path_dispositions": {
            "W2_K1_CONTROL": "TESTED_SUPPORTED",
            "W2_EXPOSURE_DOWN_WEAK90": "TESTED_MIXED",
            "W2_K_ORANGE2": "TESTED_MIXED",
            "W2_K_DOWN_WEAK2": "TESTED_MIXED",
            "W2_K_ORANGE2_CONTRACT": "TESTED_MIXED",
            "W2_K_DOWN_WEAK2_CONTRACT": "TESTED_MIXED",
            "W2_K_RECENTDOWN5_WEAK2_CONTRACT": "TESTED_SUPPORTED",
            "W2_HOLD_RECENTDOWN5_05": "TESTED_MIXED",
            "W2_INTEGRATED_RECENTDOWN5": "TESTED_MIXED",
        },
        "rejected_repairs": [],
        "rejection_taxonomy": {},
        "allowed_reopen_conditions": ["NEW_CONTRARY_EVIDENCE", "ENGINE_CARRIER_STATE_OR_SOURCE_CHANGE_WITH_RECONCILIATION"],
        "last_verified_main_sha": BASE_MAIN_SHA,
    }
    bind_evidence(new_question, [
        "RESULTS/JOB4_5-DSM-G-INTERACTION-W2-REOPEN-20260929.md",
        "RESULTS/JOB4_5-DSM-W15-K1-WEAK-YEAR-ROOT-CAUSE-20260929.md",
        "DATA/derived/job45_dsm_reopen_20260929/w2_v2_preregistered_repair.json",
        "DATA/derived/job45_dsm_reopen_20260929/w2_research_guard_matrix.csv",
        "DATA/derived/job45_dsm_reopen_20260929/w2_v2_guard_matrix.csv",
        "DATA/derived/job45_dsm_reopen_20260929/w2_v2_candidate_summary.csv",
        "DATA/derived/job45_dsm_reopen_20260929/w2_final_cost_sensitivity.csv",
        "DATA/derived/job45_dsm_reopen_20260929/w2_matched_reference_summary.csv",
        "CODE/research/job45_g_dsm_interaction.py",
        "CODE/research/run_job4_target_weight_portfolio.py",
    ])
    registry["questions"].append(new_question)
    REGISTRY.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    ROOT.mkdir(parents=True, exist_ok=True)
    (ROOT / "registry_reopen_review_request.json").write_text(json.dumps({
        "schema_version": 1,
        "task_id": TASK,
        "old_question_id": OLD_ID,
        "new_question_id": NEW_ID,
        "previous_claim_sha256": old_hash,
        "replacement_claim_sha256": new_hash,
        "evidence_hashes": new_evidence_hashes,
        "review_artifact": REVIEW.as_posix(),
        "reviewer_task": "Independently verify the contradiction, corrected W1 closure, W1.5 causal limits, W2 guarded ranking and prose/evidence alignment. Return ACCEPTED or REJECTED with findings; do not edit repository files."
    }, indent=2) + "\n", encoding="utf-8")
    print("old", old_hash, "replacement", new_hash, "review_present", REVIEW.exists())


if __name__ == "__main__":
    main()
