import unittest

import pandas as pd

from CODE.research.build_job3_corrective_integrated_candidates import integrate_i_and_allocation


class Job3CorrectiveIntegratedCandidateTests(unittest.TestCase):
    def test_preserves_identity_and_multiplies_i_and_allocation_scores(self):
        i_rows = pd.DataFrame(
            {
                "signal_date": ["2020-01-02", "2020-01-02"],
                "code": ["0050", "1101"],
                "m_score": [1.25, 0.75],
                "i_candidate_id": ["I_125_075", "I_125_075"],
            }
        )
        allocation_rows = pd.DataFrame(
            {
                "signal_date": ["2020-01-02", "2020-01-02"],
                "code": ["0050", "1101"],
                "m_score": [1.2, 0.8],
                "current_cap": [1.0, 1.0],
                "eligible_obs_10d": [True, True],
                "allocation_candidate_id": ["FROZEN_TIER_PRIORITY_034"] * 2,
            }
        )

        result = integrate_i_and_allocation(i_rows, allocation_rows, candidate_id="I125_X_ALLOCATION_034")

        self.assertEqual(["0050", "1101"], result.code.tolist())
        self.assertEqual([1.5, 0.6], result.m_score.round(6).tolist())
        self.assertAlmostEqual(1.0, result.sized_allocation_fraction.sum())
        self.assertEqual("I125_X_ALLOCATION_034", result.integrated_candidate_id.iloc[0])


if __name__ == "__main__":
    unittest.main()
