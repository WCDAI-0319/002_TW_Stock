"""Regression checks for the bounded Job4 V3 strong-market closure."""
import json
import unittest

import numpy as np
import pandas as pd

from CODE.research.run_job4_v3_strong_market import ROOT, V3, PRIOR_V3


class StrongMarketEvidenceTests(unittest.TestCase):
    def test_exact_overlap_and_no_duplicate_green_tilt(self):
        overlap = pd.read_csv(ROOT / "v3_component_overlap_map.csv").set_index("candidate_or_component")
        self.assertEqual(overlap.loc["GREEN_RET20_TILT", "overlap_class"], "ALREADY_IN_V3")
        self.assertEqual(overlap.loc["MIDDLE130", "overlap_class"], "ALREADY_IN_V3")
        self.assertEqual(overlap.loc["ROBUST_SELECT110_CAP0125", "overlap_class"], "OVERLAPPING_REPLACEMENT")
        design = json.loads((ROOT / "bounded_candidate_design.json").read_text())
        self.assertEqual(len(design["candidate_order"]), 5)
        self.assertTrue(design["no_new_threshold_or_sizing_grid"])
        self.assertIn("GREEN is inherited exactly", design["quality_extension"])

    def test_state_uses_only_lagged_inputs_and_no_year_branch(self):
        state = pd.read_csv(ROOT / "strong_market_state_signature.csv", parse_dates=["date", "previous_alpha_session"])
        self.assertEqual(state.year.min(), 2017)
        self.assertEqual(state.year.max(), 2025)
        used = state.loc[state.strong_state]
        self.assertTrue((used.previous_alpha_session < used.date).all())
        self.assertTrue(used.lag_0050_ret20.gt(0).all())
        self.assertTrue(used.revenue_confirmed_share.ge(.40).all())
        self.assertEqual(state.state_rule.nunique(), 1)

    def test_matched_replay_evidence_and_guards(self):
        comparison = pd.read_csv(ROOT / "strong_market_candidate_comparison.csv").set_index("candidate_id")
        baseline = pd.read_csv(PRIOR_V3 / "replays" / V3 / "yearly_metrics.csv").set_index("year")
        self.assertAlmostEqual(comparison.loc["V3_GLOBAL", "geometric_2018_2025"], .278795, places=6)
        self.assertAlmostEqual(comparison.loc["V3_GLOBAL", "return_2024"], baseline.loc[2024, "yearly_return"])
        self.assertAlmostEqual(comparison.loc["V3_GLOBAL", "return_2025"], baseline.loc[2025, "yearly_return"])
        self.assertTrue(comparison.cap_invariants_pass.all())
        self.assertTrue(comparison.red_zero.all())
        self.assertTrue(np.isfinite(comparison.loyo_geo_min).all())
        matrix = pd.read_csv(ROOT / "strong_market_2024_2025_resolution_matrix.csv")
        self.assertEqual(set(matrix.year), {2019, 2024, 2025})
        self.assertTrue(matrix.loc[matrix.year.eq(2019), "role"].eq("NON_TARGET_HOLDOUT").all())

    def test_jev_final_choices_are_guarded(self):
        comparison = pd.read_csv(ROOT / "strong_market_candidate_comparison.csv")
        jev = json.loads((ROOT / "jev_strong_market_final_ranking.json").read_text())
        self.assertEqual(jev["status"], "LIVE_TYPED_RESPONSE")
        allowed = {"KEEP_V3", "NEED_MORE_EVIDENCE"} | {
            "ADOPT_STRONG_MARKET_VARIANT_" + candidate for candidate in comparison.loc[comparison.strict_survivor, "candidate_id"]}
        self.assertEqual(set(jev["choices"]), allowed)
        self.assertIn(jev["result"]["choice"], allowed)

    def test_state_log_attribution_reconciles_full_close_to_close_returns(self):
        state = pd.read_csv(ROOT / "state_contribution_attribution.csv")
        for candidate, group in state.groupby("candidate_id"):
            path = (PRIOR_V3 / "replays" / V3 if candidate == "V3_GLOBAL"
                    else ROOT / "replays" / candidate)
            annual = pd.read_csv(path / "yearly_metrics.csv").set_index("year")
            baseline = pd.read_csv(PRIOR_V3 / "replays" / V3 / "yearly_metrics.csv").set_index("year")
            for year, cells in group.groupby("year"):
                actual = np.log1p(annual.loc[year, "yearly_return"])
                matched = actual - np.log1p(baseline.loc[year, "yearly_return"])
                self.assertAlmostEqual(cells.sum_daily_log_return.sum(), actual, places=10)
                self.assertAlmostEqual(cells.matched_log_delta_vs_v3.sum(), matched, places=10)


if __name__ == "__main__":
    unittest.main()
