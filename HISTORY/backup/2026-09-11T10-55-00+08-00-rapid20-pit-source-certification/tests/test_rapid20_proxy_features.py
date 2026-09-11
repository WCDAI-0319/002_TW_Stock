import unittest

import pandas as pd

from CODE.rapid20.proxy_features import build_proxy_feature_rows


class Rapid20ProxyFeatureTests(unittest.TestCase):
    def test_builds_decision_time_features_and_excludes_event_contaminated_windows(self):
        dates = pd.bdate_range("2017-01-02", periods=82)
        rows = []
        for code, base in (("0050", 100.0), ("2330", 50.0)):
            for index, date in enumerate(dates):
                rows.append({"date": date.isoformat(), "code": code, "close": base + index, "volume": 100 + index})
        market = pd.DataFrame(rows)
        events = pd.DataFrame({"event_date": [dates[61].isoformat()], "code": ["2330"]})

        result = build_proxy_feature_rows(market, events, quarantine_sessions=20)

        stock = result.loc[result["code"].eq("2330")]
        self.assertTrue(stock.loc[stock["date"].lt(dates[61]), "ca_quarantine_clean"].all())
        self.assertFalse(stock.loc[stock["date"].eq(dates[61]), "ca_quarantine_clean"].item())
        self.assertTrue(result["decision_time_only"].all())
        self.assertTrue(result["date"].dt.year.le(2025).all())
        self.assertTrue(result["rs20"].notna().all())

    def test_rejects_2026_rows(self):
        market = pd.DataFrame({"date": ["2026-01-02"], "code": ["0050"], "close": [1.0], "volume": [1.0]})
        with self.assertRaisesRegex(ValueError, "2026"):
            build_proxy_feature_rows(market, pd.DataFrame(columns=["event_date", "code"]))


if __name__ == "__main__":
    unittest.main()
