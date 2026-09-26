import unittest

import pandas as pd

from CODE.research.run_job4_final_integrated_search import (
    apply_global_select,
    reweight_existing_revenue_overlay,
    summarize_annual_robustness,
)


class Job4FinalIntegratedSearchTests(unittest.TestCase):
    def rows(self):
        return pd.DataFrame(
            {
                "signal_date": pd.to_datetime(["2025-01-02"] * 3),
                "entry_date": pd.to_datetime(["2025-01-03"] * 3),
                "exit_date": pd.to_datetime(["2025-01-10"] * 3),
                "code": ["0001", "0002", "0003"],
                "current_cap": [0.5] * 3,
                "ret20_percentile": [0.2, 0.7, 0.9],
                "m_score": [0.75, 1.4, 2.8],
                "allocation_fraction": [0.0757576, 0.1414141, 0.2828283],
                "sized_allocation_fraction": [0.0757576, 0.1414141, 0.2828283],
                "i_revenue_available": [True, True, False],
                "i_revenue_confirmed": [False, True, False],
                "revenue_priority_multiplier": [0.5, 1.4, 1.0],
            }
        )

    def test_reweights_existing_overlay_and_renormalizes_to_frozen_cap(self):
        result = reweight_existing_revenue_overlay(
            self.rows(), confirmed_multiplier=1.1, unconfirmed_multiplier=0.95
        )
        self.assertAlmostEqual(0.5, result.allocation_fraction.sum())
        self.assertEqual([0.95, 1.1, 1.0], result.revenue_priority_multiplier.tolist())
        self.assertEqual("RET20_X_ALLOCATION_034_X_REVENUE", result.allocation_candidate_id.iloc[0])

    def test_global_select_only_removes_rows_below_fixed_ret20_cutoff(self):
        result = apply_global_select(self.rows(), cutoff=0.7)
        self.assertEqual(["0002", "0003"], result.code.tolist())
        self.assertTrue(result.ret20_percentile.ge(0.7).all())

    def test_live_rules_reject_sealed_2026_rows(self):
        rows = self.rows()
        rows.loc[0, "signal_date"] = pd.Timestamp("2026-01-02")
        with self.assertRaisesRegex(ValueError, "sealed 2026"):
            apply_global_select(rows, cutoff=0.7)

    def test_robustness_summary_excludes_each_year_without_refitting(self):
        base = pd.DataFrame({"year": [2018, 2019, 2020], "yearly_return": [0.0, 0.1, 0.2]})
        candidate = pd.DataFrame({"year": [2018, 2019, 2020], "yearly_return": [0.1, 0.3, 0.5]})
        annual, leave_one_out = summarize_annual_robustness(base, candidate)
        self.assertEqual([10.0, 20.0, 30.0], annual.effect_vs_frozen_pp.round(8).tolist())
        strongest = leave_one_out.loc[leave_one_out.excluded_year.eq(2020)].iloc[0]
        self.assertAlmostEqual(15.0, strongest.mean_effect_pp)
        self.assertEqual(2, strongest.positive_years)


if __name__ == "__main__":
    unittest.main()
