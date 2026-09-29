import unittest

import pandas as pd

from CODE.research.build_job45_execution_abstraction_terminal import (
    GAP_IMPACT_CLASSIFICATION,
    MODEL_MATURITY,
)

from CODE.research.run_job45_execution_abstraction import (
    RESEARCH_COST_BPS,
    build_replay_kwargs,
    research_candidate_eligible,
)
from CODE.research.summarize_job45_execution_abstraction import (
    build_cell_matrix,
    fixed_v4_fingerprint_path,
    matched_cost10_deltas,
    pareto_frontier,
    yearly_evidence_rows,
)


class Job45ResearchExecutionAbstractionTests(unittest.TestCase):
    def test_proxy_liquidity_failure_does_not_fail_research_candidate(self):
        row = {
            "execution_abstraction": "CONTINUOUS_FRACTIONAL_EQUIVALENT",
            "g_and_accounting_guard_pass": True,
            "fixed_v4_pin_match": True,
            "uses_2026_outcomes": False,
            "proxy_liquidity_screen_pass": False,
        }

        self.assertTrue(research_candidate_eligible(row))

    def test_g_or_accounting_failure_still_fails_research_candidate(self):
        row = {
            "execution_abstraction": "CONTINUOUS_FRACTIONAL_EQUIVALENT",
            "g_and_accounting_guard_pass": False,
            "fixed_v4_pin_match": True,
            "uses_2026_outcomes": False,
            "proxy_liquidity_screen_pass": True,
        }

        self.assertFalse(research_candidate_eligible(row))

    def test_cost_family_is_fixed_to_disclosed_sensitivities(self):
        self.assertEqual((5.0, 10.0, 25.0), RESEARCH_COST_BPS)

    def test_terminal_builder_uses_canonical_jev_readiness_vocabulary(self):
        self.assertEqual("RESEARCH_CANDIDATE", MODEL_MATURITY)
        self.assertEqual(
            {
                "historical_execution_time_liquidity": "MATERIAL_TO_INTERPRETATION",
                "calibrated_cost_slippage": "MATERIAL_TO_INTERPRETATION",
                "integer_or_board_lot_routing": "HARMLESS_FOR_CURRENT_RESEARCH",
                "2026_outcomes": "HARMLESS_FOR_CURRENT_RESEARCH",
            },
            GAP_IMPACT_CLASSIFICATION,
        )

    def test_policy_wrapper_forwards_coordinator_transaction_cost_once(self):
        options = build_replay_kwargs(
            band=5.0,
            budget=100,
            mode="LARGEST_ERROR",
            ceiling={pd.Timestamp("2025-01-02"): 0.01},
            coordinator_kwargs={"transaction_cost_bps": 10.0},
        )

        self.assertEqual(10.0, options["transaction_cost_bps"])
        self.assertEqual(5.0, options["no_trade_band_bps"])
        self.assertEqual(100, options["action_budget_per_side"])

    def test_pareto_frontier_retains_tradeoff_and_removes_dominated_candidate(self):
        matrix = pd.DataFrame(
            [
                ("HIGH_RETURN", 0.25, 50_000.0, -0.23, 0.01),
                ("LOW_ACTION", 0.24, 10_000.0, -0.22, 0.04),
                ("DOMINATED", 0.23, 20_000.0, -0.24, 0.05),
            ],
            columns=[
                "candidate_id",
                "min_cost_geo",
                "mean_annual_actions",
                "worst_annual_mdd",
                "mean_tracking_error",
            ],
        )

        frontier = pareto_frontier(matrix)

        self.assertEqual(["HIGH_RETURN", "LOW_ACTION"], frontier.candidate_id.tolist())

    def test_summary_uses_the_runner_owned_fixed_v4_fingerprint(self):
        path = fixed_v4_fingerprint_path()

        self.assertTrue(path.is_file())
        self.assertEqual(
            "job4_v3_capital_priority_coverage_20260928",
            path.parts[-4],
        )

    def test_summary_does_not_claim_an_unmeasured_liquidity_failure(self):
        matrix = build_cell_matrix()

        self.assertTrue(matrix.proxy_liquidity_screen_pass.isna().all())
        self.assertEqual(
            ["NOT_REEVALUATED_IN_THIS_RESEARCH_ABSTRACTION"],
            matrix.proxy_liquidity_screen_state.unique().tolist(),
        )
        self.assertGreater(matrix.maximum_locked_cap_excess_ntd.max(), 0.0)
        self.assertGreater(matrix.locked_exposure_sessions.sum(), 0)

    def test_matched_cost10_deltas_use_exact_and_error_controls(self):
        cells = pd.DataFrame(
            [
                ("EXACT_COST10", "EXACT", "TRACK_A", 10.0, 0.25, 100.0),
                ("BUDGET100_ERROR_COST10", "BUDGET100_ERROR", "TRACK_A", 10.0, 0.24, 50.0),
                ("BUDGET100_EVENT_COST10", "BUDGET100_EVENT", "TRACK_B", 10.0, 0.245, 48.0),
                ("BUDGET100_EVENT_COST05", "BUDGET100_EVENT", "TRACK_B", 5.0, 0.246, 48.0),
            ],
            columns=[
                "candidate_id",
                "candidate_family",
                "track",
                "cost_bps",
                "geo_2018_2025",
                "mean_annual_actions",
            ],
        )

        deltas = matched_cost10_deltas(cells)
        event = deltas.loc[deltas.candidate_family.eq("BUDGET100_EVENT")].iloc[0]

        self.assertAlmostEqual(-0.005, event["delta_geo_vs_exact"])
        self.assertAlmostEqual(0.005, event["delta_geo_vs_budget100_error"])
        self.assertAlmostEqual(-52.0, event["delta_actions_vs_exact"])
        self.assertAlmostEqual(-2.0, event["delta_actions_vs_budget100_error"])

    def test_yearly_evidence_requires_and_labels_2017_2025_yearly_reset(self):
        annual = pd.DataFrame(
            {
                "candidate_id": ["PREEXISTING"] * 9,
                "year": list(range(2017, 2026)),
                "yearly_return": [0.0] * 9,
                "mdd": [0.0] * 9,
                "action_count": [0] * 9,
            }
        )

        evidence = yearly_evidence_rows(
            annual,
            {"candidate_family": "EXACT", "track": "TRACK_A", "transaction_cost_bps": 10.0},
            "EXACT_COST10",
        )

        self.assertEqual(list(range(2017, 2026)), evidence.year.tolist())
        self.assertEqual(["EXACT_COST10"], evidence.candidate_id.unique().tolist())
        self.assertEqual(["YEARLY_RESET"], evidence.validation_mode.unique().tolist())

        with self.assertRaisesRegex(ValueError, "2017_2025"):
            yearly_evidence_rows(annual.iloc[1:], {}, "INCOMPLETE")


if __name__ == "__main__":
    unittest.main()
