import unittest

from CODE.tw_g.engine import (
    DailyStateInput,
    PoolSnapshot,
    TWGStateEngine,
    validate_pool_budgets,
)


def _pool() -> PoolSnapshot:
    return PoolSnapshot(50.0, 50.0, 50.0, 1.0, 1.0, "High", "Healthy")


class TWGCompositionConfigTests(unittest.TestCase):
    def test_default_pool_budget_configuration_preserves_existing_state_behavior(self):
        pools = {pool: _pool() for pool in ("P1", "P2", "P3", "P4", "P5", "P6", "P7")}
        current = DailyStateInput(date="2020-01-02", pools=pools, global_pit_source_ready=True)

        self.assertEqual(TWGStateEngine().step(current), TWGStateEngine(pool_budgets=validate_pool_budgets({
            "P1": 25, "P2": 15, "P3": 20, "P4": 12, "P5": 12, "P6": 8, "P7": 8,
        })).step(current))

    def test_every_pool_budget_must_be_positive_and_total_one_hundred(self):
        with self.assertRaises(ValueError):
            validate_pool_budgets({"P1": 25, "P2": 15, "P3": 20, "P4": 12, "P5": 12, "P6": 8, "P7": 0})
        with self.assertRaises(ValueError):
            validate_pool_budgets({"P1": 25, "P2": 15, "P3": 20, "P4": 12, "P5": 12, "P6": 8, "P7": 9})


if __name__ == "__main__":
    unittest.main()
