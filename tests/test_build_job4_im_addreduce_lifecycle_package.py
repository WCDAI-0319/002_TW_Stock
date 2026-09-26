import unittest

import pandas as pd

from CODE.research.build_job4_im_addreduce_lifecycle_package import (
    causal_decomposition,
    strongest_year_exclusion,
)


class Job4PackageTests(unittest.TestCase):
    def test_strongest_year_exclusion_removes_exactly_one_year(self):
        annual = pd.DataFrame(
            {
                "year": [2019, 2020, 2021],
                "yearly_return": [0.1, 0.5, -0.1],
                "starting_capital": [100.0, 100.0, 100.0],
                "year_end_value": [110.0, 150.0, 90.0],
            }
        )
        result = strongest_year_exclusion(annual)
        self.assertEqual(2020, result["excluded_year"])
        self.assertAlmostEqual(0.0, result["mean_return_excluding_strongest"])

    def test_causal_decomposition_reconciles_combined_effect(self):
        result = causal_decomposition(
            baseline=0.10,
            im_only=0.14,
            im_add=0.15,
            lifecycle_only=0.13,
            im_lifecycle=0.18,
            all_layers=0.20,
        )
        self.assertAlmostEqual(0.04, result["im_marginal"])
        self.assertAlmostEqual(0.01, result["add_reduce_marginal"])
        self.assertAlmostEqual(0.03, result["lifecycle_marginal_on_baseline"])
        self.assertAlmostEqual(0.10, result["combined_effect"])
        self.assertAlmostEqual(0.02, result["interaction_residual"])


if __name__ == "__main__":
    unittest.main()
