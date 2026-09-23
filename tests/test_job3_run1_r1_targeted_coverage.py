import unittest

import pandas as pd

from CODE.research.build_job3_r1_targeted_nav_input import (
    apply_restored_liquidity_policy,
    required_market_years_for_r1,
)
from CODE.research.build_job3_run1_failure_exit import build as build_failure_exit, select_base_signal_year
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

    def test_pre_liquidity_mode_preserves_restored_identities_for_later_availability_tests(self):
        rows = pd.DataFrame(
            {
                "source_job": [
                    "FROZEN_JOB1",
                    "JOB3_R1_D56_TARGETED_RECONSTRUCTION",
                ],
                "eligible_obs_10d": [True, False],
            }
        )

        output = apply_restored_liquidity_policy(rows, skip_liquidity_filter=True)

        self.assertEqual(len(output), 2)
        self.assertFalse(output.loc[1, "eligible_obs_10d"])

    def test_r1_market_history_includes_following_year_for_d46_exits(self):
        self.assertEqual(required_market_years_for_r1(), (2018, 2019, 2020))

    def test_failure_exit_chunk_selects_only_the_requested_signal_year(self):
        base = pd.DataFrame({"signal_date": ["2019-12-31", "2020-01-02"], "code": ["1", "2"]})

        output = select_base_signal_year(base, 2019)

        self.assertEqual(output.code.tolist(), ["1"])

    def test_failure_exit_empty_chunk_needs_no_revenue_join(self):
        base = pd.DataFrame(columns=["signal_date", "entry_date", "exit_date", "code"])

        output, applied = build_failure_exit(base, pd.DataFrame(), pd.DataFrame(), "D62-F1-D1-CLOSE-DOWN-NEXTOPEN", {2017})

        self.assertTrue(output.empty)
        self.assertEqual(applied, 0)


if __name__ == "__main__":
    unittest.main()
