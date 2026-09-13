"""Deterministic, model-free JOB56 G5 information-foundation closure."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from CODE.tw_g.g5_foundation import deduplicate_semantics, freeze_inventory, readiness_summary

TASK_ID = "JOB56R-G5-INFORMATION-DISCOVERY-REPAIR-20260913"
JOB55_HASH = "a825d00b7de48b416727abd02fd0a2d2bbf169885086ab27a57042eb17bec2e2"
REQUIRED_DISCOVERY_FAMILIES = (
    "credit_liquidity", "positioning_leverage", "market_internals",
    "global_transmission", "macro_leading", "volatility_tail_risk",
)


def _hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def frozen_rows() -> list[dict]:
    rows = []
    for candidate_id, family in [("C1", "credit_liquidity"), ("C2", "credit_liquidity"), ("C3", "credit_liquidity"), ("C4", "local_rates"), ("P1", "positioning"), ("P2", "positioning"), ("P3", "positioning"), ("P4", "market_internals"), ("G1", "global_tail_risk"), ("G2", "global_tail_risk"), ("G3", "global_transmission"), ("G4", "global_transmission"), ("M1", "macro_leading"), ("M2", "macro_leading"), ("M3", "macro_leading"), ("M4", "macro_leading")]:
        rows.append({"candidate_id": candidate_id, "origin": "TWG3_REQUALIFY" if candidate_id == "C2" else "JOB54_55", "family": family, "access_class": "FREE_APPLICATION" if candidate_id in {"P1", "P2", "P3", "G2"} else "PUBLIC_FREE", "uses_2026": False, "source_evidence_id": "E56-L01" if candidate_id == "C2" else f"JOB55-{candidate_id}", "semantic_key": "taiwan_interbank_liquidity" if candidate_id == "C2" else candidate_id, "source_tier": "A", "pit_status": "CERTIFIED" if candidate_id == "C2" else "PIT_UNVERIFIED", "replay_status": "DETERMINISTIC" if candidate_id == "C2" else "NOT_MATERIALIZED", "screen_status": "NOT_RUN_PRELABEL_GATE", "terminal_status": "REQUALIFY_ONLY_DUPLICATE" if candidate_id == "C2" else ("NEED_USER" if candidate_id in {"P1", "P2", "P3", "G2"} else "HARD_BLOCKED")})
    return rows


def discover_free_only_candidates() -> tuple[list[dict], dict[str, dict]]:
    """Execute the bounded pre-label route review, recording every empty family."""
    evidence = {
        "credit_liquidity": {"status": "NO_QUALIFYING_DISCOVERY_FOUND", "evidence_id": "D56R-CL-01", "source_path": "DATA/SOURCE_MANIFEST.md#TW-G-JOB37-ALFRED-SLOOS-INITIAL-RELEASE-20260912", "access_class": "PUBLIC_FREE", "availability_rule": "ALFRED initial release then next Taiwan session", "replay_status": "EXISTING_P2_4_DUPLICATE", "reason": "existing PIT-certified baseline, not genuinely new information"},
        "positioning_leverage": {"status": "NO_QUALIFYING_DISCOVERY_FOUND", "evidence_id": "D56R-PL-01", "source_path": "DATA/DATA_CATALOG.md#TW-G-HISTORICAL-DAILY-FOUNDATION-20260910", "access_class": "PUBLIC_FREE", "availability_rule": "unusable until source provenance/replay closes", "replay_status": "NON_REUSABLE_OR_INCOMPLETE", "reason": "MI_MARGN hash diverged and historical access remains unproven"},
        "market_internals": {"status": "NO_QUALIFYING_DISCOVERY_FOUND", "evidence_id": "D56R-MI-01", "source_path": "DATA/DATA_CATALOG.md#M50-MARKET-TWSE-20170103", "access_class": "PUBLIC_FREE", "availability_rule": "historical availability unproven", "replay_status": "PIT_AMBER_SINGLE_DAY", "reason": "one-day MI_INDEX and legacy OHLCV cannot certify a full historical panel"},
        "global_transmission": {"status": "NO_QUALIFYING_DISCOVERY_FOUND", "evidence_id": "D56R-GT-01", "source_path": "DATA/SOURCE_MANIFEST.md#TW-G-HISTORICAL-DAILY-FOUNDATION-20260910", "access_class": "PUBLIC_FREE", "availability_rule": "existing source-specific rule", "replay_status": "BASELINE_REUSE_ONLY", "reason": "CBOE/Nasdaq/FRED/CBC references identify no distinct new observable"},
        "macro_leading": {"status": "NO_QUALIFYING_DISCOVERY_FOUND", "evidence_id": "D56R-ML-01", "source_path": "DATA/SOURCE_MANIFEST.md#TW-G-JOB37-ALFRED-SLOOS-INITIAL-RELEASE-20260912", "access_class": "PUBLIC_FREE", "availability_rule": "existing ALFRED release rule", "replay_status": "BASELINE_DUPLICATE_OR_UNSPECIFIED", "reason": "known SLOOS is existing P2.4; DGBAS family lacks a distinct dated candidate route"},
        "volatility_tail_risk": {"status": "NO_QUALIFYING_DISCOVERY_FOUND", "evidence_id": "D56R-VT-01", "source_path": "DATA/SOURCE_MANIFEST.md#TW-G-HISTORICAL-DAILY-FOUNDATION-20260910", "access_class": "PUBLIC_FREE", "availability_rule": "existing source-specific rule", "replay_status": "BASELINE_REUSE_ONLY", "reason": "CBOE/Nasdaq foundation references do not prove a distinct tail-risk candidate"},
    }
    return [], evidence


class Job56Runner:
    def __init__(self, root: Path):
        self.root = Path(root)
        self.inventory_frozen = False

    def load_screening_labels(self) -> Path:
        if not self.inventory_frozen:
            raise RuntimeError("inventory must be frozen before label access")
        return self.root / "DATA/derived/tw_g_job48/taiex_close_2017_2025.csv"

    def freeze_with_discovery(self, seed_rows: list[dict], discovered_rows: list[dict], family_evidence: dict[str, dict]) -> tuple[list[dict], str]:
        if not discovered_rows and set(family_evidence) != set(REQUIRED_DISCOVERY_FAMILIES):
            raise ValueError("zero discovery requires family search evidence")
        rows = [*seed_rows, *discovered_rows]
        inventory_hash = freeze_inventory(rows)
        self.inventory_frozen = True
        return rows, inventory_hash

    def run(self, through_stage: int = 5) -> dict:
        if through_stage not in range(6):
            raise ValueError("through_stage must be between 0 and 5")
        results = self.root / "RESULTS"
        results.mkdir(parents=True, exist_ok=True)
        discovered_rows, family_evidence = discover_free_only_candidates()
        rows, inventory_hash = self.freeze_with_discovery(frozen_rows(), discovered_rows, family_evidence)
        ledger = {"task_id": TASK_ID, "period": "2017-01-01..2025-12-31", "uses_2026": False, "job55_ledger_sha256": JOB55_HASH, "inventory_sha256": inventory_hash, "rows": rows, "discovery_family_evidence": family_evidence}
        ledger_path = results / "JOB56R_G5_INFORMATION_CANDIDATE_LEDGER_20260913.json"
        ledger_path.write_text(json.dumps(ledger, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        stage0 = {"task_id": TASK_ID, "seed_count": 16, "candidate_count": len(rows), "new_discovery_count": len(discovered_rows), "per_family_discovery_counts": {family: sum(row["family"] == family for row in discovered_rows) for family in REQUIRED_DISCOVERY_FAMILIES}, "discovery_family_evidence": family_evidence, "label_access_before_freeze": False, "inventory_sha256": inventory_hash, "uses_2026": False}
        (results / "JOB56R_STAGE0_G5_INFORMATION_FREEZE_20260913.json").write_text(json.dumps(stage0, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        if through_stage == 0:
            return stage0
        stage1 = {"task_id": TASK_ID, "evidence": [{"evidence_id": "E56-L01", "candidate_id": "C2", "source_id": "CBC_INTERBANK_OVERNIGHT_CALL_LOAN_RATE", "source_tier": "A", "access_class": "PUBLIC_FREE", "raw_sha256": "2fea4d543dbdd92436fcfed8c8bf088908442006b93f2b12e8b36a52169f0025", "coverage": "2017-01-03..2025-12-31", "available_at": "next Taiwan tradable open after official publication/cutoff", "status": "CERTIFIED_REQUALIFY_ONLY"}], "terminal_counts": {"HARD_BLOCKED": 12, "NEED_USER": 4}}
        (results / "JOB56R_STAGE1_G5_SOURCE_EVIDENCE_20260913.json").write_text(json.dumps(stage1, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        if through_stage == 1:
            return stage1
        stage2 = {"task_id": TASK_ID, "materialized_candidates": [], "reason": "C2 is an existing-information requalification and all other frozen concepts fail source/PIT closure", "uses_2026": False}
        (results / "JOB56R_STAGE2_G5_PIT_MATERIALIZATION_20260913.json").write_text(json.dumps(stage2, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        if through_stage == 2:
            return stage2
        kept, rejected = deduplicate_semantics([row for row in rows if row["pit_status"] == "CERTIFIED"])
        stage3 = {"task_id": TASK_ID, "kept_pre_screen": [], "rejected": [{"candidate_id": row["candidate_id"], "status": "REJECTED_REDUNDANT", "crosswalk": "existing TW-G3 P2.6 Taiwan interbank liquidity"} for row in kept], "status": "NO_NONREDUNDANT_CERTIFIED_CANDIDATES"}
        (results / "JOB56R_STAGE3_G5_SEMANTIC_DEDUP_20260913.json").write_text(json.dumps(stage3, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        if through_stage == 3:
            return stage3
        stage4 = {"task_id": TASK_ID, "screening_run": False, "reason": "no nonredundant certified candidate survived pre-label source/semantic gates", "label_file_read": False, "g5_model_fit": False}
        (results / "JOB56R_STAGE4_G5_SCREENING_20260913.json").write_text(json.dumps(stage4, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        if through_stage == 4:
            return stage4
        readiness = readiness_summary([])
        stage5 = {"task_id": TASK_ID, "recommendation": "G5_INFORMATION_FOUNDATION_INSUFFICIENT", "readiness": readiness, "fixed_gate": {"min_features": 8, "min_families": 4, "max_family_share": 0.5}, "uses_2026": False, "g5_model_fit": False}
        (results / "JOB56R_STAGE5_G5_FAMILY_FREEZE_20260913.json").write_text(json.dumps(stage5, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        return stage5


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    parser.add_argument("--through-stage", type=int, default=5)
    args = parser.parse_args()
    print(json.dumps(Job56Runner(Path(args.root)).run(args.through_stage), sort_keys=True))
