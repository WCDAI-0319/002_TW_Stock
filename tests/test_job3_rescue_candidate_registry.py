import tempfile
import unittest
from pathlib import Path

import pandas as pd

from CODE.research.build_job3_rescue_candidate_registry import collect


class RescueCandidateRegistryTests(unittest.TestCase):
    def test_collects_annual_metrics_and_adds_formal_excess_only_for_comparator_years(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            pd.DataFrame({"year": [2019, 2020], "yearly_return": [.2, .1]}).to_csv(
                directory / "yearly_reset_portfolio_profit_sum.csv", index=False
            )
            actual = collect([("CANDIDATE", "family", directory)])
        self.assertEqual(actual.candidate_id.tolist(), ["CANDIDATE", "CANDIDATE"])
        self.assertAlmostEqual(actual.formal_0050_excess_pp.iloc[0], -16.1301)
        self.assertTrue(pd.isna(actual.formal_0050_excess_pp.iloc[1]))

    def test_rejects_sealed_2026_result(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            pd.DataFrame({"year": [2026], "yearly_return": [.2]}).to_csv(
                directory / "yearly_reset_portfolio_profit_sum.csv", index=False
            )
            with self.assertRaises(ValueError):
                collect([("CANDIDATE", "family", directory)])


if __name__ == "__main__":
    unittest.main()
