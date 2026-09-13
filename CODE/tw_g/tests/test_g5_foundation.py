import unittest

from CODE.tw_g.g5_foundation import freeze_inventory, readiness_summary, validate_candidate_row
from CODE.tw_g.run_job56_g5_information_foundation import Job56Runner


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
