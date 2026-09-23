import unittest

import pandas as pd

from CODE.research.build_job3_run1_d72_weak_repeat_exit import apply_d72_d3_guard


class D72WeakRepeatExitTests(unittest.TestCase):
    def test_weak_repeat_that_fails_d1_and_d3_exits_next_observable_open(self):
        trades = pd.DataFrame(
            {
                "code": ["1234", "9999"],
                "entry_date": ["2019-01-02", "2019-01-02"],
                "exit_date": ["2019-01-10", "2019-01-10"],
                "entry_price": [100.0, 100.0],
                "exit_price": [110.0, 110.0],
                "holding_sessions": [6, 6],
                "realized_return": [0.10, 0.10],
                "run_one_state": ["WEAK_IGNITION", "STRONG_IGNITION"],
                "d72_weak_repeat_pressure": [True, False],
            }
        )
        market = pd.DataFrame(
            {
                "date": pd.to_datetime(["2019-01-02", "2019-01-03", "2019-01-04", "2019-01-07"] * 2),
                "code": ["1234"] * 4 + ["9999"] * 4,
                "open": [100.0, 98.0, 97.0, 96.0] * 2,
                "close": [97.0, 96.0, 96.0, 95.0] * 2,
            }
        )

        output = apply_d72_d3_guard(trades, market)

        weak = output.iloc[0]
        self.assertEqual(pd.Timestamp(weak.exit_date), pd.Timestamp("2019-01-07"))
        self.assertEqual(weak.exit_price, 96.0)
        self.assertTrue(weak.d72_d3_exit_applied)
        self.assertEqual(pd.Timestamp(output.iloc[1].exit_date), pd.Timestamp("2019-01-10"))


if __name__ == "__main__":
    unittest.main()
