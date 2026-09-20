import unittest
import pandas as pd

from CODE.research.evaluate_job2_block_c_crash import apply_d7_permission


class CrashValidationTests(unittest.TestCase):
    def test_applies_same_day_close_permission_to_next_day_trade(self):
        trades = pd.DataFrame({"signal_date": ["2020-03-19"], "realized_return": [-.1]})
        d7 = pd.DataFrame({"date": ["2020-03-19"], "candidate_permission": ["0.5"], "stage": ["CASCADE"], "input_status": ["OK"]})
        result = apply_d7_permission(trades, d7)
        self.assertEqual(.5, result.loc[0, "d7_permission"])
        self.assertEqual(-.05, result.loc[0, "cap_equivalent_return"])

    def test_rejects_2026_trade_outcomes(self):
        trades = pd.DataFrame({"signal_date": ["2026-01-02"], "realized_return": [.1]})
        d7 = pd.DataFrame({"date": ["2026-01-02"], "candidate_permission": ["1"], "stage": ["NORMAL"], "input_status": ["OK"]})
        with self.assertRaisesRegex(ValueError, "sealed"):
            apply_d7_permission(trades, d7)


if __name__ == "__main__":
    unittest.main()
