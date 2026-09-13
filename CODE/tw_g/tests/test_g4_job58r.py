import unittest

import pandas as pd

from CODE.tw_g.g4_job58r import (
    CANDIDATE_ROSTER,
    build_shock_control_registry,
    score_policy,
    validate_candidate_input_frame,
)
from CODE.tw_g.run_job58r_crash_regime_tournament import _control_rows, _labels_for_evaluation, _red_exit_lag, _strict_jsonable, event_timing_rows


class Job58RCrashTournamentContractTest(unittest.TestCase):
    def test_freezes_exactly_the_five_named_candidate_profiles(self):
        self.assertEqual(
            tuple(CANDIDATE_ROSTER),
            (
                "C1_FAST_DAMAGE",
                "C2_BALANCED_CONFIRMATION",
                "C3_STRUCTURAL_CONFIRMATION",
                "C4_SHOCK_FILTER",
                "C5_RECOVERY_AWARE",
            ),
        )

    def test_candidate_inputs_reject_ex_post_peak_fields(self):
        frame = pd.DataFrame(
            {
                "decision_date": ["2025-01-02"],
                "price_damage": [0.01],
                "price_velocity": [0.02],
                "trend_damage": [0.01],
                "structural_stress": [0.2],
                "event_peak": ["2025-01-10"],
            }
        )
        with self.assertRaises(ValueError):
            validate_candidate_input_frame(frame)

    def test_mechanical_shock_registry_excludes_canonical_event_windows(self):
        dates = pd.bdate_range("2020-01-01", periods=45)
        closes = pd.Series(
            [100.0] * 5 + [94.0, 93.0, 95.0, 97.0, 99.0, 100.0] + [100.0] * 34,
            index=dates,
        )
        events = [{"event_id": "E", "peak_date": "2020-02-20", "trough_date": "2020-03-10"}]
        controls = build_shock_control_registry(closes, events, min_drawdown=0.05, max_drawdown=0.10, recovery_sessions=10)
        self.assertEqual(len(controls), 1)
        self.assertLess(float(controls.iloc[0].max_drawdown), 0.10)
        self.assertEqual(controls.iloc[0].control_id, "S001")

    def test_event_timing_uses_peak_only_for_ex_post_drawdown_band(self):
        dates = pd.bdate_range("2024-01-02", periods=5)
        states = pd.DataFrame({"decision_date": dates, "state": ["GREEN", "YELLOW", "ORANGE", "RED", "RED"]})
        closes = pd.Series([100.0, 99.0, 97.0, 94.0, 93.0], index=dates)
        event = {"event_id": "E", "peak_date": "2024-01-02", "trough_date": "2024-01-08", "severity": "SEVERE_20_PLUS"}
        row = next(item for item in event_timing_rows(states, closes, [event], "C") if item["state_level"] == "RED")
        self.assertEqual(row["first_date"], "2024-01-05")
        self.assertEqual(row["red_drawdown_band"], "-5..-10%")
        self.assertEqual(row["sessions_from_peak"], 3)

    def test_policy_scores_numeric_stress_without_mixing_the_decision_date(self):
        frame = pd.DataFrame(
            {
                "decision_date": pd.bdate_range("2024-01-02", periods=3),
                "price_damage": [0.0, 0.3, 0.5],
                "price_velocity": [0.0, 0.2, 0.5],
                "trend_damage": [0.0, 0.2, 0.5],
                "structural_stress": [0.1, 0.3, 0.6],
            }
        )
        scored = score_policy(frame, CANDIDATE_ROSTER["C1_FAST_DAMAGE"])
        self.assertEqual(scored["state"].iloc[-1], "ORANGE")

    def test_control_normalization_reports_calendar_days_after_trough(self):
        dates = pd.bdate_range("2024-01-02", periods=4)
        states = pd.DataFrame({"decision_date": dates, "state": ["YELLOW", "RED", "RED", "GREEN"]})
        controls = pd.DataFrame([{"control_id": "S001", "peak_date": "2024-01-02", "trough_date": "2024-01-03", "recovery_date": "2024-01-05", "max_drawdown": 0.06}])
        row = _control_rows(states, controls, "C")[0]
        self.assertEqual(row["calendar_days_to_normalize"], 2)

    def test_forward_labels_are_projected_to_decision_date_for_evaluation_only(self):
        labels = pd.DataFrame({"observation_date": ["2024-01-02"], "forward_max_drawdown_20": [-0.1], "forward_max_drawdown_60": [-0.2], "forward_max_drawdown_120": [-0.3]})
        projected = _labels_for_evaluation(labels)
        self.assertIn("decision_date", projected.columns)
        self.assertNotIn("observation_date", projected.columns)

    def test_red_exit_lag_reports_calendar_days_after_event_trough(self):
        states = pd.DataFrame({"decision_date": pd.bdate_range("2020-03-18", periods=5), "state": ["RED", "RED", "RED", "YELLOW", "GREEN"]})
        events = [{"event_id": "E002", "trough_date": "2020-03-19"}]
        self.assertEqual(_red_exit_lag(states, events), 4.0)

    def test_machine_summary_converts_dataframe_nan_to_json_null(self):
        self.assertIsNone(_strict_jsonable({"metric": float("nan")})["metric"])


if __name__ == "__main__":
    unittest.main()
