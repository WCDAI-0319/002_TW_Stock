import unittest

import pandas as pd

from CODE.job1.job81r_alpha_strength import alpha_metrics, canonical_cross_lane_rows, positive_universe_metrics, window_links


class Job81rAlphaStrengthTests(unittest.TestCase):
    def test_alpha_metrics_reports_exact_parent_relative_lift_and_concentration(self):
        parent = pd.DataFrame(
            [
                {"date": "2025-01-02", "code": "1111", "positive": True},
                {"date": "2025-01-03", "code": "2222", "positive": False},
                {"date": "2025-01-06", "code": "3333", "positive": False},
                {"date": "2025-01-07", "code": "4444", "positive": False},
            ]
        )
        selected = parent.iloc[:2].copy()

        result = alpha_metrics(selected, parent, comparison_id="CORE_VS_RADAR")

        self.assertEqual("CORE_VS_RADAR", result["comparison_id"])
        self.assertEqual(2, result["selected_count"])
        self.assertEqual(1, result["selected_positive_count"])
        self.assertEqual(4, result["denominator_count"])
        self.assertAlmostEqual(0.5, result["precision"])
        self.assertAlmostEqual(0.25, result["baseline_prevalence"])
        self.assertAlmostEqual(0.25, result["absolute_lift"])
        self.assertAlmostEqual(2.0, result["relative_lift"])
        self.assertAlmostEqual(3.0, result["odds_ratio"])
        self.assertAlmostEqual(1.0, result["positive_recall"])
        self.assertAlmostEqual(2.0, result["information_concentration"])

    def test_alpha_metrics_rejects_non_subset_selection(self):
        parent = pd.DataFrame([{"date": "2025-01-02", "code": "1111", "positive": True}])
        selected = pd.DataFrame([{"date": "2025-01-03", "code": "2222", "positive": False}])

        with self.assertRaisesRegex(ValueError, "subset"):
            alpha_metrics(selected, parent, comparison_id="INVALID")

    def test_alpha_metrics_rejects_sealed_2026_rows(self):
        rows = pd.DataFrame([{"date": "2026-01-02", "code": "1111", "positive": True}])

        with self.assertRaisesRegex(ValueError, "2026"):
            alpha_metrics(rows, rows, comparison_id="SEALED")

    def test_window_links_matches_exact_calendar_session_offsets_without_changing_labels(self):
        left = pd.DataFrame([
            {"date": "2025-01-03", "code": "1111", "positive": True},
            {"date": "2025-01-06", "code": "2222", "positive": False},
        ])
        right = pd.DataFrame([
            {"date": "2025-01-02", "code": "1111", "positive": False},
            {"date": "2025-01-07", "code": "2222", "positive": True},
        ])
        sessions = pd.to_datetime(["2025-01-02", "2025-01-03", "2025-01-06", "2025-01-07"])

        result = window_links(left, right, sessions, window_sessions=1)

        self.assertEqual(2, len(result))
        self.assertEqual([True, False], result.left_positive.tolist())
        self.assertEqual([False, True], result.right_positive.tolist())
        self.assertEqual(["1111", "2222"], result.code.tolist())

    def test_positive_universe_metrics_keeps_prevalence_and_lift_not_materialized(self):
        selected = pd.DataFrame([
            {"date": "2025-01-02", "code": "1111", "positive": True},
            {"date": "2025-01-03", "code": "2222", "positive": False},
        ])

        result = positive_universe_metrics(selected, positive_universe_count=10, comparison_id="RAPID_RADAR")

        self.assertEqual(2, result["selected_count"])
        self.assertEqual(1, result["selected_positive_count"])
        self.assertAlmostEqual(0.1, result["positive_recall"])
        self.assertTrue(pd.isna(result["baseline_prevalence"]))
        self.assertTrue(pd.isna(result["relative_lift"]))

    def test_canonical_cross_lane_rows_preserves_materialized_participant_precision(self):
        summary = pd.DataFrame([{
            "pairing": "M50_CORE_X_RAPID_RADAR", "window_sessions": 0, "link_count": 998,
            "distinct_codes": 308, "m50_native_precision": 0.13, "rapid_native_precision": 0.16,
            "m50_standalone_precision": 0.04, "rapid_standalone_precision": 0.17,
        }])

        result = canonical_cross_lane_rows(summary)

        self.assertEqual(2, len(result))
        self.assertEqual(["MONSTER50", "RAPID20"], result.outcome_lane.tolist())
        self.assertEqual([998, 998], result.link_count.tolist())
        self.assertAlmostEqual(0.09, result.iloc[0].absolute_lift)
        self.assertAlmostEqual(-0.01, result.iloc[1].absolute_lift)


if __name__ == "__main__":
    unittest.main()
