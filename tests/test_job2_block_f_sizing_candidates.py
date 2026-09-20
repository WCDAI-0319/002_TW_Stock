import unittest

import pandas as pd

from CODE.research.optimize_job2_block_f_sizing import apply_position_cap


class SizingCandidateTests(unittest.TestCase):
    def test_position_cap_can_only_reduce_equal_m_allocation(self):
        rows = pd.DataFrame(
            {
                "current_cap": [0.80, 0.50],
                "allocation_fraction": [0.20, 0.01],
            }
        )
        result = apply_position_cap(rows, max_position_share=0.10)
        self.assertAlmostEqual(0.08, result.sized_allocation_fraction.iloc[0])
        self.assertAlmostEqual(0.01, result.sized_allocation_fraction.iloc[1])
        self.assertTrue((result.sized_allocation_fraction <= result.allocation_fraction).all())


if __name__ == "__main__":
    unittest.main()
