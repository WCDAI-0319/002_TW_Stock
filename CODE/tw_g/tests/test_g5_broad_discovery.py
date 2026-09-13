import unittest

from CODE.tw_g.g5_broad_discovery import freeze_broad_slots


class BroadDiscoveryTest(unittest.TestCase):
    def test_freeze_requires_exactly_four_slots_in_each_required_family(self):
        rows = [{"slot_id": f"{family}-{i}", "family": family, "observable": f"O{i}", "uses_2026": False} for family in ("credit_liquidity", "positioning_leverage", "market_internals", "global_transmission", "macro_leading", "volatility_tail_risk") for i in range(4)]
        frozen = freeze_broad_slots(rows)
        self.assertEqual(frozen["slot_count"], 24)
        self.assertEqual(set(frozen["family_counts"].values()), {4})
