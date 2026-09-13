import unittest
import json
import tempfile
from pathlib import Path

from CODE.tw_g.g5_foundation import freeze_inventory, readiness_summary, validate_candidate_row
from CODE.tw_g.run_job56_g5_information_foundation import Job56Runner, discover_free_only_candidates


class G5FoundationTest(unittest.TestCase):
 def test_freeze_rejects_more_than_24_new_discoveries(self):
    rows = [
        {"candidate_id": f"NEW{i:02d}", "origin": "NEW_DISCOVERY", "family": "macro_leading", "access_class": "PUBLIC_FREE", "uses_2026": False}
        for i in range(25)
    ]
    with self.assertRaisesRegex(ValueError, "new discovery budget exceeded"):
        freeze_inventory(rows)


 def test_freeze_rejects_more_than_four_new_discoveries_in_one_family(self):
    rows = [
        {"candidate_id": f"NEW{i}", "origin": "NEW_DISCOVERY", "family": "credit_liquidity", "access_class": "PUBLIC_FREE", "uses_2026": False}
        for i in range(5)
    ]
    with self.assertRaisesRegex(ValueError, "per-family new discovery budget exceeded"):
        freeze_inventory(rows)


 def test_paid_route_is_ineligible(self):
    with self.assertRaisesRegex(ValueError, "paid commercial data"):
        validate_candidate_row({"candidate_id": "X", "origin": "NEW_DISCOVERY", "family": "tail_risk", "access_class": "PAID_COMMERCIAL", "uses_2026": False})


 def test_readiness_requires_eight_features_four_families_and_no_family_majority(self):
    families = ["credit", "credit", "internals", "internals", "positioning", "positioning", "macro", "macro"]
    rows = [{"candidate_id": f"C{i}", "family": family, "screen_status": "SCREEN_PASS", "replay_status": "DETERMINISTIC", "pit_status": "CERTIFIED", "uses_2026": False} for i, family in enumerate(families)]
    self.assertTrue(readiness_summary(rows)["ready"])

 def test_stage0_freeze_precedes_label_access(self):
    with self.assertRaisesRegex(RuntimeError, "inventory must be frozen"):
        Job56Runner(".").load_screening_labels()

 def test_discovery_executes_required_family_searches_before_freeze(self):
    rows, evidence = discover_free_only_candidates()
    self.assertEqual(set(evidence), {"credit_liquidity", "positioning_leverage", "market_internals", "global_transmission", "macro_leading", "volatility_tail_risk"})
    self.assertTrue(all(item["status"] in {"DISCOVERED", "NO_QUALIFYING_DISCOVERY_FOUND"} for item in evidence.values()))
    self.assertTrue(all(row["origin"] == "NEW_DISCOVERY" for row in rows))

 def test_through_stage_zero_writes_no_later_stage_artifact(self):
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "RESULTS").mkdir()
        Job56Runner(root).run(through_stage=0)
        self.assertTrue((root / "RESULTS/JOB56R_STAGE0_G5_INFORMATION_FREEZE_20260913.json").exists())
        self.assertFalse((root / "RESULTS/JOB56R_STAGE1_G5_SOURCE_EVIDENCE_20260913.json").exists())

 def test_zero_discovery_requires_family_search_evidence(self):
    with self.assertRaisesRegex(ValueError, "zero discovery requires family search evidence"):
        Job56Runner(".").freeze_with_discovery(seed_rows=[], discovered_rows=[], family_evidence={})
