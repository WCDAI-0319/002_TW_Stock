import unittest

import numpy as np
import pandas as pd

from CODE.research.build_job3_i_revenue_candidates import candidate_rows


class IRevenueCandidateTests(unittest.TestCase):
    def setUp(self):
        self.rows = pd.DataFrame({
            "signal_date": pd.to_datetime(["2020-01-02"] * 3),
            "current_cap": [0.8] * 3,
            "realized_return": [0.1, 0.2, 0.3],
            "i_revenue_available": [True, True, False],
            "i_revenue_confirmed": [True, False, False],
        })

    def test_filter_keeps_confirmed_and_missing_but_not_available_failure(self):
        actual = candidate_rows(self.rows, "I_REVENUE_QUALITY_FILTER")
        self.assertEqual(len(actual), 2)
        self.assertTrue(np.allclose(actual.allocation_fraction, [0.4, 0.4]))

    def test_continuous_weight_is_decision_time_normalized(self):
        actual = candidate_rows(self.rows, "I_REVENUE_CONTINUOUS_WEIGHT")
        self.assertTrue(np.allclose(actual.m_score, [1.25, 0.75, 1.0]))
        self.assertTrue(np.allclose(actual.allocation_fraction, [1.25 / 3 * .8, .75 / 3 * .8, 1 / 3 * .8]))

    def test_continuous_weight_accepts_a_positive_neighbour(self):
        actual = candidate_rows(
            self.rows, "I_REVENUE_CONTINUOUS_WEIGHT", confirmed_weight=1.1, unconfirmed_weight=0.9
        )
        self.assertTrue(np.allclose(actual.m_score, [1.1, 0.9, 1.0]))


if __name__ == "__main__":
    unittest.main()
