import unittest

import pandas as pd

from CODE.research.build_job2_block_g_liquidity_candidates import candidate_masks, has_continuous_observability


class LiquidityEligibilityTests(unittest.TestCase):
    def test_continuous_observability_requires_each_prior_global_session(self):
        sessions = pd.to_datetime(["2020-01-02", "2020-01-03", "2020-01-06"])
        observed = pd.to_datetime(["2020-01-02", "2020-01-06"])
        self.assertFalse(has_continuous_observability(observed, sessions, pd.Timestamp("2020-01-06"), 3))
        self.assertTrue(has_continuous_observability(sessions, sessions, pd.Timestamp("2020-01-06"), 3))

    def test_candidate_mask_can_materialize_only_the_selected_observability_rule(self):
        frame = pd.DataFrame({"eligible_obs_5d": [True, True], "eligible_obs_10d": [True, False], "eligible_obs_20d": [False, False]})
        selected = candidate_masks(frame, only_candidate="OBSERVABLE_10D")
        self.assertEqual(["OBSERVABLE_10D"], [name for name, _ in selected])
        self.assertEqual([True, False], selected[0][1].tolist())


if __name__ == "__main__":
    unittest.main()
