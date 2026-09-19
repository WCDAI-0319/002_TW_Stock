import unittest

import pandas as pd

from CODE.tw_g.pit import asof_decision_panel


class AsOfDecisionPanelValidToTests(unittest.TestCase):
    def test_does_not_carry_a_risk_past_its_explicit_valid_to(self):
        observations = pd.DataFrame(
            [
                {
                    "sensor_id": "P7.5",
                    "available_at": "2024-07-11T09:00:00+08:00",
                    "valid_to": "2024-07-11T09:00:00+08:00",
                    "value": 80.0,
                }
            ]
        )

        panel = asof_decision_panel(observations, ["2024-07-11", "2024-07-12"])

        self.assertEqual(80.0, panel.loc[0, "value"])
        self.assertTrue(pd.isna(panel.loc[1, "value"]))


if __name__ == "__main__":
    unittest.main()
