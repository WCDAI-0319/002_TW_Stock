import unittest

import pandas as pd

from CODE.research.screen_job3_run1_r1_targeted_coverage import screen


class TargetedCoverageTests(unittest.TestCase):
    def test_counts_only_frontier_identities_not_labels(self):
        base = pd.DataFrame({"lane": ["RAPID20"], "signal_date": ["2019-01-02"], "code": ["1"]})
        frontier = pd.DataFrame(
            {
                "selector": ["REFINE_S_R0.450_V2.500_D36_OFF"] * 2,
                "date": ["2019-01-02", "2019-01-03"],
                "code": ["1", "5259"],
            }
        )
        output = screen(base, frontier, 2019)
        self.assertEqual(output["targeted_extra_identities"], 1)
        self.assertTrue(output["includes_5259"])
        self.assertFalse(output["uses_outcome_labels"])


if __name__ == "__main__":
    unittest.main()
