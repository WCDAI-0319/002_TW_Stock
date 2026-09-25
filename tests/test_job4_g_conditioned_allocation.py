import unittest

import pandas as pd

from CODE.research.run_job4_g_conditioned_allocation import weights


class GConditionedAllocationTests(unittest.TestCase):
    def test_noop_is_equal_m_for_every_state(self):
        frame = pd.DataFrame({'ret20_percentile': [.1, .9, .5, .7], 'g_state': ['GREEN', 'YELLOW', 'ORANGE', 'RED']})
        self.assertEqual(weights(frame, 'NOOP', 1.0).tolist(), [1.0, 1.0, 1.0, 1.0])


    def test_conditioning_only_changes_green_and_never_uses_nonpositive_weight(self):
        frame = pd.DataFrame({'ret20_percentile': [.1, .9, .5, 0.0], 'g_state': ['GREEN', 'YELLOW', 'ORANGE', 'RED']})
        actual = weights(frame, 'G_CONDITIONED_RET20', 2.0)
        self.assertAlmostEqual(actual.iloc[0], .01)
        self.assertEqual(actual.iloc[1:].tolist(), [1.0, 1.0, 1.0])
        self.assertTrue((actual > 0).all())
