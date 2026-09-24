import unittest

import pandas as pd

from CODE.research.build_job3_rescue_winner_lifecycle import extend_high_priority_exits


class WinnerLifecycleTests(unittest.TestCase):
    def test_extends_only_high_decision_time_priority_and_preserves_yearly_reset_eligibility(self):
        rows = pd.DataFrame({
            "code": ["1111", "2222"],
            "exit_date": pd.to_datetime(["2020-01-03", "2020-01-03"]),
            "exit_price": [10., 10.],
            "ret20_percentile": [.8, .7],
        })
        market = pd.DataFrame({
            "date": pd.to_datetime(["2020-01-03", "2020-01-06", "2020-01-07"] * 2),
            "code": ["1111"] * 3 + ["2222"] * 3,
            "close": [10., 11., 12., 10., 11., 12.],
        })
        actual = extend_high_priority_exits(rows, market, extension_sessions=2)
        self.assertEqual(actual.exit_date.dt.strftime("%Y-%m-%d").tolist(), ["2020-01-07", "2020-01-03"])
        self.assertEqual(actual.exit_price.tolist(), [12., 10.])
        self.assertEqual(actual.yearly_reset_eligibility_exit_date.dt.strftime("%Y-%m-%d").tolist(), ["2020-01-03", "2020-01-03"])


if __name__ == "__main__":
    unittest.main()
