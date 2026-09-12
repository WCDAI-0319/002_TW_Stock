import unittest

import pandas as pd

from CODE.tw_g.sources import build_taiex_p1_risks
from CODE.tw_g.materialize import SEMANTIC_FAIL_CLOSED_SENSOR_IDS


class P16BreakoutWindowTest(unittest.TestCase):
    def test_semantic_equivalent_p16_is_not_discarded_before_materialization(self):
        self.assertNotIn("P1.6", SEMANTIC_FAIL_CLOSED_SENSOR_IDS)

    def test_includes_a_breakout_five_sessions_before_the_failure(self):
        dates = pd.bdate_range("2017-01-02", periods=300)
        frame = pd.DataFrame(
            {
                "observation_date": dates,
                "open": 100.0,
                "high": 100.0,
                "low": 100.0,
                "close": 100.0,
            }
        )
        frame.loc[260, ["open", "high", "low", "close"]] = [110.0, 111.0, 109.0, 110.0]
        frame.loc[265, ["open", "high", "low", "close"]] = [99.0, 100.0, 98.0, 99.0]

        risks = build_taiex_p1_risks(frame, [value.strftime("%Y-%m-%d") for value in dates])
        observed = risks[(risks["sensor_id"] == "P1.6") & (risks["observation_date"] == dates[265].strftime("%Y-%m-%d"))]

        self.assertEqual(len(observed), 1)
        self.assertEqual(float(observed.iloc[0]["raw_value"]), 1.00)


if __name__ == "__main__":
    unittest.main()
