import unittest
from pathlib import Path

import pandas as pd

from CODE.tw_g.g4_job57r import (
    ChallengerConfig,
    choose_ridge_lambda,
    fit_challenger_fold,
    validate_single_challenger,
)
from CODE.tw_g.run_job57r_existing_foundation import _finite_or_none, _load, challenger_input_frame


class Job57RChallengerContractTest(unittest.TestCase):
    def test_rejects_registering_more_than_one_challenger(self):
        config = ChallengerConfig("B1R", (1.0, 5.0, 20.0))
        with self.assertRaises(ValueError):
            validate_single_challenger([config, config])

    def test_fold_fit_uses_training_rows_not_test_values_for_calibration(self):
        train = pd.DataFrame(
            {"x": [0.0, 1.0, 2.0, 3.0], "dd20": [-.01, -.02, -.03, -.04], "dd60": [-.01, -.02, -.03, -.04], "dd120": [-.01, -.02, -.03, -.04]}
        )
        test_a = pd.DataFrame({"x": [4.0], "dd20": [-.05], "dd60": [-.05], "dd120": [-.05]})
        test_b = test_a.copy()
        test_b.loc[0, "dd20"] = -0.99
        config = ChallengerConfig("B1R", (5.0,))
        first = fit_challenger_fold(train, test_a, ("x",), config, ridge_lambda=5.0)
        second = fit_challenger_fold(train, test_b, ("x",), config, ridge_lambda=5.0)
        self.assertEqual(first["warning_threshold"], second["warning_threshold"])
        self.assertEqual(first["test_safety"].tolist(), second["test_safety"].tolist())

    def test_fold_fit_rejects_legacy_or_2026_rows(self):
        train = pd.DataFrame({"decision_date": ["2025-01-02"], "g_state": ["R"], "x": [1.0], "dd20": [-.01], "dd60": [-.01], "dd120": [-.01]})
        test = train.copy()
        config = ChallengerConfig("B1R", (5.0,))
        with self.assertRaises(ValueError):
            fit_challenger_fold(train, test, ("x",), config, ridge_lambda=5.0)

    def test_lambda_selection_requires_a_strictly_earlier_inner_training_period(self):
        rows = pd.DataFrame(
            {"decision_date": ["2020-01-02", "2020-01-03", "2020-01-06"], "x": [1.0, 2.0, 3.0], "dd20": [-.01, -.02, -.03], "dd60": [-.01, -.02, -.03], "dd120": [-.01, -.02, -.03]}
        )
        with self.assertRaises(ValueError):
            choose_ridge_lambda(rows, ("x",), ChallengerConfig("B1R", (1.0, 5.0)))

    def test_existing_ledger_g_state_joins_to_datetime_feature_frame(self):
        frame, _, _ = _load(Path(__file__).resolve().parents[3])
        self.assertGreater(len(frame), 2000)
        self.assertIn("g_state", frame.columns)

    def test_challenger_projection_excludes_benchmark_only_g_state(self):
        frame, _, _ = _load(Path(__file__).resolve().parents[3])
        projected = challenger_input_frame(frame.head(100))
        self.assertNotIn("g_state", projected.columns)
        self.assertIn("risk_mean", projected.columns)
        self.assertEqual({"dd20", "dd60", "dd120"}, {column for column in projected if column.startswith("dd")})

    def test_machine_summary_converts_nonfinite_metric_to_null(self):
        self.assertIsNone(_finite_or_none(float("nan")))


if __name__ == "__main__":
    unittest.main()
