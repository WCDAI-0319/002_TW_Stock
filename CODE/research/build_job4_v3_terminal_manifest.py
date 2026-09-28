"""Assemble the acyclic Job4 V3 terminal claim index from verified evidence."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from tools.research_conclusion_regression_audit import registry_digest

TASK = "JOB4-BASELINE-V3-STATE-BETA-RESOLVER-20260928"
ROOT = Path("DATA/derived/job4_baseline_v3_state_beta_resolver_20260928")
REPORT = Path("RESULTS/JOB4_BASELINE_V3_STATE_BETA_RESOLVER_20260928.md")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def main() -> None:
    registry = json.loads(Path("CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json").read_text())
    verification = json.loads((ROOT / "research_package_verification.json").read_text())
    review_path = ROOT / "independent_semantic_review.json"
    review = json.loads(review_path.read_text())
    if verification["status"] != "PASS" or review["status"] != "PASS" or review["unresolved_findings"]:
        raise ValueError("TERMINAL_LOCAL_REVIEW_NOT_PASS")
    if review["report_sha256"] != digest(REPORT) or review["registry_sha256"] != registry_digest(registry):
        raise ValueError("TERMINAL_REVIEW_BINDING_DRIFT")
    if review["research_verification_sha256"] != digest(ROOT / "research_package_verification.json"):
        raise ValueError("TERMINAL_VERIFICATION_BINDING_DRIFT")
    applicable = [q for q in registry["questions"] if "JOB4" in q["scope"]]
    manifest = {
        "schema_version": 1,
        "task_id": TASK,
        "mainline_job": "JOB4",
        "status": "COMPLETE",
        "terminal_state": "JOB4_BASELINE_V3_STATE_BETA_RESOLVER_COMPLETE__AWAITING_USER_DECISION_FOR_JOB4_5",
        "research_baseline": "JOB4_RESEARCH_BASELINE_V3",
        "jev_status": "LIVE_TYPED_RESPONSE",
        "jev_integration_complete": True,
        "registry_sha256": registry_digest(registry),
        "inherited_conclusions": [{"question_id": q["question_id"], "status": q["status"],
                                   "canonical_conclusion": q["canonical_conclusion"]} for q in applicable],
        "path_claims": [{"question_id": q["question_id"], "path_id": path,
                         "status": disposition} for q in applicable
                        for path, disposition in q["path_dispositions"].items()],
        "semantic_review": {"report_path": REPORT.as_posix(), "report_sha256": digest(REPORT),
                            "review_record_path": review_path.as_posix(), "review_record_sha256": digest(review_path)},
        "verification": verification,
        "research_verification_path": (ROOT / "research_package_verification.json").as_posix(),
        "research_verification_sha256": digest(ROOT / "research_package_verification.json"),
        "decision_record_path": (ROOT / "baseline_v3_decision.json").as_posix(),
        "decision_record_sha256": digest(ROOT / "baseline_v3_decision.json"),
        "exact_lineage_path": (ROOT / "exact_lineage_source_manifest.csv").as_posix(),
        "exact_lineage_sha256": digest(ROOT / "exact_lineage_source_manifest.csv"),
        "jev_checkpoint_path": (ROOT / "jev_lifecycle_checkpoints.json").as_posix(),
        "jev_checkpoint_sha256": digest(ROOT / "jev_lifecycle_checkpoints.json"),
        "builder_sha256": digest(Path(__file__)),
        "uses_2026_outcomes": False,
        "job4_5_ready_published": False,
        "freeze_authorized": False,
    }
    (ROOT / "terminal_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({"terminal_manifest": "ASSEMBLED", "inherited_questions": len(applicable),
                      "path_claims": len(manifest["path_claims"])}))


if __name__ == "__main__":
    main()
