import unittest

import numpy as np
import pandas as pd

from CODE.research.build_job3_rescue_ret20_priority import build_ret20_priority_rows


class Ret20PriorityRowsTests(unittest.TestCase):
    def setUp(self):
        self.rows = pd.DataFrame(
            {
                "signal_date": pd.to_datetime(["2020-01-02"] * 3),
                "current_cap": [0.8] * 3,
                "tier_identity": ["CORE", "RADAR", "CORE"],
                "m_score": [1.0, 1.0, 1.0],
                "allocation_fraction": [0.8 / 3] * 3,
                "sized_allocation_fraction": [0.8 / 3] * 3,
                "ret20_percentile": [0.25, 0.50, 1.0],
            }
        )

    def test_pure_priority_uses_ret20_only_and_preserves_equal_sizing_semantics(self):
        actual = build_ret20_priority_rows(self.rows, candidate_id="RET20_PRIORITY_ONLY_V1")

        self.assertTrue(np.allclose(actual.m_score, [0.75, 1.0, 1.5]))
        self.assertTrue(np.allclose(actual.allocation_fraction, [0.1846153846, 0.2461538462, 0.3692307692]))
        self.assertTrue(np.allclose(actual.sized_allocation_fraction, actual.allocation_fraction))
        self.assertEqual(set(actual.allocation_candidate_id), {"RET20_PRIORITY_ONLY_V1"})
        self.assertEqual(set(actual.sizing_candidate_id), {"UNCAPPED_EQUAL_M_BASELINE"})

    def test_allocation_034_interaction_applies_tier_weight_only_after_ret20_priority(self):
        actual = build_ret20_priority_rows(
            self.rows,
            candidate_id="RET20_PRIORITY_X_ALLOCATION_034_V1",
            tier_weights={"CORE": 2.0, "RADAR": 0.5},
        )

        self.assertTrue(np.allclose(actual.m_score, [1.5, 0.5, 3.0]))
        self.assertTrue(np.allclose(actual.allocation_fraction, [0.24, 0.08, 0.48]))

    def test_weak_tilt_stays_centered_and_changes_only_priority_strength(self):
        actual = build_ret20_priority_rows(
            self.rows, candidate_id="RET20_PRIORITY_ONLY_V1", tilt_strength=0.5
        )

        self.assertTrue(np.allclose(actual.m_score, [0.875, 1.0, 1.25]))
        self.assertTrue(np.allclose(actual.allocation_fraction, [0.224, 0.256, 0.32]))


if __name__ == "__main__":
    unittest.main()
