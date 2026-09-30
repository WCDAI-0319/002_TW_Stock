import unittest

import pandas as pd

from CODE.research.job45_integrated_score import challenger


class ScoreCellTests(unittest.TestCase):
    def test_explicit_interaction_and_duplicate_revenue_are_separable(self):
        bridge = pd.DataFrame({
            "m_score": [6.0], "legacy_score": [6.0], "bridge_priority": [6.0],
            "m_fundamental_repeat_revenue": [1.25],
            "repeat_confirmation_interaction": [1.5],
        })
        self.assertAlmostEqual(4.8, challenger(bridge, "DEDUP_PLUS_INTERACTION").m_score.iloc[0])
        self.assertAlmostEqual(3.2, challenger(bridge, "MINIMAL_DEDUP").m_score.iloc[0])
        self.assertAlmostEqual(4.0, challenger(bridge, "NO_REPEAT").m_score.iloc[0])

    def test_bridge_preserves_legacy_score_bytes_for_exact_order_parity(self):
        bridge = pd.DataFrame({
            "m_score": [6.0], "legacy_score": [6.0],
            "bridge_priority": [6.000000000000001],
            "m_fundamental_repeat_revenue": [1.0],
            "repeat_confirmation_interaction": [1.0],
        })
        self.assertEqual(6.0, challenger(bridge, "OWNERSHIP_BRIDGE").m_score.iloc[0])
