"""Exact-score semantics for the bounded Job4 capital-priority closure."""
import unittest
import json
import hashlib
import marshal

import pandas as pd

from CODE.research.run_job4_capital_priority import priority_scores, replay_one, _active_metadata, downside_regime_guard
from CODE.research.run_job4_capital_priority import ROOT, BASE_PATH, SELECT_PATH


class CapitalPriorityTests(unittest.TestCase):
    def setUp(self):
        self.rows = pd.DataFrame({
            "signal_date": pd.to_datetime(["2025-01-02"] * 3),
            "m_score": [2.0, 2.0, 2.0],
            "tier_identity": ["RAPID20_HIGH_PRECISION", "RAPID20_CORE", "RAPID20_RADAR"],
            "i_revenue_available": [True, True, False],
            "i_revenue_confirmed": [True, False, False],
            "ignition_type": ["REPEAT_SAME_LANE_IGNITION", "REPEAT_SAME_LANE_IGNITION", "FIRST_IGNITION"],
            "repeat_ignition_number": [1, 2, 0],
        })

    def test_inherited_tier_and_i_multiplier_is_incremental_to_v3(self):
        scored = priority_scores(self.rows, tier_mode="I_X_TIER", repeat_schedule=None)
        self.assertEqual(scored.m_score.tolist(), [3.125, 1.5, 1.5])
        self.assertAlmostEqual(scored.m_score.sum(), 6.125)

    def test_repeat_promotion_requires_i_and_same_lane(self):
        scored = priority_scores(self.rows, tier_mode=None, repeat_schedule="DIMINISHING_050_025")
        self.assertEqual(scored.m_score.tolist(), [3.0, 2.0, 2.0])
        second = priority_scores(self.rows, tier_mode=None, repeat_schedule="SECOND_ONLY_025")
        self.assertEqual(second.m_score.tolist(), [2.5, 2.0, 2.0])

    def test_no_year_or_outcome_fields_needed(self):
        score = priority_scores(self.rows, tier_mode="TIER_ONLY", repeat_schedule=None)
        self.assertEqual(score.m_score.tolist(), [2.5, 2.0, 1.5])

    def test_attribution_advances_on_zero_exposure_sessions(self):
        trades = pd.DataFrame({"code": ["1234"], "signal_date": pd.to_datetime(["2025-01-01"]),
                               "entry_date": pd.to_datetime(["2025-01-02"]),
                               "exit_date": pd.to_datetime(["2025-01-06"]),
                               "tier_identity": ["RAPID20_CORE"], "m_score": [1.0]})
        exposure = pd.DataFrame({"date": pd.to_datetime(["2025-01-03"]), "code": ["1234"]})
        sessions = pd.DatetimeIndex(pd.to_datetime(["2025-01-02", "2025-01-03"]))
        meta = _active_metadata(trades, 2025, exposure, sessions)
        self.assertEqual(meta.loc[meta.date.eq(pd.Timestamp("2025-01-03")), "tier_identity"].tolist(), ["RAPID20_CORE"])

    def test_new_structural_downside_is_distinct_from_small_mdd_drift(self):
        reference = pd.DataFrame({"yearly_return": [.2, -.1, .1], "mdd": [-.22, -.12, -.10]},
                                 index=[2021, 2022, 2023])
        candidate = pd.DataFrame({"yearly_return": [.22, -.08, .12], "mdd": [-.225, -.11, -.10]},
                                 index=[2021, 2022, 2023])
        self.assertTrue(downside_regime_guard(candidate, reference))
        candidate.loc[2023, "yearly_return"] = -.01
        self.assertFalse(downside_regime_guard(candidate, reference))

    def test_no_duplicate_research_and_live_coverage(self):
        matrix = pd.read_csv(ROOT / "mechanism_coverage_matrix.csv").set_index("mechanism")
        for name in ("SELECT", "SIZING_CAP", "G_CONDITIONING"):
            self.assertEqual(matrix.loc[name, "coverage_class"], "FULL_NAV_CURRENT_CARRIER")
        for name in ("FRONT", "MIDDLE", "BACK", "FRONT_MIDDLE_BACK", "LIFECYCLE", "GENERIC_ADD_REDUCE", "ALLOCATION"):
            self.assertEqual(matrix.loc[name, "coverage_class"], "FULL_NAV_OLDER_COMPATIBLE_CARRIER")
        for name in ("STRONG_WEAK_TIER_CAPITAL_PRIORITY", "REPEAT_CONFIRMATION_CAPITAL_PROMOTION"):
            self.assertEqual(matrix.loc[name, "coverage_class"], "SCREEN_OR_PROXY_ONLY")
        jev = json.loads((ROOT / "jev_mechanism_coverage_ranking.json").read_text())
        self.assertEqual(jev["status"], "LIVE_TYPED_RESPONSE")
        self.assertEqual(jev["result"]["choice"], "RUN_BOTH_AS_BOUNDED_INTERACTION")

    def test_exact_replays_and_matched_interaction(self):
        comparison = pd.read_csv(ROOT / "missing_mechanism_replay_comparison.csv").set_index("candidate_id")
        annual = pd.read_csv(ROOT / "capital_priority_annual.csv")
        choice = json.loads((ROOT / "interaction_choice.json").read_text())
        expected = {"V3_GLOBAL", "V3_SELECT075_REPLACEMENT", "TIER_I_ONLY_SIGNAL_PIT", "TIER_TIER_ONLY_SIGNAL_PIT",
                    "TIER_I_X_TIER_SIGNAL_PIT", "REPEAT_SECOND_ONLY_025_SIGNAL_PIT", "REPEAT_DIMINISHING_050_025_SIGNAL_PIT", choice["candidate_id"]}
        self.assertEqual(set(comparison.index), expected)
        self.assertEqual(set(annual.year), set(range(2018, 2026)))
        self.assertTrue(comparison.cap_invariants_pass.all())
        self.assertTrue(comparison.red_safety_pass.all())
        self.assertTrue(comparison.executed_weight_max.le(1.0).all())
        self.assertTrue(comparison.target_weight_p95.le(1.0).all())
        self.assertTrue(comparison.target_weight_max.le(1.0).all())
        self.assertTrue(comparison.max_open_nav_reconciliation_ntd.le(1e-4).all())
        self.assertTrue(comparison.max_target_cap_error_ntd.le(1e-4).all())
        for name in expected - {"V3_GLOBAL", "V3_SELECT075_REPLACEMENT"}:
            pin = json.loads((ROOT / "replays" / name / "candidate_input_fingerprint.json").read_text())
            self.assertEqual(pin["priority_logic_sha256"], hashlib.sha256(marshal.dumps(priority_scores.__code__)).hexdigest())
            self.assertEqual(pin["replay_callback_logic_sha256"], hashlib.sha256(marshal.dumps(replay_one.__code__)).hexdigest())
        for name, inherited in (("V3_GLOBAL", BASE_PATH), ("V3_SELECT075_REPLACEMENT", SELECT_PATH)):
            measured = pd.read_csv(ROOT / "replays" / name / "yearly_metrics.csv")
            prior = pd.read_csv(inherited / "yearly_metrics.csv")
            pd.testing.assert_series_equal(measured.yearly_return, prior.yearly_return, check_names=False)
        interaction = pd.read_csv(ROOT / "capital_priority_interaction.csv")
        self.assertEqual(set(interaction.year), set(range(2018, 2026)))
        self.assertTrue(interaction.arithmetic_four_cell_reconciles.all())


if __name__ == "__main__":
    unittest.main()
