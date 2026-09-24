import unittest

import numpy as np
import pandas as pd

from CODE.research.build_job3_rescue_leader_conversion import build_leader_conversion


class LeaderConversionTests(unittest.TestCase):
    def test_allocates_same_code_entry_notional_by_decision_time_fraction(self):
        rows = pd.DataFrame({
            "signal_date": pd.to_datetime(["2020-01-02"] * 4),
            "entry_date": pd.to_datetime(["2020-01-03"] * 4),
            "code": ["1111", "1111", "2222", "3333"],
            "allocation_fraction": [.2, .3, .5, .1],
            "realized_return": [.01, .02, .03, .04],
            "ret20_percentile": [.1, .9, .8, .2],
        })
        events = pd.DataFrame({
            "date": pd.to_datetime(["2020-01-03", "2020-01-03"]),
            "code": ["1111", "2222"],
            "event_type": ["FROZEN_ENTRY", "FROZEN_ENTRY"],
            "notional": [500., 500.],
        })

        actual = build_leader_conversion(rows, events, candidate_id="TEST")

        self.assertTrue(np.allclose(actual.loc[:1, "initial_funded_notional"], [200., 300.]))
        self.assertTrue(np.allclose(actual.loc[:1, "initial_funded_fraction"], [.2, .3]))
        self.assertTrue(actual.loc[2, "funded"])
        self.assertFalse(actual.loc[3, "funded"])


if __name__ == "__main__":
    unittest.main()
