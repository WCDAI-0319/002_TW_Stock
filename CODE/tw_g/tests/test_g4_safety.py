import unittest

import pandas as pd

from CODE.tw_g.g4_safety import (
    assert_research_dates,
    causal_features,
    fit_warning_threshold,
    safety_band,
)


class G4SafetyContractTest(unittest.TestCase):
    def test_rejects_2026_observations(self):
        with self.assertRaises(ValueError):
            assert_research_dates(pd.Series(["2025-12-31", "2026-01-02"]))

    def test_causal_feature_does_not_change_when_future_is_revised(self):
        base = pd.DataFrame(
            {
                "decision_date": pd.date_range("2024-01-01", periods=8, freq="D"),
                "risk": [10, 20, 30, 40, 50, 60, 70, 80],
            }
        )
        revised = base.copy()
        revised.loc[7, "risk"] = 999
        self.assertEqual(
            causal_features(base, ["risk"], window=3).loc[4, "risk_delta_3"],
            causal_features(revised, ["risk"], window=3).loc[4, "risk_delta_3"],
        )

    def test_warning_threshold_is_fitted_only_from_training_scores(self):
        training = pd.Series([1.0, 2.0, 3.0, 4.0])
        self.assertEqual(fit_warning_threshold(training, quantile=0.75), 3.25)

    def test_safety_band_maps_higher_safety_to_safer_band(self):
        self.assertEqual(safety_band(90), "G")
        self.assertEqual(safety_band(70), "Y")
        self.assertEqual(safety_band(45), "O")
        self.assertEqual(safety_band(10), "R")


if __name__ == "__main__":
    unittest.main()
