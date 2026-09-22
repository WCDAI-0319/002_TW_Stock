import unittest

import pandas as pd

from CODE.research.build_job3_i_revenue_inventory import attach_latest_revenue, next_observable_session


class RevenueAvailabilityTests(unittest.TestCase):
    def test_after_close_record_uses_next_session(self):
        sessions = pd.DatetimeIndex(["2020-02-10", "2020-02-11", "2020-02-12"])
        self.assertEqual(next_observable_session(pd.Timestamp("2020-02-10"), sessions), pd.Timestamp("2020-02-11"))

    def test_record_after_sealed_session_window_is_unavailable(self):
        sessions = pd.DatetimeIndex(["2025-12-31"])
        self.assertTrue(pd.isna(next_observable_session(pd.Timestamp("2026-01-10"), sessions)))

    def test_attach_is_backward_only_by_issuer(self):
        trades = pd.DataFrame({"code": ["1101", "1101", "2201"], "signal_date": ["2020-02-10", "2020-02-12", "2020-02-12"]})
        panel = pd.DataFrame({
            "company_code": ["1101", "1101"],
            "available_at": pd.to_datetime(["2020-02-11", "2020-02-12"]),
            "revenue_month": ["2019-12", "2020-01"],
            "revenue_yoy_pct": [1.0, 2.0],
            "prior_revenue_yoy_pct": [0.0, 1.0],
            "positive_yoy": [True, True],
            "accelerating_yoy": [True, True],
        })
        actual = attach_latest_revenue(trades, panel)
        self.assertTrue(pd.isna(actual.loc[actual.signal_date.eq(pd.Timestamp("2020-02-10")), "revenue_month"]).all())
        self.assertEqual(actual.loc[actual.signal_date.eq(pd.Timestamp("2020-02-12")) & actual.code.eq("1101"), "revenue_month"].iloc[0], "2020-01")
        self.assertTrue(pd.isna(actual.loc[actual.code.eq("2201"), "revenue_month"]).all())


if __name__ == "__main__":
    unittest.main()
