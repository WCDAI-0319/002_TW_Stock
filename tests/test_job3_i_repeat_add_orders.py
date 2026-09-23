import unittest

import pandas as pd

from CODE.research.build_job3_i_repeat_add_orders import build


class RepeatAddOrderTests(unittest.TestCase):
    def setUp(self):
        self.events = pd.DataFrame(
            {
                "code": ["50", "50", "50", "60"],
                "signal_date": pd.to_datetime(["2024-02-15"] * 4),
                "entry_date": pd.to_datetime(["2024-02-16"] * 4),
                "exit_date": pd.to_datetime(["2024-03-01"] * 4),
                "ignition_type": ["REPEAT_SAME_LANE_IGNITION"] * 3 + ["CROSS_LANE_IGNITION"],
                "repeat_ignition_number": [1, 2, 3, 1],
            }
        )
        self.panel = pd.DataFrame(
            {
                "company_code": ["0050"],
                "available_at": pd.to_datetime(["2024-01-10"]),
                "revenue_month": ["2023-12"],
                "revenue_yoy_pct": [10.0],
                "prior_revenue_yoy_pct": [5.0],
                "positive_yoy": [True],
                "accelerating_yoy": [True],
            }
        )

    def test_second_only_excludes_later_repeat_and_non_repeat(self):
        output = build(self.events, self.panel, 0.25, 0.25, True)
        self.assertEqual(output.repeat_ignition_number.tolist(), [1])
        self.assertEqual(output.add_fraction.tolist(), [0.25])

    def test_diminishing_schedule_is_ordinal_and_decision_time_only(self):
        output = build(self.events, self.panel, 0.50, 0.25, False)
        self.assertEqual(output.repeat_ignition_number.tolist(), [1, 2, 3])
        self.assertEqual(output.add_fraction.tolist(), [0.50, 0.25, 0.25])
        self.assertTrue(output.entry_kind.eq("I_CONFIRMED_REPEAT_ADD").all())


if __name__ == "__main__":
    unittest.main()
