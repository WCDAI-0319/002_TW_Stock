import math
import unittest

import pandas as pd

from CODE.research.summarize_job45_action10 import (
    action_distribution,
    compound_metrics,
    factorial_contrasts,
)


class Job45Action10SummaryTests(unittest.TestCase):
    def test_compound_metrics_use_same_annual_return_chain(self):
        wealth, geometric = compound_metrics(pd.Series([0.10, -0.10]))

        self.assertAlmostEqual(0.99, wealth)
        self.assertAlmostEqual(math.sqrt(0.99) - 1.0, geometric)

    def test_action_distribution_includes_zero_action_sessions_and_mandatory_days(self):
        nav = pd.DataFrame(
            {
                "routine_action_count": [0, 10, 5],
                "mandatory_exception_count": [0, 1, 2],
            }
        )

        result = action_distribution(nav)

        self.assertEqual(10, result["maximum_routine_actions_per_day"])
        self.assertEqual(0, result["routine_days_over_10"])
        self.assertEqual(5.0, result["mean_routine_actions_per_day"])
        self.assertEqual(9.5, result["p95_routine_actions_per_day"])
        self.assertEqual(3, result["mandatory_exception_count"])
        self.assertEqual(2, result["mandatory_exception_days"])

    def test_factorial_contrasts_return_main_and_interaction_high_low_effects(self):
        rows = []
        for pool in (False, True):
            for routing in (False, True):
                x_pool = 1 if pool else -1
                x_routing = 1 if routing else -1
                rows.append(
                    {
                        "pool": pool,
                        "routing": routing,
                        "metric": 10 + 2 * x_pool + 3 * x_routing + 4 * x_pool * x_routing,
                    }
                )
        result = factorial_contrasts(pd.DataFrame(rows), ["pool", "routing"], "metric")
        effects = dict(zip(result.effect, result.high_minus_low_effect))

        self.assertEqual(4.0, effects["pool"])
        self.assertEqual(6.0, effects["routing"])
        self.assertEqual(8.0, effects["pool:routing"])


if __name__ == "__main__":
    unittest.main()
