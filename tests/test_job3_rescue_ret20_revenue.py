import unittest

import numpy as np
import pandas as pd

from CODE.research.build_job3_rescue_ret20_revenue import apply_ret20_revenue_priority


class Ret20RevenuePriorityTests(unittest.TestCase):
    def test_reweights_only_decision_time_revenue_and_renormalizes_each_cohort(self):
        rows = pd.DataFrame(
            {
                "signal_date": pd.to_datetime(["2020-01-02"] * 3),
                "current_cap": [.8, .8, .8],
                "m_score": [1.0, 1.0, 1.0],
                "i_revenue_available": [True, True, False],
                "i_revenue_confirmed": [True, False, False],
            }
        )
        actual = apply_ret20_revenue_priority(rows, confirmed_multiplier=1.25, unconfirmed_multiplier=.75)
        self.assertTrue(np.allclose(actual.m_score, [1.25, .75, 1.0]))
        self.assertTrue(np.allclose(actual.allocation_fraction, [.8 * 1.25 / 3, .8 * .75 / 3, .8 / 3]))
        self.assertEqual(actual.ret20_revenue_variant.iloc[0], "RET20_X_REVENUE__CONF_1.25__UNCONF_0.75")

    def test_rejects_outcome_fields_in_input(self):
        rows = pd.DataFrame(
            {
                "signal_date": pd.to_datetime(["2020-01-02"]),
                "current_cap": [.8],
                "m_score": [1.0],
                "i_revenue_available": [True],
                "i_revenue_confirmed": [True],
                "future_return": [.9],
            }
        )
        with self.assertRaises(ValueError):
            apply_ret20_revenue_priority(rows, confirmed_multiplier=1.25, unconfirmed_multiplier=.75)


if __name__ == "__main__":
    unittest.main()
