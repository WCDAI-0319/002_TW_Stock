import unittest

import pandas as pd

from CODE.research.build_job3_third_revision_t1_relax_input import replace_m50_core


class T1RelaxInputTests(unittest.TestCase):
    def test_replaces_only_core_and_keeps_every_frozen_identity(self):
        base = pd.DataFrame({
            "lane": ["MONSTER50", "RAPID20"], "tier": ["CORE", "CORE"],
            "signal_date": ["2020-01-02", "2020-01-02"], "code": ["1101", "2201"],
            "entry_date": ["2020-01-03", "2020-01-03"], "exit_date": ["2020-01-10", "2020-01-10"],
            "selector_id": ["B_SOFT", "R"], "entry_price": [1.0, 1.0], "exit_price": [1.0, 1.0],
            "exit_reason": ["X", "X"], "holding_sessions": [5, 5], "realized_return": [0.0, 0.0], "policy_id": ["P", "P"],
        })
        relaxed = pd.DataFrame({
            "signal_date": ["2020-01-02", "2020-01-06"], "code": ["1101", "1102"],
            "entry_date": ["2020-01-03", "2020-01-07"], "exit_date": ["2020-01-10", "2020-01-14"],
            "entry_price": [1.0, 1.0], "exit_price": [1.1, 1.1], "exit_reason": ["X", "X"],
            "holding_bd": [5, 5], "realized_return": [0.1, 0.1], "policy_id": ["P", "P"],
        })
        actual = replace_m50_core(base, relaxed)
        self.assertEqual(len(actual), 3)
        self.assertEqual(set(actual.loc[actual.lane.eq("MONSTER50"), "code"]), {"1101", "1102"})
        self.assertEqual(actual.loc[actual.code.eq("2201"), "selector_id"].iloc[0], "R")


if __name__ == "__main__":
    unittest.main()
