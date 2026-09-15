from __future__ import annotations

import unittest

import pandas as pd

from CODE.job1.job78r_tier_contract import build_tier_contract, resonance_links, within_lane_incremental


class Job78RTierContractTests(unittest.TestCase):
    def test_contract_keeps_m50_high_precision_unassigned_and_rapid_high_precision_explicit(self):
        contract = build_tier_contract()
        m50_high = contract.loc[(contract.lane == "MONSTER50") & (contract.tier == "HIGH_PRECISION")].iloc[0]
        rapid_high = contract.loc[(contract.lane == "RAPID20") & (contract.tier == "HIGH_PRECISION")].iloc[0]
        self.assertEqual("NOT_ASSIGNED", m50_high.role)
        self.assertEqual("W_V2.100_R0.750_D36_ON", rapid_high.selector_id)
        self.assertNotIn("TOP_K", " ".join(contract.selector_id.fillna("")))

    def test_resonance_uses_market_session_not_calendar_day_window(self):
        calendar = pd.to_datetime(["2025-01-02", "2025-01-03", "2025-01-06", "2025-01-07", "2025-01-08"])
        left = pd.DataFrame({"date": [calendar[0]], "code": ["1101"]})
        right = pd.DataFrame({"date": [calendar[2], calendar[4]], "code": ["1101", "1101"]})
        self.assertEqual(0, len(resonance_links(left, right, calendar, window_sessions=1)))
        links = resonance_links(left, right, calendar, window_sessions=2)
        self.assertEqual(1, len(links))
        self.assertEqual(2, links.iloc[0].session_distance)

    def test_resonance_rejects_2026_rows(self):
        rows = pd.DataFrame({"date": ["2026-01-02"], "code": ["1101"]})
        with self.assertRaisesRegex(ValueError, "2026"):
            resonance_links(rows, rows, pd.to_datetime(["2026-01-02"]), window_sessions=0)

    def test_incremental_comparison_counts_unique_candidate_and_positive_keys(self):
        radar = pd.DataFrame({"date": ["2025-01-02", "2025-01-03"], "code": ["1101", "1102"], "positive": [True, False]})
        core = pd.DataFrame({"date": ["2025-01-02"], "code": ["1101"], "positive": [True]})
        result = within_lane_incremental("M50", "RADAR", radar, "CORE", core)
        self.assertEqual(1, result["core_retained_candidates"])
        self.assertEqual(1, result["radar_discarded_candidates"])
        self.assertEqual(0, result["core_incremental_positive_count"])
        self.assertEqual(0, result["radar_discarded_positive_count"])


if __name__ == "__main__":
    unittest.main()
