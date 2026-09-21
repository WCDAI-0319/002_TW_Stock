import unittest

import pandas as pd

from CODE.research.build_job2_block_g_liquidity_candidates import has_continuous_observability


class LiquidityEligibilityTests(unittest.TestCase):
    def test_continuous_observability_requires_each_prior_global_session(self):
        sessions = pd.to_datetime(["2020-01-02", "2020-01-03", "2020-01-06"])
        observed = pd.to_datetime(["2020-01-02", "2020-01-06"])
        self.assertFalse(has_continuous_observability(observed, sessions, pd.Timestamp("2020-01-06"), 3))
        self.assertTrue(has_continuous_observability(sessions, sessions, pd.Timestamp("2020-01-06"), 3))


if __name__ == "__main__":
    unittest.main()
