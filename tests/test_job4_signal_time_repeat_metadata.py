"""Signal-close repeat classification never consumes a simultaneous future entry."""
import unittest

import pandas as pd

from CODE.research.build_job4_signal_time_repeat_metadata import build


class SignalTimeRepeatTests(unittest.TestCase):
    def test_same_signal_batch_does_not_self_confirm(self):
        rows = pd.DataFrame({
            "code": ["1102", "1102", "1102", "1102"],
            "lane": ["MONSTER50"] * 4,
            "signal_date": pd.to_datetime(["2020-01-03", "2020-01-03", "2020-01-07", "2020-01-08"]),
            "entry_date": pd.to_datetime(["2020-01-06", "2020-01-06", "2020-01-08", "2020-01-09"]),
            "exit_date": pd.to_datetime(["2020-01-20"] * 4),
        })
        result = build(rows)
        self.assertEqual(result.ignition_type.tolist(), ["FIRST_IGNITION", "FIRST_IGNITION",
                                                        "REPEAT_SAME_LANE_IGNITION", "REPEAT_SAME_LANE_IGNITION"])
        self.assertEqual(result.repeat_ignition_number.tolist(), [0, 0, 1, 2])

    def test_prior_exiting_at_next_open_was_visible_at_signal_close(self):
        rows = pd.DataFrame({
            "code": ["1234", "1234"], "lane": ["RAPID20", "RAPID20"],
            "signal_date": pd.to_datetime(["2025-01-02", "2025-01-03"]),
            "entry_date": pd.to_datetime(["2025-01-03", "2025-01-06"]),
            "exit_date": pd.to_datetime(["2025-01-06", "2025-01-10"]),
        })
        result = build(rows)
        self.assertEqual(result.ignition_type.iloc[1], "REPEAT_SAME_LANE_IGNITION")


if __name__ == "__main__":
    unittest.main()
