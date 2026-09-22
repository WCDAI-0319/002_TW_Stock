import unittest

import numpy as np
import pandas as pd

from CODE.research.build_job3_third_revision_t3_inputs import build_trade_input


class T3InputTests(unittest.TestCase):
    def setUp(self):
        self.rows = pd.DataFrame(
            {
                "signal_date": pd.to_datetime(["2020-01-02"] * 3),
                "tier_identity": ["A", "B", "A"],
                "current_cap": [0.8] * 3,
            }
        )

    def test_tier_weights_are_normalized_within_the_decision_time_cohort(self):
        actual = build_trade_input(self.rows, tier_weights={"A": 1.0, "B": 3.0})
        self.assertTrue(np.allclose([0.16, 0.48, 0.16], actual.allocation_fraction))
        self.assertTrue(np.allclose(actual.allocation_fraction, actual.sized_allocation_fraction))

    def test_position_cap_reduces_without_reallocating(self):
        actual = build_trade_input(self.rows, tier_weights={"A": 1.0, "B": 3.0}, max_position_share=0.25)
        self.assertTrue(np.allclose([0.16, 0.2, 0.16], actual.sized_allocation_fraction))
        self.assertTrue((actual.sized_allocation_fraction <= actual.allocation_fraction).all())


if __name__ == "__main__":
    unittest.main()
