import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from CODE.tw_g.engine import (
    DailyStateInput,
    GEngineControls,
    PoolSnapshot,
    TWGStateEngine,
    validate_pool_budgets,
)
from CODE.tw_g.materialize import materialize_foundation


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

    def test_default_light_switch_controls_preserve_existing_state_behavior(self):
        pools = {pool: _pool() for pool in ("P1", "P2", "P3", "P4", "P5", "P6", "P7")}
        current = DailyStateInput(date="2020-01-02", pools=pools, global_pit_source_ready=True)

        self.assertEqual(
            TWGStateEngine().step(current),
            TWGStateEngine(controls=GEngineControls()).step(current),
        )

    def test_in_memory_materialization_returns_a_daily_ledger_without_artifacts(self):
        certification = pd.DataFrame([{"pool": "P4", "sensor_id": "P4.3", "sensor_weight": 1.5}])
        with TemporaryDirectory() as output_directory:
            result = materialize_foundation(
                decision_dates=["2020-01-02"],
                fred_l1=pd.DataFrame(),
                certification=certification,
                output_dir=Path(output_directory),
                source_hashes={},
                source_evidence_verified=True,
                write_artifacts=False,
            )

        self.assertIn("daily_g_ledger_frame", result)
        self.assertEqual(["2020-01-02"], result["daily_g_ledger_frame"]["decision_date"].tolist())


if __name__ == "__main__":
    unittest.main()
