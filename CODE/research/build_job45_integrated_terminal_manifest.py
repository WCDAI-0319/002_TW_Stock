"""Bind the integrated Job4.5 terminal to registry, reviews, and exact evidence bytes."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd
import numpy as np

from tools.research_conclusion_regression_audit import registry_digest


TASK = "JOB4_5-INTEGRATED-RUN1-IM-DUALPOOL-DYNAMICK-ADDON-REOPEN-20260930"
ROOT = Path("DATA/derived/job45_integrated_reopen_20260930")
REPORT = Path("RESULTS/JOB4_5-INTEGRATED-RUN1-IM-DUALPOOL-DYNAMICK-ADDON-REOPEN-20260930.md")
REVIEW = ROOT / "terminal_semantic_review_record.json"
FIXED_V4_PIN = Path(
    "DATA/derived/job4_v3_capital_priority_coverage_20260928/replays/"
    "TIER_I_X_TIER__REPEAT_DIMINISHING_050_025_SIGNAL_PIT/candidate_input_fingerprint.json"
)
SOURCE_INDEX = Path("DATA/SOURCE_MANIFEST.md")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def raw_digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_source_lineage(source_pin: Path, replay_root: Path, source_index: Path) -> dict:
    """Fail closed on the fixed carrier's raw-source and every replay-cell pin."""
    pin = json.loads(source_pin.read_text(encoding="utf-8"))
    expected = pin.get("source_hashes")
    if not isinstance(expected, dict) or not expected:
        raise ValueError("SOURCE_HASHES_MISSING")
    verified = {}
    for name, sha in expected.items():
        path = Path(name)
        if not path.is_file() or raw_digest(path).lower() != str(sha).lower():
            raise ValueError("SOURCE_HASH_MISMATCH:" + name)
        verified[name] = raw_digest(path)
    pin_sha = raw_digest(source_pin)
    cells = {}
    for path in sorted(replay_root.rglob("candidate_input_fingerprint.json")):
        cell = json.loads(path.read_text(encoding="utf-8"))
        if cell.get("fixed_v4_source_fingerprint_sha256") != pin_sha:
            raise ValueError("CELL_FIXED_V4_PIN_MISMATCH:" + str(path))
        cells[path.parent.name] = raw_digest(path)
    if not cells:
        raise ValueError("NO_CELL_SOURCE_PINS")
    return {
        "fixed_v4_fingerprint_path": source_pin.as_posix(),
        "fixed_v4_fingerprint_sha256": pin_sha,
        "source_index_path": source_index.as_posix(),
        "source_index_sha256": raw_digest(source_index),
        "raw_source_sha256": verified,
        "verified_cell_count": len(cells),
        "per_cell_fingerprint_sha256": cells,
        "maturity": "PIT_PROXY_RESEARCH_ONLY",
    }


def main() -> None:
    registry = json.loads(Path("CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json").read_text(encoding="utf-8"))
    review = json.loads(REVIEW.read_text(encoding="utf-8"))
    summary = pd.read_csv(ROOT / "integrated_candidate_summary.csv")
    complete = summary.loc[summary.status.eq("COMPLETED_GUARDS_PASS") & summary.cost_bps.eq(10)]
    if complete.empty or not complete.all_open_cap_invariants_pass.astype(bool).all():
        raise ValueError("NO_GUARDED_TERMINAL_CANDIDATE")
    if complete.cap_shortfall_sessions.sum() or (complete.maximum_total_actions_per_day > 10).any():
        raise ValueError("HARD_GUARD_FAILURE")
    maximum = float(complete.compounded_wealth.max())
    top = complete.loc[np.isclose(complete.compounded_wealth, maximum, rtol=0, atol=1e-10)]
    winner = top.loc[top.candidate_id.eq("BRIDGE_K1_V3_MAIN")].iloc[0] if (
        top.candidate_id.eq("BRIDGE_K1_V3_MAIN").any()
    ) else top.iloc[0]
    relative = lambda path: path.as_posix()
    evidence = {
        relative(path): raw_digest(path)
        for path in sorted(ROOT.rglob("*"))
        if path.is_file() and path.name != "terminal_manifest.json"
    }
    evidence[relative(REPORT)] = raw_digest(REPORT)
    evidence[relative(FIXED_V4_PIN)] = raw_digest(FIXED_V4_PIN)
    evidence[relative(SOURCE_INDEX)] = raw_digest(SOURCE_INDEX)
    evidence["RESULTS/JOB4_5-INTEGRATED-W1-RUN1-SEMANTIC-CLOSURE-20260930.md"] = raw_digest(
        Path("RESULTS/JOB4_5-INTEGRATED-W1-RUN1-SEMANTIC-CLOSURE-20260930.md")
    )
    manifest = {
        "schema_version": 1,
        "task_id": TASK,
        "mainline_job": "JOB4_5",
        "status": "COMPLETE",
        "terminal_state": "JOB4_5_INTEGRATED_REOPEN_RESEARCH_DECISION__AWAITING_USER_DECISION",
        "terminal_status_sync_token": "JOB45IMDPK",
        "terminal_evidence": relative(REPORT),
        "jev_checkpoint_manifest": relative(ROOT / "jev_lifecycle_checkpoints.json"),
        "fixed_research_baseline": "JOB4_RESEARCH_BASELINE_V4",
        "highest_guarded_research_cell": str(winner.candidate_id),
        "highest_guarded_10bps_terminal_wealth_x": float(winner.compounded_wealth),
        "top_equivalent_research_cells": top.candidate_id.tolist(),
        "primary_ranking_cost_bps": 10,
        "sole_ranking_kpi": "COMPOUNDED_TERMINAL_WEALTH_2017_2025_SAME_CHAIN",
        "guarded_10bps_cell_count": len(complete),
        "hard_rejection_count": int(summary.status.eq("REJECTED_HARD_ACTION10_G_LIFECYCLE").sum()),
        "all_complete_cell_guards_pass": True,
        "maximum_guarded_total_daily_actions": int(complete.maximum_total_actions_per_day.max()),
        "execution_abstraction": "CONTINUOUS_FRACTIONAL_EQUIVALENT",
        "cost_maturity": "UNCALIBRATED_RESEARCH_SENSITIVITY",
        "pit_status": "PIT_PROXY_RESEARCH_ONLY",
        "production_execution_certified": False,
        "freeze_status": "NOT_FROZEN",
        "uses_2026_outcomes": False,
        "source_lineage": verify_source_lineage(FIXED_V4_PIN, ROOT / "replays", SOURCE_INDEX),
        "registry_sha256": registry_digest(registry),
        "semantic_review": {
            "report_path": relative(REPORT),
            "report_sha256": digest(REPORT),
            "review_record_path": relative(REVIEW),
            "review_record_sha256": digest(REVIEW),
        },
        "independent_reviewers": review["independent_reviewers"],
        "inherited_conclusions": [
            {"question_id": q["question_id"], "status": q["status"],
             "canonical_conclusion": q["canonical_conclusion"]}
            for q in registry["questions"] if "JOB4_5" in q["scope"]
        ],
        "path_claims": [
            {"question_id": q["question_id"], "path_id": path_id, "status": status}
            for q in registry["questions"] if "JOB4_5" in q["scope"]
            for path_id, status in q["path_dispositions"].items()
        ],
        "evidence_sha256_local_raw_bytes": evidence,
    }
    (ROOT / "terminal_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("MANIFEST", len(evidence), len(complete), str(winner.candidate_id))


if __name__ == "__main__":
    main()
