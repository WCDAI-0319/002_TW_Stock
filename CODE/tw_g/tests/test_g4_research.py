import unittest

import pandas as pd

from CODE.tw_g.g4_research import ablate_feature_family, build_feature_frame, evaluate_event_warning, spearman_correlation


class G4ResearchEvaluationTest(unittest.TestCase):
    def test_feature_frame_never_uses_legacy_decision_outputs(self):
        ledger = pd.DataFrame(
            {
                "decision_date": ["2024-01-02", "2024-01-03", "2024-01-04"],
                "p1_risk": [10, 20, 30],
                "p2_risk": [20, 30, 40],
                "p1_valid_weight_coverage": [1, 1, 1],
                "p2_valid_weight_coverage": [1, 1, 1],
                "g_state": ["G", "R", "G"],
                "pressure_red": [False, True, False],
            }
        )
        features = build_feature_frame(ledger)
        self.assertIn("risk_mean", features.columns)
        self.assertNotIn("g_state", features.columns)
        self.assertNotIn("pressure_red", features.columns)

    def test_event_warning_requires_a_prepeak_observation_in_the_test_fold(self):
        dates = pd.to_datetime(["2019-12-30", "2020-01-02", "2020-01-03"])
        warnings = pd.Series([True, False, False], index=dates)
        event = {"event_id": "E", "peak_date": "2020-01-03"}
        result = evaluate_event_warning(warnings, event, test_year=2020, horizon=2)
        self.assertFalse(result["primary_hit"])
        self.assertEqual(result["observable_sessions"], 1)

    def test_event_warning_counts_the_previous_session_as_one_session_lead(self):
        dates = pd.to_datetime(["2024-07-09", "2024-07-10", "2024-07-11"])
        warnings = pd.Series([False, True, False], index=dates)
        result = evaluate_event_warning(warnings, {"event_id": "E", "peak_date": "2024-07-11"}, test_year=2024, horizon=2)
        self.assertTrue(result["primary_hit"])
        self.assertEqual(result["closest_lead_sessions"], 1)

    def test_spearman_correlation_needs_no_optional_scipy_dependency(self):
        self.assertEqual(spearman_correlation(pd.Series([1, 2, 3]), pd.Series([10, 20, 30])), 1.0)

    def test_ablation_replaces_integer_features_with_float_missing_values(self):
        ablated = ablate_feature_family(pd.DataFrame({"integer_feature": [1, 2]}), ["integer_feature"])
        self.assertTrue(ablated["integer_feature"].isna().all())


if __name__ == "__main__":
    unittest.main()
