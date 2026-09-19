import unittest

import pandas as pd


class Job2LightSwitchTests(unittest.TestCase):
    def test_yearly_reset_proxy_restarts_each_year_at_one_million(self):
        from CODE.research.optimize_job2_g_light_switch import yearly_reset_proxy

        trades = pd.DataFrame(
            [
                {"signal_date": "2024-01-02", "cap_equivalent_return": 0.10, "current_cap": 1.0},
                {"signal_date": "2024-03-01", "cap_equivalent_return": -0.02, "current_cap": 0.5},
                {"signal_date": "2025-01-02", "cap_equivalent_return": 0.03, "current_cap": 0.8},
            ]
        )

        annual, path = yearly_reset_proxy(trades)

        self.assertTrue(annual["starting_capital"].eq(1_000_000.0).all())
        self.assertEqual(1_000_000.0, path.groupby("year")["starting_capital"].first().iloc[0])
        self.assertEqual(1_000_000.0, path.groupby("year")["starting_capital"].first().iloc[1])

    def test_lock_loader_rejects_any_stage_two_composition_override(self):
        from CODE.research.optimize_job2_g_light_switch import locked_composition

        lock = {
            "selected_pool_budgets": {"P1": 25.0, "P2": 15.0, "P3": 20.0, "P4": 12.0, "P5": 12.0, "P6": 8.0, "P7": 8.0},
            "selected_sensor_weights": {"P1.1": 1.0},
        }

        self.assertEqual(lock["selected_pool_budgets"], locked_composition(lock)["pool_budgets"])
        with self.assertRaises(ValueError):
            locked_composition(lock, composition_override={"pool_budgets": {"P1": 24.0}})


if __name__ == "__main__":
    unittest.main()
