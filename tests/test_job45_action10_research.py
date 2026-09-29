import unittest

import pandas as pd

from CODE.research.run_job45_action10_research import (
    candidate_catalog,
    factorial_candidates,
    select_action10_winner,
)


class Job45Action10ResearchTests(unittest.TestCase):
    def test_factorial_matrix_covers_each_four_mechanism_combination_once(self):
        matrix = factorial_candidates()

        self.assertEqual(16, len(matrix))
        self.assertEqual(16, matrix.candidate_id.nunique())
        self.assertTrue(matrix.routine_action_budget_total.eq(10).all())
        self.assertTrue(matrix.transaction_cost_bps.eq(10.0).all())
        self.assertEqual(
            16,
            matrix[
                [
                    "pool_compression",
                    "capital_routing",
                    "early_exit",
                    "replacement_suppression",
                ]
            ]
            .drop_duplicates()
            .shape[0],
        )

    def test_winner_is_highest_compound_return_among_action10_guard_passes(self):
        candidates = pd.DataFrame(
            {
                "candidate_id": ["TOO_BUSY", "BROKEN", "LAWFUL_LOW", "LAWFUL_HIGH"],
                "compounded_terminal_wealth": [9.0, 8.0, 2.0, 3.0],
                "maximum_routine_actions_per_day": [11, 10, 10, 9],
                "all_deterministic_guards_pass": [True, False, True, True],
            }
        )

        winner = select_action10_winner(candidates)

        self.assertEqual(["LAWFUL_HIGH"], winner.candidate_id.tolist())

    def test_catalog_adds_bounded_integrated_neighborhoods_without_changing_factorial(self):
        catalog = candidate_catalog().set_index("candidate_id")

        self.assertEqual(31, len(catalog))
        self.assertEqual(16, len(factorial_candidates()))
        self.assertEqual(0.50, float(catalog.loc["A10_Q50", "entry_pool_quantile"]))
        self.assertEqual(0.50, float(catalog.loc["A10_D50", "early_exit_score_drop_ratio"]))
        self.assertEqual(50.0, float(catalog.loc["A10_B50", "no_trade_band_bps"]))
        self.assertEqual(0.25, float(catalog.loc["A10_ADV25", "replacement_advantage_ratio"]))
        self.assertEqual("EVENT", catalog.loc["A10_ROUTE_EVENT", "priority_mode"])
        self.assertEqual(0.90, float(catalog.loc["A10_Q90_D10", "entry_pool_quantile"]))
        self.assertEqual(0.10, float(catalog.loc["A10_Q90_D10", "early_exit_score_drop_ratio"]))
        self.assertEqual(
            "CONVICTION", catalog.loc["A10_Q90_D10_ROUTE_CONVICTION", "priority_mode"]
        )
        self.assertEqual(
            0.25,
            float(catalog.loc["A10_Q90_D10_ROUTE_CONVICTION_ADV25", "replacement_advantage_ratio"]),
        )

    def test_exact_numerical_tie_retains_all_tied_winners(self):
        candidates = pd.DataFrame(
            {
                "candidate_id": ["A", "B", "C"],
                "compounded_terminal_wealth": [2.0, 2.0 + 5e-13, 1.9],
                "maximum_routine_actions_per_day": [10, 10, 10],
                "all_deterministic_guards_pass": [True, True, True],
            }
        )

        winner = select_action10_winner(candidates, numerical_tolerance=1e-12)

        self.assertEqual(["A", "B"], winner.candidate_id.tolist())


if __name__ == "__main__":
    unittest.main()
