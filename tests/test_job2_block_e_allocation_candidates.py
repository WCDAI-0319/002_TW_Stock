import unittest

import pandas as pd

from CODE.research.optimize_job2_block_e_allocation import (
    add_strict_closed_loss_memory,
    allocate_daily_cohorts,
    select_robust_candidate,
)


class AllocationCandidateTests(unittest.TestCase):
    def test_memory_uses_only_a_loss_closed_strictly_before_the_signal(self):
        rows = pd.DataFrame(
            {
                "signal_date": pd.to_datetime(["2020-01-02", "2020-01-05", "2020-01-06"]),
                "exit_date": pd.to_datetime(["2020-01-05", "2020-01-10", "2020-01-20"]),
                "code": ["1234", "1234", "1234"],
                "realized_return": [-0.10, -0.10, 0.10],
            }
        )
        result = add_strict_closed_loss_memory(rows)
        self.assertEqual([0, 0, 1], result.prior_closed_loss_count_60d.tolist())

    def test_daily_cohort_keeps_total_allocation_within_g_cap(self):
        rows = pd.DataFrame(
            {
                "signal_date": pd.to_datetime(["2020-01-02", "2020-01-02"]),
                "current_cap": [0.8, 0.8],
                "m_score": [1.0, 3.0],
                "realized_return": [0.1, -0.1],
            }
        )
        result = allocate_daily_cohorts(rows)
        self.assertAlmostEqual(0.2, result.allocation_fraction.iloc[0])
        self.assertAlmostEqual(0.6, result.allocation_fraction.iloc[1])
        self.assertAlmostEqual(0.8, result.allocation_fraction.sum())

    def test_tiny_pareto_improvement_does_not_displace_equal_score_baseline(self):
        metrics = pd.DataFrame(
            [
                {"candidate_id": "EQUAL_SCORE_BASELINE", "mean_year_end_value": 1_020_000.0, "worst_yearly_return": -0.03, "worst_mdd": -0.04},
                {"candidate_id": "TINY_TILT", "mean_year_end_value": 1_020_033.0, "worst_yearly_return": -0.029, "worst_mdd": -0.039},
            ]
        )
        result = select_robust_candidate(metrics)
        self.assertEqual("EQUAL_SCORE_BASELINE", result["selected"]["candidate_id"])


if __name__ == "__main__":
    unittest.main()
