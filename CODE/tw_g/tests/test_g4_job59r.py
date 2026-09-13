import unittest

import pandas as pd

from CODE.tw_g.g4_job59r import FUSION_ROSTER, score_fusion


class Job59RFusionContractTest(unittest.TestCase):
    def test_freezes_exactly_three_fusions(self):
        self.assertEqual(tuple(FUSION_ROSTER), ("F1_C1_ENTRY_C5_EXIT", "F2_C1_ENTRY_C5_EXIT_CONFIRM", "F3_C1_FAST_WITH_C5_HYSTERESIS"))

    def test_fusion_keeps_c1_entry_but_uses_c5_deescalation(self):
        frame = pd.DataFrame({"decision_date": pd.bdate_range("2024-01-02", periods=7), "price_damage": [0, .8, .8, .8, 0, 0, 0], "price_velocity": [0, .8, .8, .8, 0, 0, 0], "trend_damage": [0, .8, .8, .8, 0, 0, 0], "structural_stress": [.1, .7, .7, .7, .1, .1, .1]})
        scored = score_fusion(frame, FUSION_ROSTER["F1_C1_ENTRY_C5_EXIT"])
        self.assertIn("RED", scored.state.tolist())
        self.assertEqual(scored.state.iloc[-1], "GREEN")


if __name__ == "__main__":
    unittest.main()
