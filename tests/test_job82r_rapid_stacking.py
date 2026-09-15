import unittest

import pandas as pd

from CODE.job1.job82r_rapid_stacking import build_global_evaluable_universe, causal_stack_links


class Job82rRapidStackingTests(unittest.TestCase):
    def test_global_evaluable_universe_keeps_feature_ready_positive_and_negative_rows_before_d93_selection(self):
        features = pd.DataFrame([
            {"date": "2020-01-02", "code": "1111", "ca_quarantine_clean": True},
            {"date": "2020-01-02", "code": "2222", "ca_quarantine_clean": True},
            {"date": "2020-01-02", "code": "3333", "ca_quarantine_clean": False},
        ])
        labels = pd.DataFrame([
            {"date": "2020-01-02", "code": "1111", "native_label_eligible": True, "label_hit_30pct_10bd": True},
            {"date": "2020-01-02", "code": "2222", "native_label_eligible": True, "label_hit_30pct_10bd": False},
            {"date": "2020-01-02", "code": "3333", "native_label_eligible": True, "label_hit_30pct_10bd": True},
        ])
        d93 = pd.DataFrame([{"date": "2020-01-02", "code": "1111"}])

        universe = build_global_evaluable_universe(features, labels, d93)

        self.assertEqual(["1111", "2222"], universe.code.tolist())
        self.assertEqual([True, False], universe.positive.tolist())
        self.assertEqual([True, False], universe.d93_member.tolist())

    def test_m50_anchored_recent_forbids_future_rapid_confirmation(self):
        m50 = pd.DataFrame([{"date": "2020-01-03", "code": "1111"}])
        rapid = pd.DataFrame([
            {"date": "2020-01-02", "code": "1111"},
            {"date": "2020-01-06", "code": "1111"},
        ])
        sessions = pd.to_datetime(["2020-01-02", "2020-01-03", "2020-01-06"])

        result = causal_stack_links(m50, rapid, sessions, family="M50_ANCHORED_RAPID_RECENT", window_sessions=1)

        self.assertEqual(1, len(result))
        self.assertEqual(pd.Timestamp("2020-01-02"), result.iloc[0].rapid_signal_date)
        self.assertEqual(pd.Timestamp("2020-01-03"), result.iloc[0].stack_signal_date)
        self.assertEqual("MONSTER50", result.iloc[0].anchor_lane)


if __name__ == "__main__":
    unittest.main()
