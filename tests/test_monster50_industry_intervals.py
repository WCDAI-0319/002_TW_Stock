import unittest

import pandas as pd

from CODE.monster50.industry_intervals import materialize_industry_intervals


class Monster50IndustryIntervalTests(unittest.TestCase):
    def test_reverses_dated_events_and_exposes_unmapped_presence(self):
        anchor = pd.DataFrame([
            {"market": "TWSE", "anchor_date": "2025-08-16", "code": "1101", "industry_code": "01"},
        ])
        names = pd.DataFrame([
            {"market": "TWSE", "industry_code": "01", "industry_name": "Cement"},
            {"market": "TWSE", "industry_code": "02", "industry_name": "Food"},
        ])
        events = pd.DataFrame([
            {"market": "TWSE", "code": "1101", "old_industry": "01", "new_industry": "02", "effective_date": "2020-01-02", "evidence_grade": "A_OFFICIAL_PRIMARY"},
        ])
        listings = pd.DataFrame(columns=["market", "code", "listing_date", "initial_industry_code"])
        presence = pd.DataFrame([
            {"date": "2019-12-31", "code": "1101"},
            {"date": "2020-01-02", "code": "1101"},
            {"date": "2020-01-02", "code": "9999"},
        ])

        intervals, audit = materialize_industry_intervals(anchor, names, events, listings, presence)

        self.assertEqual(["01", "02"], intervals["industry_code"].tolist())
        self.assertEqual(["2017-01-01", "2020-01-02"], intervals["valid_from"].tolist())
        self.assertEqual(1, audit["missing_historical_tradable_security_date_industry"])
        self.assertEqual(["9999"], audit["unmapped_codes"])

    def test_respects_post_start_listing_boundary(self):
        anchor = pd.DataFrame(columns=["market", "anchor_date", "code", "industry_code"])
        names = pd.DataFrame([{"market": "TPEX", "industry_code": "10", "industry_name": "Biotech"}])
        events = pd.DataFrame(columns=["market", "code", "old_industry", "new_industry", "effective_date", "evidence_grade"])
        listings = pd.DataFrame([{"market": "TPEX", "code": "7777", "listing_date": "2020-05-01", "initial_industry_code": "10"}])
        presence = pd.DataFrame([{"date": "2020-05-01", "code": "7777"}])

        intervals, audit = materialize_industry_intervals(anchor, names, events, listings, presence)

        self.assertEqual("2020-05-01", intervals.iloc[0]["valid_from"])
        self.assertEqual(0, audit["missing_historical_tradable_security_date_industry"])


if __name__ == "__main__":
    unittest.main()
