import unittest

import pandas as pd

from CODE.research.build_job3_rescue_ret20_add_orders import build_ret20_second_confirmation_adds


class Ret20SecondConfirmationAddTests(unittest.TestCase):
    def test_only_high_rank_second_same_lane_confirmation_can_add(self):
        rows = pd.DataFrame({
            "code": ["1111", "1111", "1111", "2222"],
            "signal_date": pd.to_datetime(["2020-01-02"] * 4),
            "entry_date": pd.to_datetime(["2020-01-03"] * 4),
            "exit_date": pd.to_datetime(["2020-02-03"] * 4),
            "ignition_type": ["REPEAT_SAME_LANE_IGNITION"] * 3 + ["FIRST_IGNITION"],
            "repeat_ignition_number": [1, 2, 1, 1],
            "ret20_percentile": [.8, .95, .7, .99],
        })
        actual = build_ret20_second_confirmation_adds(rows, add_fraction=.5, minimum_percentile=.75)
        self.assertEqual(actual.code.tolist(), ["1111"])
        self.assertEqual(actual.add_fraction.tolist(), [.5])
        self.assertTrue(actual.entry_date.gt(actual.signal_date).all())


if __name__ == "__main__":
    unittest.main()
