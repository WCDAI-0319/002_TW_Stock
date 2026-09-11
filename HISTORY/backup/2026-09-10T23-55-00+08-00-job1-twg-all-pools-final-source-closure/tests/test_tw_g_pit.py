import unittest

import pandas as pd

from CODE.tw_g.pit import asof_decision_panel, canonical_frame_sha256, reject_forbidden_input_columns


class PitAdapterTests(unittest.TestCase):
    def test_observation_is_not_visible_before_its_available_at_session(self):
        observations = pd.DataFrame(
            [
                {
                    "sensor_id": "P2.2",
                    "available_at": "2020-01-03T09:00:00+08:00",
                    "value": 3.5,
                }
            ]
        )

        panel = asof_decision_panel(observations, ["2020-01-02", "2020-01-03"])

        self.assertTrue(pd.isna(panel.loc[0, "value"]))
        self.assertEqual(3.5, panel.loc[1, "value"])

    def test_same_session_observations_use_latest_observation_date(self):
        observations = pd.DataFrame(
            [
                {
                    "sensor_id": "P3.4",
                    "observation_date": "2020-01-29",
                    "available_at": "2020-01-30T09:00:00+08:00",
                    "value": 109.0,
                },
                {
                    "sensor_id": "P3.4",
                    "observation_date": "2020-01-23",
                    "available_at": "2020-01-30T09:00:00+08:00",
                    "value": 100.0,
                },
            ]
        )

        panel = asof_decision_panel(observations, ["2020-01-30"])

        self.assertEqual(109.0, panel.loc[0, "value"])
        self.assertEqual(pd.Timestamp("2020-01-29"), panel.loc[0, "observation_date"])

    def test_alpha_and_future_derived_columns_are_rejected(self):
        forbidden = ["realized_pnl", "mfe_20bd", "future_label", "calendar_year", "accepted_trade"]
        for column in forbidden:
            with self.subTest(column=column):
                with self.assertRaisesRegex(ValueError, column):
                    reject_forbidden_input_columns(["decision_date", "sensor_id", column])

    def test_canonical_hash_is_stable_across_row_and_column_order(self):
        left = pd.DataFrame([{"date": "2020-01-03", "value": 2}, {"date": "2020-01-02", "value": 1}])
        right = pd.DataFrame([{"value": 1, "date": "2020-01-02"}, {"value": 2, "date": "2020-01-03"}])

        self.assertEqual(canonical_frame_sha256(left), canonical_frame_sha256(right))


if __name__ == "__main__":
    unittest.main()
