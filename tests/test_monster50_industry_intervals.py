import unittest

import pandas as pd

from CODE.monster50.industry_intervals import materialize_industry_intervals
from CODE.monster50.materialize_industry_intervals import _merge_residual_intervals, _merge_residual_lifecycles


class Monster50IndustryIntervalTests(unittest.TestCase):
    def test_residual_chain_replaces_same_market_legacy_interval(self):
        base = pd.DataFrame([{
            "market": "TWSE", "code": "6873", "industry_code": "20", "industry_name": "Other",
            "valid_from": "2024-09-26", "valid_to": "2025-12-31", "provenance": "LISTING_INITIAL_INDUSTRY",
        }])
        residual = pd.DataFrame([{
            "market": "TWSE", "code": "6873", "industry_code": "20", "industry_name": "Other",
            "valid_from": "2023-03-06", "valid_to": "2023-07-02", "evidence_grade": "A",
        }, {
            "market": "TWSE", "code": "6873", "industry_code": "35", "industry_name": "Green",
            "valid_from": "2023-07-03", "valid_to": "2025-12-31", "evidence_grade": "A",
        }])

        merged = _merge_residual_intervals(base, residual)

        self.assertEqual(2, len(merged))
        self.assertEqual(["2023-03-06", "2023-07-03"], merged.valid_from.tolist())

    def test_residual_chain_rejects_same_market_overlap(self):
        base = pd.DataFrame(columns=["market", "code", "industry_code", "industry_name", "valid_from", "valid_to", "provenance"])
        residual = pd.DataFrame([{
            "market": "TPEX", "code": "3452", "industry_code": "26", "industry_name": "Solar",
            "valid_from": "2017-01-01", "valid_to": "2019-01-01", "evidence_grade": "A",
        }, {
            "market": "TPEX", "code": "3452", "industry_code": "26", "industry_name": "Solar",
            "valid_from": "2018-12-31", "valid_to": "2020-01-10", "evidence_grade": "A",
        }])

        with self.assertRaisesRegex(ValueError, "overlap"):
            _merge_residual_intervals(base, residual)

    def test_residual_lifecycle_replaces_a_stale_other_market(self):
        base = pd.DataFrame([{
            "market": "TWSE", "code": "1752", "valid_from": "2017-01-01", "valid_to": "2025-12-31",
        }])
        residual = pd.DataFrame([{
            "market": "TPEX", "code": "1752", "valid_from": "2017-01-03", "valid_to": "2025-12-31",
        }])

        merged = _merge_residual_lifecycles(base, residual)

        self.assertEqual(["TPEX"], merged.market.tolist())

    def test_pre_2017_terminated_security_keeps_seeded_industry(self):
        anchor = pd.DataFrame(columns=["market", "anchor_date", "code", "industry_code"])
        names = pd.DataFrame([{"market": "TPEX", "industry_code": "10", "industry_name": "Biotech"}])
        events = pd.DataFrame(columns=["market", "code", "old_industry", "new_industry", "effective_date", "evidence_grade"])
        listings = pd.DataFrame(columns=["market", "code", "listing_date", "initial_industry_code"])
        presence = pd.DataFrame([{"date": "2018-06-01", "code": "3452"}])
        lifecycles = pd.DataFrame([{"market": "TPEX", "code": "3452", "valid_from": "2017-01-01", "valid_to": "2018-06-30"}])
        seeds = pd.DataFrame([{"market": "TPEX", "code": "3452", "seed_date": "2017-01-01", "industry_code": "10"}])

        intervals, audit = materialize_industry_intervals(
            anchor, names, events, listings, presence,
            market_lifecycles=lifecycles,
            industry_seeds=seeds,
        )

        self.assertEqual("10", intervals.iloc[0]["industry_code"])
        self.assertEqual(0, audit["missing_historical_tradable_security_date_industry"])

    def test_transfer_resolves_market_by_date_and_later_event_stays_on_new_market(self):
        anchor = pd.DataFrame(columns=["market", "anchor_date", "code", "industry_code"])
        names = pd.DataFrame([
            {"market": "TPEX", "industry_code": "05", "industry_name": "Electrical"},
            {"market": "TWSE", "industry_code": "05", "industry_name": "Electrical"},
            {"market": "TWSE", "industry_code": "37", "industry_name": "Sports"},
        ])
        events = pd.DataFrame([{"market": "TWSE", "code": "1597", "old_industry": "05", "new_industry": "37", "effective_date": "2023-07-03", "evidence_grade": "A"}])
        listings = pd.DataFrame([{"market": "TWSE", "code": "1597", "listing_date": "2020-12-23", "initial_industry_code": "05"}])
        presence = pd.DataFrame([
            {"date": "2020-12-22", "code": "1597"},
            {"date": "2020-12-23", "code": "1597"},
            {"date": "2023-07-03", "code": "1597"},
        ])
        lifecycles = pd.DataFrame([
            {"market": "TPEX", "code": "1597", "valid_from": "2017-01-01", "valid_to": "2020-12-22"},
            {"market": "TWSE", "code": "1597", "valid_from": "2020-12-23", "valid_to": "2025-12-31"},
        ])
        seeds = pd.DataFrame([{"market": "TPEX", "code": "1597", "seed_date": "2017-01-01", "industry_code": "05"}])

        intervals, audit = materialize_industry_intervals(
            anchor, names, events, listings, presence,
            market_lifecycles=lifecycles,
            industry_seeds=seeds,
        )

        self.assertEqual(0, audit["missing_historical_tradable_security_date_industry"])
        self.assertEqual(["TPEX", "TWSE", "TWSE"], intervals["market"].tolist())
        self.assertEqual(["05", "05", "37"], intervals["industry_code"].tolist())

    def test_same_market_board_transfer_does_not_create_a_tpex_lifecycle(self):
        anchor = pd.DataFrame(columns=["market", "anchor_date", "code", "industry_code"])
        names = pd.DataFrame([{"market": "TWSE", "industry_code": "20", "industry_name": "Other"}])
        events = pd.DataFrame(columns=["market", "code", "old_industry", "new_industry", "effective_date", "evidence_grade"])
        listings = pd.DataFrame([{"market": "TWSE", "code": "6873", "listing_date": "2023-03-06", "initial_industry_code": "20"}])
        presence = pd.DataFrame([{ "date": "2024-09-26", "code": "6873" }])
        lifecycles = pd.DataFrame([{"market": "TWSE", "code": "6873", "valid_from": "2023-03-06", "valid_to": "2025-12-31"}])

        intervals, audit = materialize_industry_intervals(
            anchor, names, events, listings, presence, market_lifecycles=lifecycles,
        )

        self.assertEqual(["TWSE"], intervals["market"].tolist())
        self.assertEqual(0, audit["missing_historical_tradable_security_date_industry"])

    def test_coverage_fails_closed_for_lifecycle_gap_or_overlap(self):
        anchor = pd.DataFrame(columns=["market", "anchor_date", "code", "industry_code"])
        names = pd.DataFrame([{"market": "TWSE", "industry_code": "01", "industry_name": "Cement"}])
        events = pd.DataFrame(columns=["market", "code", "old_industry", "new_industry", "effective_date", "evidence_grade"])
        listings = pd.DataFrame(columns=["market", "code", "listing_date", "initial_industry_code"])
        presence = pd.DataFrame([{"date": "2020-01-15", "code": "1101"}])
        seeds = pd.DataFrame([{"market": "TWSE", "code": "1101", "seed_date": "2017-01-01", "industry_code": "01"}])
        gap = pd.DataFrame([{"market": "TWSE", "code": "1101", "valid_from": "2017-01-01", "valid_to": "2020-01-10"}])
        overlap = pd.DataFrame([
            {"market": "TWSE", "code": "1101", "valid_from": "2017-01-01", "valid_to": "2020-01-31"},
            {"market": "TWSE", "code": "1101", "valid_from": "2020-01-15", "valid_to": "2025-12-31"},
        ])

        _, gap_audit = materialize_industry_intervals(anchor, names, events, listings, presence, market_lifecycles=gap, industry_seeds=seeds)
        _, overlap_audit = materialize_industry_intervals(anchor, names, events, listings, presence, market_lifecycles=overlap, industry_seeds=seeds)

        self.assertEqual(1, gap_audit["missing_historical_tradable_security_date_industry"])
        self.assertEqual(1, overlap_audit["missing_historical_tradable_security_date_industry"])

    def test_rejects_2026_presence(self):
        frame = pd.DataFrame(columns=["market", "anchor_date", "code", "industry_code"])
        names = pd.DataFrame([{"market": "TWSE", "industry_code": "01", "industry_name": "Cement"}])
        events = pd.DataFrame(columns=["market", "code", "old_industry", "new_industry", "effective_date", "evidence_grade"])
        listings = pd.DataFrame(columns=["market", "code", "listing_date", "initial_industry_code"])
        presence = pd.DataFrame([{"date": "2026-01-02", "code": "1101"}])

        with self.assertRaisesRegex(ValueError, "2017-2025"):
            materialize_industry_intervals(frame, names, events, listings, presence)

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
